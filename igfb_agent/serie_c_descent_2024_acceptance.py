"""Quatro descensos da primeira fase C→D de 2024, sem pontos."""
from hashlib import sha256
import json
from pathlib import Path
import re

from .decisions import Decision, materialize_approved
from .lower_division_descent_pilot import build_pilot
from .lower_division_identity_queue import build_registry_audit
from .registry import Edition, Evidence
from .serie_b_descent_2024_acceptance import ARC, RSSSF, SOURCE_DIGEST

ROOT=Path(__file__).resolve().parents[1]
RECEIPT="docs/evidence/serie-c-descensos-2024-recibo.json"
EDITION=Edition("relegation_c_d:2024","relegation_c_d",2024,"CBF","BR")
ROW=re.compile(r"^(1[7-9]|20)\.(Sampaio Corrêa|Aparecidense|Ferroviário|São José)\s+(19)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*-\s*(\d+)\s+(\d+)\s+(?:\[[RP]\]\s+)?Relegated",re.M)
CLUBS={
    "Sampaio Corrêa":("sampaio_correa_ma","MA",20056,"A2"),
    "Aparecidense":("aparecidense","GO",21889,"A5"),
    "Ferroviário":("ferroviario_ce","CE",20091,"A3"),
    "São José":("sao_jose_rs","RS",20319,"A8"),
}


def reconcile(raw,receipt,pilot,registry,catalogue):
    cbf=receipt["cbf"];rec=receipt["rule"];arc=receipt["archive"]
    if (receipt["status"]!="observed_not_accepted" or receipt["year"]!=2024 or receipt["destination_year"]!=2025
            or receipt["source_phase"]!="primeira_fase" or (rec["article"],rec["page"])!=(6,5)
            or (arc["author"],arc["url"],arc["sha256"])!=("Karel Stokkermans",RSSSF,SOURCE_DIGEST)
            or any(not re.fullmatch(r"[0-9a-f]{64}",h) for h in (cbf["source_sha256"],cbf["destination_sha256"],rec["sha256"]))):
        raise ValueError("Regra, fase ou procedência C→D 2024 diverge")
    t=raw.decode("latin-1")
    if "Author: Karel Stokkermans" not in t or "You are free to copy this document" not in t:
        raise ValueError("Atribuição ou licença do acervo ausente")
    rows=[(int(i),n,int(p),*map(int,(j,v,e,d,gf,ga))) for i,n,j,v,e,d,gf,ga,p in ROW.findall(t)]
    if [r[0] for r in rows]!=[17,18,19,20] or [list(x) for x in rows]!=receipt["observed"]:
        raise ValueError("A primeira fase da Série C não coincide com o acervo")
    p={x["club"]:x for x in pilot};r={x["club"]:x for x in registry}
    ds={x["archive_name"]:x for x in receipt["registries"]}
    if len(pilot)!=4 or len(registry)!=4 or len(receipt["registries"])!=4 or set(p)!=set(r) or set(p)!=set(ds) or set(p)!=set(CLUBS):
        raise ValueError("As quatro presenças de 2025 não estão demonstradas")
    ids=[]
    for place,club,points,*_ in rows:
        cid,uf,code,group=CLUBS[club]
        z,x,y=p[club],r[club],ds[club]
        if (catalogue.get(cid)!=uf or z["uf"]!=uf or x["uf"]!=uf
                or (z["event_year"],z["destination_year"],z["phase"],z["position"],z["points"])!=(2024,2025,"primeira fase",place,points)
                or (z["table"],z["regulation"],z["article"],z["page"])!=(cbf["source_url"],rec["url"],6,5)
                or (x["start"],x["end"],x["origin"],x["destination"],x["destination_table"],x["reference"])!=(
                    str(code),str(code),"C","D",cbf["destination_url"],None)
                or (y["position"],y["cbf_start"],y["cbf_end"],y["destination_group"],y["origin_label"])!=(place,code,code,group,club)):
            raise ValueError(f"Identidade, fase ou grupo na Série D incorreto: {club}")
        ids.append(cid)
    return ids


def load_accepted_c_d_2024(root=ROOT):
    root=Path(root);folder=root/"docs/evidence"
    raw=(folder/f"{ARC}.bin").read_bytes();rep=(root/RECEIPT).read_bytes()
    if sha256(raw).hexdigest()!=SOURCE_DIGEST or sha256(rep).hexdigest()!=RECEIPT_DIGEST:
        raise ValueError("Evidência C→D 2024 foi alterada")
    p=[x for x in build_pilot(2024) if x["origin"]=="C"]
    r=[x for x in build_registry_audit() if x["year"]==2024 and x["origin"]=="C"]
    c={x["id"]:x["state"] for x in json.loads((root/"config/observatory.json").read_text())["clubs"]}
    ids=reconcile(raw,json.loads(rep),p,r,c)
    source=Evidence(ARC,RSSSF,SOURCE_DIGEST,"historical_archive")
    ds=[Decision(f"serie-c-descenso-2024-{cid}-v1",EDITION.edition_id,cid,"relegated",ARC,"igfb:validacao-documental-v1",
                 "2026-12-12T18:00:00Z","Quatro últimos da primeira fase da Série C e inscritos na Série D seguinte.") for cid in ids]
    return materialize_approved(ds,[EDITION],[source],archive_root=folder)

RECEIPT_DIGEST = "733ef8155c20afaf4343913d159c6608c70b1980e1717050eb81ddb8fe8d90ab"
