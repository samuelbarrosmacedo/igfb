"""Aceite interno de oito transições A→B; não avalia causalidade de sanções."""
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .serie_a_descent_pilot import CBF_2025_EXPLICIT, TABLE_A, TABLE_B, build_descent_pilot
from .serie_a_standings_review import ARCHIVE, ROOT, build_review

YEARS = {2024, 2025}
RECEIPT = "docs/evidence/serie-a-descensos-2024-2025-recibos.json"
RECEIPT_DIGEST = "462cc7148d4d105b46053141db8648321498c87b6011e97c12476191015d3dee"
SCHEME = "relegation_a_b"
CBF_LABELS = {
    "Athletico Paranaense": ("athletico_pr", "PR"), "Criciúma": ("criciuma", "SC"),
    "Atlético Goianiense Saf": ("atletico_go", "GO"), "Cuiabá Saf": ("cuiaba", "MT"),
    "Ceará": ("ceara", "CE"), "Fortaleza Ec Saf": ("fortaleza", "CE"),
    "Fortaleza SAF": ("fortaleza", "CE"), "Juventude": ("juventude", "RS"),
    "Sport Recife": ("sport", "PE"),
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
    if len(original_years) != 2 or {e["year"] for e in original_years} != YEARS:
        raise ValueError("Piloto não contém as duas edições exatas")
    confirmed = []
    for pilot_edition in original_years:
        year = pilot_edition["year"]
        e = seen[year]
        rule = e["rule"]
        if (rule["article"], rule["page"], rule["last_places"], rule["target_tier"], rule["target_year"]) != (8, 7, 4, "B", year+1):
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
        source = tables[year]
        if (source["approved"] is not False or source["source_kind"] != "archived_rsssf"
                or source["evidence_id"] != pilot_edition["candidate_archive_evidence_id"]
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
    if sha256(receipt).hexdigest() != RECEIPT_DIGEST:
        raise ValueError("Bytes do recibo observacional divergentes")
    tables = {e["year"]: e for e in build_review(root)["tables"] if e["year"] in YEARS}
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]
    loaded = reconcile(build_descent_pilot(root), json.loads(receipt), tables, {c["id"]:c["state"] for c in catalog})
    decisions, editions, sources = [], [], []
    with ZipFile(root / ARCHIVE) as arc, TemporaryDirectory(prefix="igfb-descensos-proof-") as folder:
        originals = {sha256(arc.read(n)).hexdigest():n for n in arc.namelist()}
        for y, clubs, e, source in loaded:
            aid = f"serie-a-descenso-original-{y}"
            digest = source["sha256"]
            (Path(folder) / f"{aid}.bin").write_bytes(arc.read(originals[digest]))
            eid = f"{SCHEME}:{y}"
            editions.append(Edition(eid, SCHEME, y, "CBF", "BR"))
            sources.append(Evidence(aid, source["source_url"], digest, "historical_archive"))
            rationale = "Transição observada A→B, não juízo sobre sanções; art. 8º: " + e["rule"]["mirror_url"]
            rationale += "; tabelas CBF: " + e["a"]["source_url"] + "; " + e["b"]["source_url"]
            if y == 2025:
                rationale += "; notícia CBF com os quatro rebaixados: " + CBF_2025_EXPLICIT
            for club, _, _ in clubs:
                decisions.append(Decision(f"serie-a-descenso-{y}-{club}-v1", eid, club, "relegated", aid,
                                          "igfb:validacao-documental-v1", "2026-12-12T16:30:00Z", rationale))
        return materialize_approved(decisions, editions, sources, archive_root=folder)
