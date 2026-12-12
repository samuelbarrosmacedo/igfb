"""Doze descensos B→C em 2019–2021, limitados às edições e sem pontos."""
from hashlib import sha256
import json
from pathlib import Path
import re

from .decisions import Decision, materialize_approved
from .lower_division_descent_pilot import build_pilot
from .registry import Edition, Evidence

ROOT=Path(__file__).resolve().parents[1]
RECEIPT="docs/evidence/serie-b-descensos-2019-2021-recibos.json"
YEARS=(2019,2020,2021)
CLUBS={
 2019:{"Londrina":("londrina","PR",20069,20069,"Londrina","B"),
       "São Bento":("sao_bento_sorocaba","SP",20110,20110,"São Bento","B"),
       "Criciúma":("criciuma","SC",20019,20019,"Criciúma","B"),
       "Vila Nova":("vila_nova_go","GO",20079,20079,"Vila Nova","A")},
 2020:{"Figueirense":("figueirense","SC",53853,20040,"Figueirense","B"),
       "Paraná":("parana","PR",20015,20015,"Paraná","B"),
       "Botafogo/SP":("botafogo_sp","SP",56654,56654,"Botafogo","B"),
       "Oeste":("oeste_sp","SP",21853,21853,"Oeste","B")},
 2021:{"Remo":("remo","PA",20022,20022,"Remo","A"),
       "Vitória":("vitoria","BA",20018,20018,"Vitória","A"),
       "Confiança":("confianca","SE",20067,20067,"Confiança","A"),
       "Brasil de Pelotas":("brasil_pelotas","RS",20090,20090,"Brasil","A")},
}
PILOT_NAME={"Botafogo/SP":"Botafogo"}
FGF_2019="https://www.fgf.esp.br/pt/noticias/view.php?q=21758"
FIG_FGF="https://www.fgf.esp.br/pt/noticias/view.php?q=22746"
FIG_SHA="1dbc6e342108d2ae34610ee5a1759af96b65f39ad19bd5fc7542196cd6c3f76d"


def reconcile(y,receipt,raw,pilot,catalogue):
    clubs=CLUBS[y];rec=receipt["rule"];rsssf=f"https://rsssf.org/tablesb/braz{y}.html"
    page=5 if y==2021 else 6
    if (receipt["year"]!=y or receipt["author"]!="RSSSF Brazil" or receipt["rsssf_url"]!=rsssf
            or (rec["article"],rec["page"])!=(5,page) or sha256(raw).hexdigest()!=receipt["rsssf_sha256"]
            or any(not re.fullmatch(r"[0-9a-f]{64}",h) for h in (rec["sha256"],receipt["origin_sha256"],receipt["destination_sha256"]))):
        raise ValueError("Regra, origem ou evidência B→C alterada")
    text=raw.decode("latin-1")
    if "Author: RSSSF Brazil" not in text or "You are free to copy" not in text:
        raise ValueError("Atribuição do arquivo original não localizada")
    names="|".join(re.escape(x) for x in clubs)
    pat=rf"^(1[7-9]|20)\.({names})\s+(38)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*-\s*(\d+)\s+(\d+)\s+(?:\[P\]\s+)?Relegated"
    ranked=[(int(i),n,int(p),*map(int,(j,v,e,d,gf,ga))) for i,n,j,v,e,d,gf,ga,p in re.findall(pat,text,re.M)]
    if [r[0] for r in ranked]!=[17,18,19,20] or [list(r) for r in ranked]!=receipt["rows"]:
        raise ValueError("Classificação final não coincide com a fonte")
    if y==2019 and (receipt["primary_named_descents"]!=FGF_2019 or {r[2] for r in ranked}!={39}):
        raise ValueError("Empate de 2019 deve ser preservado, com ordem da tabela")
    if y==2020:
        f=receipt["figueirense_sporting_scope"]
        if (f["source_named_descents"],f["association_report_sha256"],f["registry_from"],f["registry_to"],f["legal_equivalence"])!=(
                FIG_FGF,FIG_SHA,53853,20040,False) or not f["association_report"].startswith("https://fcf.com.br/"):
            raise ValueError("Continuidade esportiva Figueirense documentada; não equiparar entidades")
    numeric={r["archive_label"]:r for r in receipt["registries"]}
    scout={r["club"]:r for r in pilot}
    if len(numeric)!=4 or len(receipt["registries"])!=4 or len(scout)!=4 or len(pilot)!=4 or set(numeric)!=set(clubs):
        raise ValueError("Quatro presenças distintas são obrigatórias em cada temporada")
    ids=[]
    for place,label,points,*_ in ranked:
        cid,uf,u,v,cbf,group=clubs[label]
        p=scout[PILOT_NAME.get(label,label)]
        t=numeric[label]
        if (p["uf"]!=uf or catalogue.get(cid)!=uf or (p["position"],p["points"],p["phase"],p["event_year"],p["destination_year"])!=(
                place,points,"classificação final",y,y+1)
                or (p["table"],p["presence"],p["regulation"],p["article"],p["page"],p["regulation_sha256"])!=(
                    receipt["origin_url"],receipt["destination_url"],rec["url"],5,page,rec["sha256"])
                or (t["position"],t["start"],t["end"],t["cbf_label"],t["destination_group"],t["destination_games"])!=(
                    place,u,v,cbf,group,19 if y==2021 else 18)):
            raise ValueError(f"Identidade ou presença na Série C não comprovada: {label}")
        ids.append(cid)
    return ids


def load_accepted_b_c_2019_2021(root=ROOT):
    root=Path(root);folder=root/"docs/evidence";rb=(root/RECEIPT).read_bytes()
    if sha256(rb).hexdigest()!=RECEIPT_DIGEST:
        raise ValueError("Recibo B→C 2019–2021 foi alterado")
    data=json.loads(rb)
    if data["status"]!="observed_not_accepted" or [r["year"] for r in data["seasons"]]!=list(YEARS):
        raise ValueError("Lote deve conter as três edições originais")
    cat={x["id"]:x["state"] for x in json.loads((root/"config/observatory.json").read_text())["clubs"]}
    out=[]
    for y,rec in zip(YEARS,data["seasons"],strict=True):
        aid=f"rsssf-serie-b-{y}-original";eid=f"relegation_b_c:{y}"
        raw=(folder/f"{aid}.bin").read_bytes()
        ids=reconcile(y,rec,raw,[p for p in build_pilot(y) if p["origin"]=="B"],cat)
        src=Evidence(aid,rec["rsssf_url"],rec["rsssf_sha256"],"historical_archive")
        ds=[Decision(f"serie-b-descenso-{y}-{c}-v1",eid,c,"relegated",aid,"igfb:validacao-documental-v1",
              "2026-12-12T18:00:00Z","Classificação final e trajetória à Série C verificadas no recorte; sem identidade jurídica presumida.") for c in ids]
        out.extend(materialize_approved(ds,[Edition(eid,"relegation_b_c",y,"CBF","BR")],[src],archive_root=folder))
    return tuple(out)

RECEIPT_DIGEST = "2d18ebbfc8198372de25a58fdd0d1621da5e420babfceab02b3954b81bc1700b"
