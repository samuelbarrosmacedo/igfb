"""Confronto oficial dos placares C2016 com o recibo de 180 partidas RSSSF."""
from pathlib import Path
import json
import re
import hashlib
import sys

NAMES={20022:"Remo/PA",20030:"América/RN",20042:"ABC/RN",20048:"Fortaleza/CE",20063:"Botafogo/PB",
20067:"Confiança/SE",20077:"River/PI",20108:"ASA/AL",20800:"Cuiabá/MT",21788:"Salgueiro/PE",
20009:"Portuguesa/SP",20024:"Guarani/SP",20027:"Juventude/RS",20061:"Botafogo/SP",
20221:"Mogi Mirim/SP",20379:"Ypiranga/RS",20804:"Macaé/RJ",21791:"Guaratinguetá/SP",21926:"Boa Esporte/MG",34027:"Tombense/MG"}
GROUPS={"A":list(NAMES)[:10],"B":list(NAMES)[10:]}
TARGET_IDS={"América/RN":20030,"River/PI":20077,"Portuguesa/SP":20009,"Guaratinguetá/SP":21791}
MATCH_SHA="74fb9560a739e2cff6bfeeeae20fddc833a436a96f9f7cfc4f518f6d4fa3d5bb"
def check(x,msg):
    if not x:raise ValueError(msg)
def digest(obj):return hashlib.sha256(json.dumps(obj,ensure_ascii=False,separators=(",",":"),sort_keys=True).encode()).hexdigest()
def validate(d,old):
    check(d["accepted_results"]==0 and not d["origin_table_verified"],"Promoção indevida")
    check(d["old_source_sha256"]==old["sources"]["rsssf-c2016.html"]["sha256"],"Fonte comparada divergente")
    games=d["matches"]
    check(len(games)==180 and len({r[0] for r in games})==len({r[1] for r in games})==180,"Resultados duplicados")
    check(digest(sorted(games))==d["normalized_sha256"]==MATCH_SHA,"Hash normalizado divergente")
    check(len(d["sources"])==18 and {r["round"] for r in d["sources"]}==set(range(1,19)),"Rodadas ausentes")
    for x in d["sources"]:
        a=[r for r in games if r[2]==x["round"]]
        check(len(a)==10 and len({c for r in a for c in r[5:7]})==20 and {r[0] for r in a}==set(x["match_ids"]),"Rodada divergente")
        check(re.fullmatch("[0-9a-f]{64}",x["response_sha256"]) is not None,"SHA inválido")
    for group,ids in GROUPS.items():
        a=[r for r in games if r[3]==group]
        check(len(a)==90 and {(r[5],r[6]) for r in a}=={(h,a) for h in ids for a in ids if h!=a},"Grade fora do grupo")
    a={(NAMES[r[5]],NAMES[r[6]]):(r[7],r[8]) for r in games}
    b={(r[0],r[3]):(r[1],r[2]) for r in old["c_2016_matches"]}
    check(len(a)==len(b)==180 and a==b,"Placar independente divergente")
    check(d["candidate_cbf_ids"]==TARGET_IDS,"Identidade externa divergente")
    check(d["mogi_points"]=={"field":22,"reported_after_penalty":18,"official_decision_verified":False},"Sanção não comprovada")
    check(d["withdrawal"]=={"club":"Guaratinguetá/SP","replacement":"Ituano/SP","actual_destination_games":0},"Desistência confundida com presença")
    return True
def build(folder):
    old=json.loads((folder/"recibo.json").read_text());raw=json.loads((folder/"cbf-c2016-normalized.json").read_text())
    games=sorted([g["id"],g["number"],g["round"],g["group"],g["date"],g["home"]["id"],g["away"]["id"],g["home"]["goals"],g["away"]["goals"]] for g in raw["matches"])
    d=dict(matches=games,sources=raw["sources"],normalized_sha256=digest(games),
           old_source_sha256=old["sources"]["rsssf-c2016.html"]["sha256"],candidate_cbf_ids=TARGET_IDS,
           mogi_points=old["mogi_points"],withdrawal={"club":"Guaratinguetá/SP","replacement":"Ituano/SP","actual_destination_games":0},
           origin_table_verified=False,accepted_results=0)
    validate(d,old);return d
if __name__=="__main__":
    print(json.dumps(build(Path(sys.argv[1])),ensure_ascii=False,indent=2))
