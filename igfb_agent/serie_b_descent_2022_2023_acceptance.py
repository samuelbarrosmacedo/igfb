"""Descensos B→C de 2022–2023, com identidades limitadas a cada evento."""
from hashlib import sha256
import json
from pathlib import Path
import re

from .decisions import Decision, materialize_approved
from .lower_division_descent_pilot import build_pilot
from .lower_division_identity_queue import build_registry_audit
from .registry import Edition, Evidence

ROOT=Path(__file__).resolve().parents[1]
RECEIPT="docs/evidence/serie-b-descensos-2022-2023-recibos.json"
YEARS=(2022,2023)
CLUBS={
 2022:{"CSA":("csa","AL",20045,20045,"Csa","Csa"),
       "Brusque":("brusque","SC",20233,20233,"Brusque","Brusque"),
       "Operário Ferroviário":("operario_pr","PR",20106,20106,"Operário","Operário"),
       "Náutico":("nautico","PE",20023,20023,"Náutico","Náutico")},
 2023:{"Sampaio Corrêa":("sampaio_correa_ma","MA",20056,20056,"Sampaio Corrêa","Sampaio Corrêa"),
       "Tombense":("tombense","MG",34027,34027,"Tombense","Tombense"),
       "Londrina":("londrina","PR",20069,62726,"Londrina","Londrina Esporte Clube S.a.f."),
       "ABC":("abc_rn","RN",20042,20042,"Abc","Abc")},
}
SAF_FPF="https://federacaopr.com.br/noticias/fpf/ato-da-presidencia-no-17-2025/"
SAF_REPORT="https://www.londrinaesporteclube.com.br/materiais/transparencia/Auditoria-Demonstracoes%20Financeiras%202024.pdf#page=16"
SAF_SHA="56e7cb23eafdf102431345ea755efdd8df7d136104f80496a0437e1e2f22bc33"
SAMPAIO="https://www.sampaiocorreafc.com.br/transparencia/"
SAMPAIO_RJ="https://servicos.fferj.com.br/ClubesLigas/ViewTeam?alias=171"


