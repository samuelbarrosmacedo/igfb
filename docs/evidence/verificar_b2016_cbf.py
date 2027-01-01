"""Replay independente de placares oficiais da B2016; não é tabela original CBF."""
from collections import Counter,defaultdict
from pathlib import Path
from html import unescape
import hashlib
import json
import re
import sys

# Identidades observadas no recorte, sem alterar cadastros históricos.
CLUBS={20093:"Atlético/GO",20058:"Avaí",20012:"Vasco da Gama",20006:"Bahia",20023:"Náutico",
20069:"Londrina",20032:"CRB",20019:"Criciúma",21725:"Luverdense",20031:"Ceará",
20090:"Brasil de Pelotas",20079:"Vila Nova",20028:"Goiás",20017:"Paysandu",20015:"Paraná",
21853:"Oeste",20076:"Joinville",20219:"Tupi",20007:"Bragantino",20056:"Sampaio Corrêa"}
ORIGINAL_HASHES={"fgf-b2016.html":"fefbbd040eb8bb6c6b18c627923adca24b9c74e955b85b62465a27d3a0b26927",
"rsssf-b2016.html":"669f0a6a8b639131ff1376f5bd0de9e343d81caa7c53edd406f597d180d91ad5",
"rec-b2016.pdf":"bdeaa90868dd56b09a73c4115aa51f7a4acdd90e1fea97c0e3c7905ec922d1b6"}
MATCH_SHA="ef05ae51e8bc8dcef9d825ba88c5e3b3fbfeb3132b99bb9160964a60e19a571f"
def check(x,msg):
    if not x:raise ValueError(msg)
def digest(obj):return hashlib.sha256(json.dumps(obj,ensure_ascii=False,separators=(",",":"),sort_keys=True).encode()).hexdigest()
def standings(matches):
    values=defaultdict(Counter)
    for _,_,_,_,h,a,hg,ag in matches:
        for c,gf,ga in [(h,hg,ag),(a,ag,hg)]:
            values[c].update(dict(j=1,v=int(gf>ga),e=int(gf==ga),d=int(gf<ga),gf=gf,ga=ga))
    rows={i:[3*n["v"]+n["e"],n["j"],n["v"],n["e"],n["d"],n["gf"],n["ga"]] for i,n in values.items()}
    key=lambda i:(rows[i][0],rows[i][2],rows[i][5]-rows[i][6],rows[i][5])
    check(len({key(i) for i in rows})==20,"Desempate incompleto")
    return [(i,rows[i]) for i in sorted(rows,key=key,reverse=True)]
def validate(d):
    check(d["accepted_results"]==0 and not d["origin_table_verified"],"Promoção incorreta")
    check(d["source_file_hashes"]==ORIGINAL_HASHES,"Fontes divergentes")
    games=d["matches"]
    check(len(games)==380 and len({g[0] for g in games})==len({g[1] for g in games})==380,"IDs de jogos duplicados")
    check({(g[4],g[5]) for g in games}=={(h,a) for h in CLUBS for a in CLUBS if h!=a},"Grade incompleta")
    check(digest(sorted(games))==d["normalised_sha256"]==MATCH_SHA,"Hash de partidas incorreto")
    check(len(d["sources"])==38 and {r["round"] for r in d["sources"]}==set(range(1,39)),"Rodadas ausentes")
    for r in d["sources"]:
        round_games=[g for g in games if g[2]==r["round"]]
        check(len(round_games)==10 and {c for g in round_games for c in g[4:6]}==set(CLUBS),"Rodada incompleta")
        check({g[0] for g in round_games}==set(r["match_ids"]),"Vínculo de rodada divergente")
        check(re.fullmatch(r"[0-9a-f]{64}",r["response_sha256"]) is not None,"Hash de rodada inválido")
    recomputed=standings(games)
    check(len(d["standings"])==20 and [x["position"] for x in d["standings"]]==list(range(1,21)),"Tabela incompleta")
    for n,(row,(i,v)) in enumerate(zip(d["standings"],recomputed),1):
        check(row["cbf_id"]==i and row["historical_name"]==CLUBS[i] and row["values"]==v==row["rsssf"],"Divergência RSSSF")
        fgf=v.copy()
        if i==20007:fgf[-1]=52
        check(row["fgf"]==fgf,"Divergência FGF omitida/alterada")
    check([i for i,_ in recomputed[-4:]]==[20076,20219,20007,20056],"Corte divergente")
    check(d["total_goals"]==sum(g[-2]+g[-1] for g in games)==894 and d["fgf_reported_total_goals"]==895,"Total de gols divergente")
    check(d["bragantino_matches"]==[g for g in games if 20007 in g[4:6]],"Recibo Bragantino incompleto")
    check(recomputed[-2][1]==[32,38,8,8,22,30,54],"Totais Bragantino divergentes")
    return True
def build(folder):
    for f,sha in ORIGINAL_HASHES.items():check(hashlib.sha256((folder/f).read_bytes()).hexdigest()==sha,"Original alterado: "+f)
    raw=json.loads((folder/"cbf-b2016-normalized.json").read_text())
    games=sorted([g["id"],g["number"],g["round"],g["date"],g["home"]["id"],g["away"]["id"],g["home"]["goals"],g["away"]["goals"]] for g in raw["matches"])
    rr=(folder/"rsssf-b2016.html").read_text().split('==== Série B ====',1)[1]
    rsssf={}
    for m in re.finditer(r"^\s*(\d+)\.\s*(.*?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-(\d+)\s+(\d+)",rr,re.M):
        p,name,j,v,e,d,gf,ga,pts=m.groups();rsssf[int(p)]=(name,list(map(int,[pts,j,v,e,d,gf,ga])))
    fgf={}
    fgf_raw=(folder/"fgf-b2016.html").read_text()
    check("895 gols marcados" in unescape(fgf_raw),"Total FGF não encontrado")
    for line in fgf_raw.splitlines():
        t=" ".join(unescape(re.sub(r"<[^>]*>"," ",line)).split())
        m=re.fullmatch(r"(\d+)º\s*(.*?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+([-+]?\d+)",t)
        if m:
            pos,name,*n=m.groups();fgf[int(pos)]=(name,list(map(int,n[:-1])))
    check(len(rsssf)==len(fgf)==20,"Tabela externa incompleta")
    rows=[]
    for pos,(i,val) in enumerate(standings(games),1):
        check(rsssf[pos][0]==CLUBS[i],"Identidade divergente")
        rows.append(dict(position=pos,cbf_id=i,historical_name=CLUBS[i],values=val,rsssf=rsssf[pos][1],fgf=fgf[pos][1]))
    d=dict(matches=games,sources=raw["sources"],normalised_sha256=digest(games),standings=rows,
           source_file_hashes=ORIGINAL_HASHES,total_goals=sum(r[-2]+r[-1] for r in games),
           bragantino_matches=[g for g in games if 20007 in g[4:6]],fgf_reported_total_goals=895,origin_table_verified=False,accepted_results=0)
    validate(d);return d
if __name__=="__main__":
    print(json.dumps(build(Path(sys.argv[1])),ensure_ascii=False,indent=2))
