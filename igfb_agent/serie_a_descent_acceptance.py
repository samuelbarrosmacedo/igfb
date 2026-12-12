"""Aceite interno das transições de 2019–2025 A→B; não avalia causalidade de sanções."""
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .serie_a_descent_pilot import CBF_2025_EXPLICIT, TABLE_A, TABLE_B, build_descent_pilot
from .serie_a_modern_placement_acceptance import ORIGINAL_2021, DIGEST_2021, read_complete_2021
from .serie_a_documentary_crosscheck import RSSSF_2021
from .serie_a_runner_up_packet import SUPPLEMENT, verified_supplement_final_section
from .serie_a_standings_review import ARCHIVE, ROOT, build_review

YEARS = set(range(2019, 2026))
EARLIER_RECEIPT = "docs/evidence/serie-a-descensos-2019-2023-recibos.json"
EARLIER_DIGEST = "7c794c6831616a08ffc36002a6991a45c5b511ace1d58c9d341ba124477ffafe"
PAGE = {2019:7, 2020:7, 2021:6, 2022:6, 2023:6, 2024:7, 2025:7}
SCOPED_LABELS = {"Atlético": 2022, "America Saf": 2023}
RECEIPT = "docs/evidence/serie-a-descensos-2024-2025-recibos.json"
RECEIPT_DIGEST = "462cc7148d4d105b46053141db8648321498c87b6011e97c12476191015d3dee"
SCHEME = "relegation_a_b"
CBF_LABELS = {
    "Athletico Paranaense": ("athletico_pr", "PR"), "Criciúma": ("criciuma", "SC"),
    "Atlético Goianiense Saf": ("atletico_go", "GO"), "Cuiabá Saf": ("cuiaba", "MT"),
    "Ceará": ("ceara", "CE"), "Fortaleza Ec Saf": ("fortaleza", "CE"),
    "Fortaleza SAF": ("fortaleza", "CE"), "Juventude": ("juventude", "RS"),
    "Sport Recife": ("sport", "PE"), "Sport": ("sport", "PE"),
    "Vasco da Gama": ("vasco", "RJ"), "Goiás": ("goias", "GO"),
    "Coritiba": ("coritiba", "PR"), "Coritiba S.a.f.": ("coritiba", "PR"),
    "Botafogo": ("botafogo", "RJ"), "Grêmio": ("gremio", "RS"), "Bahia": ("bahia", "BA"),
    "Cruzeiro": ("cruzeiro", "MG"), "Csa": ("csa", "AL"),
    "Chapecoense": ("chapecoense", "SC"), "Atlético": ("atletico_go", "GO"),
    "Avaí": ("avai", "SC"), "Santos Fc": ("santos", "SP"), "America Saf": ("america_mg", "MG"),
}


def reconcile(pilot, receipt, tables, catalogue):
    if (pilot["ranking_authorized"] is not False or pilot["approved_results"] != 0
            or receipt["schema_version"] != 1 or receipt["status"] != "observational_receipt_no_approval"
            or receipt["scope"] != "partial_normalized_facts_not_publisher_bytes"):
        raise ValueError("Estado de origem inválido para o lote de descensos")
    seen = {}
    for e in receipt["seasons"]:
        year = e["year"]
        if year not in YEARS or year in seen:
            raise ValueError("Edição duplicada ou fora do lote")
        seen[year] = e
    if set(seen) != YEARS:
        raise ValueError("Recibos incompletos")
    original_years = [e for e in pilot["editions"] if e["year"] in YEARS]
    if len(original_years) != len(YEARS) or {e["year"] for e in original_years} != YEARS:
        raise ValueError("Piloto não contém as edições exatas")
    confirmed = []
    for pilot_edition in original_years:
        year = pilot_edition["year"]
        e = seen[year]
        rule = e["rule"]
        if (rule["article"], rule["page"], rule["last_places"], rule["target_tier"], rule["target_year"]) != (8, PAGE[year], 4, "B", year+1):
            raise ValueError("Recibo do regulamento não sustenta o descenso")
        if (pilot_edition["next_serie_b_year"] != year+1
                or not pilot_edition["regulation"]["primary_text_verified"]
                or pilot_edition["regulation"]["article"] != 8):
            raise ValueError("Piloto e regra não reconciliados")
        if any(not re.fullmatch(r"[0-9a-f]{64}", obj["capture_sha256"]) for obj in (e["a"], e["b"], rule)):
            raise ValueError("Recibo exige hash das capturas")
        if (e["a"]["source_url"] != TABLE_A.format(year)
                or e["b"]["source_url"] != TABLE_B.format(year+1) + ("/2009" if year == 2025 else "")
                or e["a"]["phase"] != e["b"]["phase"] or e["b"]["phase"] != "grupo_unico"):
            raise ValueError("Identificador da tabela ou fase seguinte incorreto")
        ar, br = e["a"]["positions"], e["b"]["positions"]
        if ([r[0] for r in ar] != [17,18,19,20] or len(br) != 4 or len({r[0] for r in br}) != 4
                or any(r[3] != 38 or r[1] not in CBF_LABELS for r in ar+br)):
            raise ValueError("Classificação/fase não documenta quatro participantes")
        scoped = {r[1] for r in ar + br} & SCOPED_LABELS.keys()
        if scoped:
            if len(scoped) != 1 or SCOPED_LABELS[next(iter(scoped))] != year:
                raise ValueError("Rótulo ambíguo fora do recorte comprovado")
            cid = CBF_LABELS[next(iter(scoped))][0]
            code = {"atletico_go": "20093", "america_mg": "59897"}[cid]
            identity = e.get("identity_match", {})
            target_urls = [t.replace("/tabelas/", "/times/") + f"/{code}" for t in (e["a"]["source_url"], e["b"]["source_url"])]
            if (identity.get("club_id"), identity.get("cbf_registry"), identity.get("exact_origin_and_destination")) != (cid, code, target_urls):
                raise ValueError("Rótulo ambíguo sem prova do mesmo código CBF")
        source = tables[year]
        expected_kind = "cbf_normalized_final_table" if year in {2019, 2021} else "archived_rsssf"
        if (source["approved"] is not False or source["source_kind"] != expected_kind
                or source["evidence_id"] != pilot_edition["candidate_source_evidence_id"]
                or [(r["position"], r["points"], r["played"]) for r in source["rows"][-4:]]
                != [(p, pts, matches) for p, _, pts, matches in ar]):
            raise ValueError("Classificação da Série A diverge do original licenciado")
        a = [(CBF_LABELS[label][0], p, pts) for p,label,pts,_ in ar]
        b = {CBF_LABELS[label][0]:p for p,label,_,_ in br}
        if len(b) != 4 or set(b) != {club for club, _, _ in a}:
            raise ValueError("Os mesmos quatro clubes devem constar na divisão seguinte")
        observed = [(r["club_id_candidate"], r["serie_a_position"], r["serie_a_points"], r["next_serie_b_observed_position"])
                    for r in pilot_edition["rows"] if r["approved"] is False and r["status"] == "documentary_candidate"]
        if observed != [(club,p,pt,b[club]) for club,p,pt in a] or any(
            catalogue.get(CBF_LABELS[label][0]) != CBF_LABELS[label][1] for _,label,_,_ in ar+br
        ):
            raise ValueError("Identidades ou classificação divergentes do piloto")
        confirmed.append((year, a, e, source))
    return confirmed


