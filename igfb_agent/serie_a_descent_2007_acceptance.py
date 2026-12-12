"""Aceite do fato de 2007 via registro CBF de destino, sem fingir acesso ao REC de origem."""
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

RECEIPT = "docs/evidence/serie-a-descensos-2007-recibo.json"
EDITION = Edition("relegation_a_b:2007", "relegation_a_b", 2007, "CBF", "BR")
EVIDENCE_ID = "serie-a-descenso-original-2007"
FGF = "https://www.fgf.esp.br/pt/noticias/view.php?q=19339"
NAMES = {
    "corinthians":("Corinthians","SP","20001","Corinthians",2),
    "juventude":("Juventude","RS","20027","Juventude",2),
    "parana":("Paraná","PR","20015","Parana",2),
    "america_rn":("América-RN","RN","20030","América",1),
}


def reconcile(rec, table, p, catalog):
    rule=p["regulation"]; dest=rec["destination_rule"]; institution=rec["institutional_corroboration"]
    if (rec["status"]!="observed_not_accepted" or rec["year"]!=2007
            or rec["scope"]!="documented_fact_not_origin_regulation"
            or rec["original_serie_a_regulation_missing"] is not True or rule["primary_text_verified"] is not False
            or rule["document_url"] is not None or dest!=rule["next_tier_primary_corroboration"]
            or dest["not_the_original_serie_a_regulation"] is not True
            or dest["entry_criterion"]!={"article":2,"bottom_clubs":4,"clause":"b","page":1}
            or dest["named_entries_article"]!=3 or dest["year"]!=2008
            or institution!={"publisher":"FGF","url":FGF,"exact_clubs":sorted(NAMES)}
            or not re.fullmatch(r"[0-9a-f]{64}",rec["sha256_pdf"])):
        raise ValueError("É indispensável comprovar o destino sem alegar REC original da Série A")
    if (table["source_kind"]!="archived_rsssf" or table["approved"] is not False
            or table["sha256"]!=rec["sha256_archived_standings"]
            or table["rows"][-4:]!=rec["archived_bottom_four"] or p["next_serie_b_year"]!=2008):
        raise ValueError("Posições de origem não conciliadas")
    fixtures={k["url"]:k for k in rec["destination_fixtures"]}
    events={r["club_id_candidate"]:r for r in p["rows"]}
    if len(fixtures)!=2 or len(events)!=4 or set(events)!=set(NAMES):
        raise ValueError("Fichas de destino incompletas")
    for cid,(raw,uf,cbf,name,page) in NAMES.items():
        a=next((k for k in rec["archived_bottom_four"] if k["source_club"]==raw),None)
        fact=events[cid]; f=fixtures.get(fact["next_serie_b_participation_evidence_url"])
        if (a is None or catalog.get(cid)!=uf or dest["named_entries_by_page"].get(cid)!=page
                or fact["approved"] is not False or (a["position"],a["points"],a["played"])
                !=(fact["serie_a_position"],fact["serie_a_points"],38)
                or not f or "Série B ㆍ 2008" not in f["title"] or f["teams"].get(cbf)!=name
                or not re.fullmatch(r"[0-9a-f]{64}",f["sha256"])):
            raise ValueError(f"Identidade ou presença em 2008 não confirmada para {cid}")
    return tuple(NAMES)


def load_accepted_a_b_2007(root=ROOT):
    root=Path(root)
    raw=(root/RECEIPT).read_bytes()
    if sha256(raw).hexdigest()!=RECEIPT_DIGEST:
        raise ValueError("Recibo A→B de 2007 foi alterado")
    t=next(x for x in build_review(root)["tables"] if x["year"]==2007)
    p=next(x for x in build_descent_pilot(root)["editions"] if x["year"]==2007)
    c={x["id"]:x["state"] for x in json.loads((root/"config/observatory.json").read_text())["clubs"]}
    ids=reconcile(json.loads(raw),t,p,c)
    source=Evidence(EVIDENCE_ID,t["source_url"],t["sha256"],"historical_archive")
    with ZipFile(root/ARCHIVE) as a, TemporaryDirectory(prefix="igfb-descensos-2007-") as folder:
        paths=[f for f in a.namelist() if sha256(a.read(f)).hexdigest()==t["sha256"]]
        if len(paths)!=1:
            raise ValueError("Original licenciado de 2007 ausente ou ambíguo")
        (Path(folder)/f"{EVIDENCE_ID}.bin").write_bytes(a.read(paths[0]))
        decisions=[Decision(f"serie-a-descenso-2007-{cid}-v1",EDITION.edition_id,cid,"relegated",EVIDENCE_ID,
                            "igfb:validacao-documental-v1","2026-12-12T17:30:00Z",
                            "REC CBF da B 2008 declara a transição nominalmente; REC de origem não verificado.") for cid in ids]
        return materialize_approved(decisions,[EDITION],[source],archive_root=folder)

RECEIPT_DIGEST = "2bef1e34a3b787b6ef1ccd4e2314a0d14c166bd7e6b8c88fd95c92ad722e188f"
