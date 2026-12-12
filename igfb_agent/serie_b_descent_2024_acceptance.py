"""Aceite documental B→C de 2024; continuidade esportiva não é identidade jurídica."""
from hashlib import sha256
import json
from pathlib import Path
import re

from .decisions import Decision, materialize_approved
from .lower_division_identity_queue import build_registry_audit
from .lower_division_descent_pilot import build_pilot
from .registry import Edition, Evidence

ROOT=Path(__file__).resolve().parents[1]
ARC="rsssf-serie-b-2024-original"
RECEIPT="docs/evidence/serie-b-descensos-2024-recibo.json"
EDITION=Edition("relegation_b_c:2024","relegation_b_c",2024,"CBF","BR")
RSSSF="https://rsssf.org/tablesb/braz2024.html"
ROW=re.compile(r"^(1[7-9]|20)\.(Ponte Preta|Ituano|Brusque|Guarani)\s+(38)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*-\s*(\d+)\s+(\d+)\s+(?:\[P\]\s+)?Relegated",re.M)
CLUBS={
    "Ponte Preta":("ponte_preta","SP",20037,20037),
    "Ituano":("ituano","SP",20281,20281),
    "Brusque":("brusque","SC",20233,63843),
    "Guarani":("guarani","SP",20024,20024),
}
FCF_CAPTURE="https://web.archive.org/web/20251206181023id_/https://fcf-sc.s3.sa-east-1.amazonaws.com/wp-content/uploads/2025/08/07170842/Resolucao-de-Diretoria-No-27-de-21.07.2025.-Filiacao-ao-Brusque-S.A.F.pdf"
FCF_DIGEST="cf842e47a8447f98c891640ead7b6329115a0ea71b06a3d888d64ab4f5949e1d"


def reconcile(raw, receipt, pilot, registry, cat):
    m=receipt["source"]; rec=receipt["rule"]; exc=receipt["registry_exception"]
    if (receipt["status"]!="observed_not_accepted" or receipt["origin_year"]!=2024 or receipt["destination_year"]!=2025
            or receipt["scope"]!="only_event_sporting_continuity_not_legal_entity"
            or (rec["article"],rec["page"])!=(5,6)
            or (m["rsssf_url"],m["rsssf_author"],m["rsssf_sha256"])!=(RSSSF,"Karel Stokkermans",SOURCE_DIGEST)
            or any(not re.fullmatch(r"[0-9a-f]{64}",h) for h in (m["cbf_b_sha256"],m["cbf_c_sha256"],rec["sha256"]))):
        raise ValueError("Regra, procedência ou temporada do lote B→C 2024 inválida")
    t=raw.decode("latin1")
    if "Author: Karel Stokkermans" not in t or "You are free to copy this document" not in t:
        raise ValueError("Arquivo sem atribuição ou licença de cópia esperada")
    rows=[(int(i),n,int(p),*map(int,(j,v,e,d,gf,ga))) for i,n,j,v,e,d,gf,ga,p in ROW.findall(t)]
    if [x[0] for x in rows]!=[17,18,19,20] or [list(x) for x in rows]!=receipt["rows"]:
        raise ValueError("Classificação da Série B diverge")
    if (exc["club"],exc["before"],exc["after"],exc["archive_url"],exc["facsimile_sha256"],exc["fcf_pdf_checked"])!=(
            "Brusque",20233,63843,FCF_CAPTURE,FCF_DIGEST,True) or exc["articles"]!={
                "page":1,"affiliation_replacement":1,"sporting_rights_transfer_fcf_and_cbf":2}:
        raise ValueError("Troca do cadastro Brusque precisa dos artigos 1 e 2 da FCF")
    q={p["club"]:p for p in pilot}
    d={p["club"]:p for p in registry}
    dest={p["club"]:p for p in receipt["registries"]}
    if (len(pilot)!=4 or len(registry)!=4 or len(receipt["registries"])!=4
            or set(q)!=set(d) or set(q)!=set(dest) or set(q)!=set(CLUBS)):
        raise ValueError("Presenças de 2025 incompletas")
    ids=[]
    for pos,name,pts,*_ in rows:
        cid,uf,start,end=CLUBS[name]
        p,x,y=q[name],d[name],dest[name]
        if (cat.get(cid)!=uf or p["uf"]!=uf or x["uf"]!=uf
                or (p["position"],p["points"],p["phase"],p["event_year"],p["destination_year"])!=(pos,pts,"classificação final",2024,2025)
                or (p["table"],p["regulation"],p["article"],p["page"])!=(m["cbf_b"],rec["mirror"],5,6)
                or (x["start"],x["end"],x["origin"],x["destination"],x["destination_table"])!=(str(start),str(end),"B","C",m["cbf_c"])
                or (y["position"],y["cbf_start"],y["cbf_end"],y["destination_games"])!=(pos,start,end,19)
                or not y["destination_label"].endswith("Brusque Futebol Clube Saf" if name=="Brusque" else name)
                or (x["reference"]!=(exc["fcf_resolution_27_2025"] if name=="Brusque" else None))):
            raise ValueError(f"Presença, origem ou cadastro da passagem não conciliado: {name}")
        ids.append(cid)
    return ids


def load_accepted_b_c_2024(root=ROOT):
    root=Path(root); folder=root/"docs/evidence"
    raw=(folder/f"{ARC}.bin").read_bytes()
    rec=(root/RECEIPT).read_bytes()
    if sha256(raw).hexdigest()!=SOURCE_DIGEST or sha256(rec).hexdigest()!=RECEIPT_DIGEST:
        raise ValueError("Evidência B→C 2024 foi alterada")
    p=[x for x in build_pilot(2024) if x["origin"]=="B"]
    r=[x for x in build_registry_audit() if x["year"]==2024 and x["origin"]=="B"]
    c={x["id"]:x["state"] for x in json.loads((root/"config/observatory.json").read_text())["clubs"]}
    clubs=reconcile(raw,json.loads(rec),p,r,c)
    source=Evidence(ARC,RSSSF,SOURCE_DIGEST,"historical_archive")
    ds=[Decision(f"serie-b-descenso-2024-{cid}-v1",EDITION.edition_id,cid,"relegated",ARC,
                 "igfb:validacao-documental-v1","2026-12-12T17:30:00Z",
                 "Transição esportiva B→C observada; o Brusque tem sucessão FCF explícita sem unificação jurídica.") for cid in clubs]
    return materialize_approved(ds,[EDITION],[source],archive_root=folder)

SOURCE_DIGEST = "44c115c74461f29613b4922cac7720be4c253d044ed7cdb45dbc073e6e33f3b8"
RECEIPT_DIGEST = "b4decf6c376a9e0d23b2bc6ee7bd74f87b7cd1b5dd7c529830fac580df3a5d7b"
