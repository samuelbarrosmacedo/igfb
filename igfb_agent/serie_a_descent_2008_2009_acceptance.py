"""Accept four completed sporting transitions per season, not placement in Série B."""
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .serie_a_descent_pilot import build_descent_pilot
from .serie_a_standings_review import ARCHIVE, ROOT, build_review

RECEIPT = "docs/evidence/serie-a-descensos-2008-2009-recibos.json"
YEARS = range(2008, 2010)
RULES = {2008:(14,5),2009:(14,5)}
CLUBS = {
    2008: {'figueirense': ('Figueirense', 'SC', '20040', 'Figueirense'), 'vasco': ('Vasco da Gama', 'RJ', '20012', 'Vasco da Gama'), 'portuguesa': ('Portuguesa', 'SP', '20009', 'Portuguesa'), 'ipatinga': ('Ipatinga', 'MG', '20266', 'Ipatinga')},
    2009: {'coritiba': ('Coritiba', 'PR', '20025', 'Coritiba'), 'santo_andre': ('Santo André', 'SP', '20121', 'Santo André'), 'nautico': ('Náutico', 'PE', '20023', 'Náutico'), 'sport': ('Sport', 'PE', '20010', 'Sport Recife')},
}
AUTHORITIES = {
    2008: ('FGF', 'https://www.fgf.esp.br/pt/noticias/view.php?q=17213', 'authority_names_four_descents'),
    2009: ('FGF', 'https://www.fgf.esp.br/pt/noticias/view.php?q=13226', 'authority_names_four_descents'),
}


def reconcile(rec, tables, pilots, catalogue):
    editions = rec["editions"]
    if rec["scope"] != "factual_transitions_no_points" or [e["year"] for e in editions] != list(YEARS):
        raise ValueError("O lote deve conter exatamente as duas edições")
    for e in editions:
        y=e["year"]; tgt=y+1; source=tables[y]; candidate=pilots[y]
        reg=e["rule"]; quality=candidate["regulation"]; corroboration=e["corroboration"]
        if ((reg["article"],reg["page"]) != RULES[y] or reg["article"] != quality["article"]
                or reg["url"] != quality["document_url"] or quality["primary_text_verified"] is not True
                or reg["extraction"] != "ocr_p5_cbffacsimile"
                or e["destination_year"] != tgt or candidate["next_serie_b_year"] != tgt):
            raise ValueError(f"{y}: regulamento ou destino não sustentado")
        if (e["mode"] != "same_clubs_not_destination_rank" or source["approved"] is not False
                or source["source_kind"] != "archived_rsssf" or e["archive_sha256"] != source["sha256"]
                or source["rows"][-4:] != e["original_rows"]):
            raise ValueError(f"{y}: recibo não coincide com o arquivo bruto")
        by_id={r["id"]:r for r in e["clubs"]}; pilot={r["club_id_candidate"]:r for r in candidate["rows"]}
        if (len(e["clubs"]) != 4 or set(by_id) != set(pilot) or set(by_id) != set(CLUBS[y])
                or corroboration["clubs"] != sorted(by_id)
                or (corroboration["publisher"],corroboration["url"],corroboration["kind"]) != AUTHORITIES[y]
                or any(not re.fullmatch(r"[0-9a-f]{64}",o["sha256"]) for o in [reg,*e["clubs"]])
                or corroboration["sha256"] is not None or corroboration["observed_by"] != "web_text_primary"):
            raise ValueError(f"{y}: quatro clubes e fontes institucionais são obrigatórios")
        for cid,(raw_name,uf,code,label) in CLUBS[y].items():
            dst=by_id[cid]; ev=pilot[cid]
            orig=next((r for r in e["original_rows"] if r["source_club"]==raw_name),None)
            if (orig is None or catalogue.get(cid)!=uf or (dst["cbf_id"],dst["label"])!=(code,label)
                    or (orig["position"],orig["points"],orig["played"])!=(ev["serie_a_position"],ev["serie_a_points"],38)
                    or ev["approved"] is not False or dst["position_confirmed"] is not None
                    or ev["next_serie_b_observed_position"] is not None):
                raise ValueError(f"{y}: identidade, posição na origem ou escopo discordante")
            expected=ev["next_serie_b_participation_evidence_url"]
            correct=(dst["source_kind"]=="cbf_fixture" and dst["url"]==expected
                     and f"Série B ㆍ {tgt}" in dst["page_title"])
            if not correct:
                raise ValueError(f"{y}: presença na Série B não comprovada para {cid}")
        yield y,source,tuple(by_id)


def load_accepted_a_b_2008_2009(root=ROOT):
    root=Path(root)
    receipt=(root/RECEIPT).read_bytes()
    if sha256(receipt).hexdigest()!=RECEIPT_DIGEST:
        raise ValueError("Recibo A→B de 2008–2009 foi alterado")
    tables={t["year"]:t for t in build_review(root)["tables"] if t["year"] in YEARS}
    pilots={p["year"]:p for p in build_descent_pilot(root)["editions"] if p["year"] in YEARS}
    catalogue={c["id"]:c["state"] for c in json.loads((root/"config/observatory.json").read_text())["clubs"]}
    decisions,editions,sources=[],[],[]
    with ZipFile(root/ARCHIVE) as arc, TemporaryDirectory(prefix="igfb-descensos-2008-2009-") as folder:
        originals={sha256(arc.read(f)).hexdigest():f for f in arc.namelist()}
        for y,src,ids in reconcile(json.loads(receipt),tables,pilots,catalogue):
            aid=f"serie-a-descenso-original-{y}"; eid=f"relegation_a_b:{y}"
            (Path(folder)/f"{aid}.bin").write_bytes(arc.read(originals[src["sha256"]]))
            editions.append(Edition(eid,"relegation_a_b",y,"CBF","BR"))
            sources.append(Evidence(aid,src["source_url"],src["sha256"],"historical_archive"))
            for cid in ids:
                decisions.append(Decision(f"serie-a-descenso-{y}-{cid}-v1",eid,cid,"relegated",aid,
                                          "igfb:validacao-documental-v1","2026-12-12T17:30:00Z",
                                          "Transição esportiva corroborada; não homologa posição de destino ou juízo administrativo."))
        return materialize_approved(decisions,editions,sources,archive_root=folder)

RECEIPT_DIGEST = "72491e46df8433bdcff05b48270d4f880c5f25adeff03187ce3f0abf25208e39"