def load_accepted_recent_descents(root=ROOT):
    root = Path(root)
    receipt = (root / RECEIPT).read_bytes()
    earlier = (root / EARLIER_RECEIPT).read_bytes()
    if sha256(receipt).hexdigest() != RECEIPT_DIGEST or sha256(earlier).hexdigest() != EARLIER_DIGEST:
        raise ValueError("Bytes do recibo observacional divergentes")
    combined, extra = json.loads(receipt), json.loads(earlier)
    required = ("schema_version", "status", "scope")
    if any(combined[k] != extra[k] for k in required):
        raise ValueError("Recibos do mesmo tipo e escopo são obrigatórios")
    combined["seasons"] = extra["seasons"] + combined["seasons"]
    tables = {e["year"]: e for e in build_review(root)["tables"] if e["year"] in YEARS}
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]
    loaded = reconcile(build_descent_pilot(root), combined, tables, {c["id"]:c["state"] for c in catalog})
    decisions, editions, sources = [], [], []
    with ZipFile(root / ARCHIVE) as arc, TemporaryDirectory(prefix="igfb-descensos-proof-") as folder:
        originals = {sha256(arc.read(n)).hexdigest():n for n in arc.namelist()}
        for y, clubs, e, source in loaded:
            aid = f"serie-a-descenso-original-{y}"
            if y == 2019:
                publisher = "https://www.rsssf.org/tablesb/braz2019.html"
                with ZipFile(root / SUPPLEMENT) as supplement:
                    payload = supplement.read("braz2019.html")
                digest = sha256(payload).hexdigest()
                section = verified_supplement_final_section(2019, payload)
                rows = re.findall(r"^\s*(1[7-9]|20)\.([^\n]+?)\s+(38)\s+\d+\s+\d+\s+\d+\s+\d+-\d+\s+(\d+)", section, re.M)
                if ([(int(p),int(pts),int(played)) for p,_,played,pts in rows]
                        != [(p,pts,played) for p,_,pts,played in e["a"]["positions"]]
                        or [name.strip() for _,name,_,_ in rows] != ["Cruzeiro","CSA","Chapecoense","Avaí"]):
                    raise ValueError("Série A 2019: original RSSSF e confronto divergem")
            elif y == 2021:
                publisher = RSSSF_2021
                payload = (root / ORIGINAL_2021).read_bytes()
                digest = DIGEST_2021
                parsed = read_complete_2021(payload)
                if ([(r.position,r.points,r.played) for r in parsed[16:]]
                        != [(position,points,games) for position,_,points,games in e["a"]["positions"]]
                        or [r.source_club for r in parsed[16:]] != ["Grêmio","Bahia","Sport Recife","Chapecoense"]):
                    raise ValueError("Série A 2021: original RSSSF e confronto divergem")
            else:
                publisher = source["source_url"]
                digest = source["sha256"]
                payload = arc.read(originals[digest])
            (Path(folder) / f"{aid}.bin").write_bytes(payload)
            eid = f"{SCHEME}:{y}"
            editions.append(Edition(eid, SCHEME, y, "CBF", "BR"))
            sources.append(Evidence(aid, publisher, digest, "historical_archive"))
            rationale = "Transição observada A→B, não juízo sobre sanções; art. 8º: " + e["rule"]["mirror_url"]
            rationale += "; tabelas CBF: " + e["a"]["source_url"] + "; " + e["b"]["source_url"]
            if y == 2025:
                rationale += "; notícia CBF com os quatro rebaixados: " + CBF_2025_EXPLICIT
            for club, _, _ in clubs:
                decisions.append(Decision(f"serie-a-descenso-{y}-{club}-v1", eid, club, "relegated", aid,
                                          "igfb:validacao-documental-v1", "2026-12-12T16:30:00Z", rationale))
        return materialize_approved(decisions, editions, sources, archive_root=folder)