def reconcile(y, receipt, raw, pilot, registry, catalogue):
    clubs=CLUBS[y]; rec=receipt["rule"]; rsssf=f"https://rsssf.org/tablesb/braz{y}.html"
    if (receipt["year"]!=y or receipt["author"]!="RSSSF Brazil" or receipt["rsssf_src"]!=rsssf
            or receipt["scope"]!="only_sporting_continuity_not_legal_entity" or (rec["article"],rec["page"])!=(5,5)
            or sha256(raw).hexdigest()!=receipt["source_sha256"]
            or any(not re.fullmatch(r"[0-9a-f]{64}",h) for h in (rec["sha256"],receipt["cbf_b_sha256"],receipt["cbf_c_sha256"]))):
        raise ValueError("Origem, regulamento ou bytes históricos divergentes")
    t=raw.decode("latin-1")
    if "Author: RSSSF Brazil" not in t or "You are free to copy" not in t:
        raise ValueError("Atribuição do original não reconhecida")
    names="|".join(re.escape(x) for x in clubs)
    pattern=rf"^(1[7-9]|20)\.({names})\s+(38)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*-\s*(\d+)\s+(\d+)\s+(?:\[P\]\s+)?Relegated"
    ranks=[(int(i),n,int(p),*map(int,(j,v,e,d,gf,ga))) for i,n,j,v,e,d,gf,ga,p in re.findall(pattern,t,re.M)]
    if [x[0] for x in ranks]!=[17,18,19,20] or [list(x) for x in ranks]!=receipt["rows"]:
        raise ValueError("Classificação do grupo único divergente")
    if y==2023:
        l=receipt["londrina_continuity"];s=receipt["sampaio_distinction"]
        if (l["from_cbf"],l["to_cbf"],l["club_report_url"],l["club_report_sha256"],l["state_federation_url"],l["observed_cbf_certification_date"],l["same_legal_entity_claim"])!=(
                20069,62726,SAF_REPORT,SAF_SHA,SAF_FPF,"2024-07-24",False):
            raise ValueError("A transição de Londrina exige duas provas institucionais e distinção jurídica")
        if s!={"legacy_proposals_preserved":["sampaio_correa","sampaio_correa_ma"],"chosen_current_editorial_id":"sampaio_correa_ma",
               "source":SAMPAIO,"other_club":SAMPAIO_RJ,"historical_merge":False}:
            raise ValueError("Sampaio de São Luís exige distinção do clube de Saquarema e preservação de chaves")
    r={x["club"]:x for x in registry}; p={x["club"]:x for x in pilot}; d={x["source_club"]:x for x in receipt["registries"]}
    if len(registry)!=4 or len(pilot)!=4 or len(receipt["registries"])!=4 or set(r)!=set(p) or set(r)!=set(d) or set(r)!=set(clubs):
        raise ValueError("A edição exige quatro presenças distintas")
    ids=[]
    for loc,name,pts,*_ in ranks:
        cid,uf,prev,nxt,origin_label,dest_label=clubs[name]
        x,z,q=p[name],r[name],d[name]
        if (catalogue.get(cid)!=uf or x["uf"]!=uf or z["uf"]!=uf
                or (x["position"],x["points"],x["phase"],x["event_year"],x["destination_year"])!=(loc,pts,"classificação final",y,y+1)
                or (x["table"],x["regulation"],x["article"],x["page"],x["regulation_sha256"])!=(receipt["cbf_b"],rec["url"],5,5,rec["sha256"])
                or (z["start"],z["end"],z["origin"],z["destination"],z["destination_table"],z["reference"])!=(
                    str(prev),str(nxt),"B","C",receipt["cbf_c"],SAF_REPORT if name=="Londrina" else None)
                or (q["position"],q["cbf_start"],q["cbf_end"],q["destination_games"],q["cbf_origin_label"])!=(loc,prev,nxt,19,origin_label)
                or not q["destination_label"].endswith(dest_label)):
            raise ValueError(f"Identidade, regra ou presença incorreta: {name}")
        ids.append(cid)
    return ids


def load_accepted_b_c_2022_2023(root=ROOT):
    root=Path(root); folder=root/"docs/evidence"
    payload=(root/RECEIPT).read_bytes()
    if sha256(payload).hexdigest()!=RECEIPT_DIGEST:
        raise ValueError("Recibo foi alterado")
    doc=json.loads(payload)
    if doc["status"]!="observed_not_accepted" or [r["year"] for r in doc["seasons"]]!=list(YEARS):
        raise ValueError("Escopo deste lote de 2022–2023 inválido")
    cat={x["id"]:x["state"] for x in json.loads((root/"config/observatory.json").read_text())["clubs"]}
    rr=build_registry_audit()
    out=[]
    for y,rec in zip(YEARS,doc["seasons"],strict=True):
        aid=f"rsssf-serie-b-{y}-original"
        raw=(folder/f"{aid}.bin").read_bytes()
        ids=reconcile(y,rec,raw,[p for p in build_pilot(y) if p["origin"]=="B"],
                      [r for r in rr if r["year"]==y and r["origin"]=="B"],cat)
        eid=f"relegation_b_c:{y}"
        src=Evidence(aid,rec["rsssf_src"],rec["source_sha256"],"historical_archive")
        ds=[Decision(f"serie-b-descenso-{y}-{cid}-v1",eid,cid,"relegated",aid,"igfb:validacao-documental-v1",
                     "2026-12-12T18:00:00Z","Apenas transição esportiva de origem e destino; não funde identidades históricas ou jurídicas.")
            for cid in ids]
        out.extend(materialize_approved(ds,[Edition(eid,"relegation_b_c",y,"CBF","BR")],[src],archive_root=folder))
    return tuple(out)

RECEIPT_DIGEST = "604b26fa7538105ce29dc1892efdbd994f4cf6f7805fcfc9832073924be39514"
