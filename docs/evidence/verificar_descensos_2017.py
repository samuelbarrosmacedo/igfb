"""Reproduz C2017 a partir de placares CBF normalizados e fontes de confronto.
Os dados originais de atletas não são retidos nem publicados.
"""
from pathlib import Path
from collections import Counter
from html import unescape
import hashlib
import json
import re
import sys

GROUPS={
"A": {20056:"Sampaio Corrêa/MA",20045:"CSA/AL",20048:"Fortaleza/CE",20067:"Confiança/SE",21788:"Salgueiro/PE",20800:"Cuiabá/MT",20022:"Remo/PA",20063:"Botafogo/PB",20029:"Moto Club/MA",20108:"ASA/AL"},
"B": {20110:"São Bento/SP",20219:"Tupi/MG",34027:"Tombense/MG",20065:"Volta Redonda/RJ",20076:"Joinville/SC",20061:"Botafogo/SP",20379:"Ypiranga/RS",20007:"Bragantino/SP",20804:"Macaé/RJ",20221:"Mogi Mirim/SP"}
}
EXPECTED={20029:[20,18,5,5,8,18,20],20108:[13,18,2,7,9,11,23],
          20804:[19,18,5,4,9,16,28],20221:[13,18,3,4,11,15,34]}
B_DEST=[("Luverdense","MT","Luverdense Esporte Clube",21725,"luverdense"),("Santa Cruz","PE","Santa Cruz Esporte Clube",20039,"santa_cruz"),("ABC","RN","ABC Futebol Clube",20042,"abc_rn"),("Náutico","PE","Clube Náutico Capibaribe",20023,"nautico")]
C_DEST=[("Moto Club","MA","Moto Club de São Luís",20029),("ASA","AL","Agrem. Sportiva Arapiraquense - ASA",20108),("Macaé","RJ","Macaé Esporte Futebol Clube",20804),("Mogi Mirim","SP","Mogi Mirim Esporte Clube",20221)]
PRIOR_SHA="fc7f4d9fa7e88ffe8fe4955cf085c6ba370bd2a4635b6a740ddd59a4ef89eecc"
SOURCE_HASHES={'rsssf-c2017.html': '0b27904b4e286d6bb80d649f9ccd2895fda89bf53f976671bec65f0a9a479a18', 'uol-c2017.html': '8d218e28d0d21a398e6711037dbc18f3519d6f49b78115011828300380f6eb20', 'rec-c2017.pdf': '08c5d085da957a10f93ae7fd90ee730be315ddee6d2adac15e97207bf28b90f3', 'rec-c2018.pdf': 'c58167399d0f27a67f2d9c791a5741446ed60fda758f727a11d911a28e64b0cc', 'rec-d2018.pdf': '58fd5aa761bd285b1b701948e63e623e4f8bb0b1eda1db434c49db1a5cb4704c', 'rsssf-d2018.html': '7f19b3774bcb97b6daf60a86a7e1c3269f380be97145af1f02f84431d3030a2c'}
MATCH_SHA="7f3d0f6ad88ab279e2948d611ab661be23135871014d7bb8f2778b014dad8b57"
def check(x,msg):
    if not x:raise ValueError(msg)
def clean(x):return " ".join(unescape(re.sub(r"<[^>]*>"," ",x)).split())
def rows(t):
    for m in re.finditer(r"<tr[^>]*>(.*?)</tr>",t,re.I|re.S):
        yield [clean(x) for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>",m.group(1),re.I|re.S)]
def fixtures(t,end):
    phase=t.split("First Phase",1)[1].split(end,1)[0]
    return [[a.strip(),int(gf),int(ga),b.strip()] for a,gf,ga,b in re.findall(r"^\s*([^\n\[\]<]+?/[^\s]+)\s+(\d+)\s*-\s*(\d+)\s+([^\n\[\]<]+?/[^\s]+)\s*$",phase,re.M)]
def totals(games,club):
    n=Counter()
    for _,_,_,_,_,h,a,hg,ag in games:
        if club not in (h,a):continue
        gf,ga=(hg,ag) if h==club else (ag,hg)
        n.update({"j":1,"v":int(gf>ga),"e":int(gf==ga),"d":int(gf<ga),"gf":gf,"ga":ga})
    return [3*n["v"]+n["e"],n["j"],n["v"],n["e"],n["d"],n["gf"],n["ga"]]
def compact(g):
    return [g["id"],g["number"],g["round"],g["group"],g["date"].strip(),g["home"]["id"],g["away"]["id"],g["home"]["goals"],g["away"]["goals"]]
def digest(obj):
    return hashlib.sha256(json.dumps(obj,ensure_ascii=False,separators=(",",":"),sort_keys=True).encode()).hexdigest()
def validate(d):
    check(d["accepted_results"]==0 and not d["origin_table_verified"],"Promoção indevida")
    check(d["prior_manifest_sha256"]==PRIOR_SHA,"Manifesto anterior divergente")
    games=d["matches"]
    check(len(games)==180 and len({r[0] for r in games})==180 and len({r[1] for r in games})==180,"IDs duplicados/ausentes")
    check(digest(sorted(games))==d["normalized_match_sha256"]==MATCH_SHA,"Recibo alterado")
    check(d["source_file_hashes"]==SOURCE_HASHES,"Fontes de confronto divergentes")
    check(d["normalized_match_sha256"]==d["prior_normalized_match_sha256"],"Recuperação não coincide com manifesto anterior")
    check(len(d["round_sources"])==18,"Rodadas ausentes")
    for s in d["round_sources"]:
        check(re.fullmatch(r"[0-9a-f]{64}",s["current_response_sha256"]) and re.fullmatch(r"[0-9a-f]{64}",s["old_response_sha256"]),"Hash inválido")
        expected={r[0] for r in games if r[2]==s["round"]}
        check(len(expected)==10 and expected==set(s["match_ids"]),"Vínculo de rodada divergente")
    check({s["round"] for s in d["round_sources"]}==set(range(1,19)),"Rodadas incompletas")
    for group,teams in GROUPS.items():
        block=[x for x in games if x[3]==group]
        check(len(block)==90 and {(x[5],x[6]) for x in block}=={(a,b) for a in teams for b in teams if a!=b},"Grade de grupo inválida")
        check(all(sum(c in (x[5],x[6]) for x in block)==18 for c in teams),"Campanha incompleta")
        values={c:totals(block,c) for c in teams}
        key=lambda c:(values[c][0],values[c][2],values[c][5]-values[c][6],values[c][5])
        order=sorted(teams,key=key,reverse=True)
        check(len({key(c) for c in teams})==10,"Desempate sem resolução")
        rows=d["standings"][group]
        check([r["cbf_id"] for r in rows]==order and [r["position"] for r in rows]==list(range(1,11)),"Classificação divergente")
        for r in rows:
            i=r["cbf_id"];check(r["name"]==teams[i] and r["values"]==values[i]==r["rsssf"]==r["uol"],"Dados da campanha divergentes")
        check(set(order[-2:])==set(EXPECTED)&set(teams),"Corte de descenso divergente")
    byid={r[0]:r for r in games}
    check(byid[809397][2:]==[14,"B","12/08/2017",20221,20379,0,3],"W.O. incorreto")
    check(byid[809654][2:]==[18,"B","09/09/2017",20076,20221,8,1],"Goleada incorreta")
    check(d["rsssf_played_matches_agree"]==179 and d["rsssf_wo_count"]==1,"W.O. confundido com partida jogada")
    for r in d["c_to_d"]:
        check(r["cbf_id"] in EXPECTED and r["values"]==EXPECTED[r["cbf_id"]] and r["destination_matches"]==6 and r["catalogue_id"] is None,"Descenso C/D inconsistente")
    check(len(d["c_to_d"])==4 and {r["cbf_id"] for r in d["c_to_d"]}==set(EXPECTED),"Quatro candidatos C não preservados")
    check([(r["cbf_id"],r["catalogue_id"]) for r in d["b_to_c_destination_supplement"]]==[(x[3],x[4]) for x in B_DEST],"Complemento B2017 divergente")
    check(all(r["designation"]=="Série B" for r in d["b_to_c_destination_supplement"]),"Anexo B2017 divergente")
    return True

def build(folder,prior_file):
    prior_raw=prior_file.read_bytes()
    check(hashlib.sha256(prior_raw).hexdigest()==PRIOR_SHA,"Manifesto anterior alterado")
    prior=json.loads(prior_raw);current=json.loads((folder/"cbf-c2017-normalized.json").read_text())
    games=sorted(compact(g) for g in current["matches"]);old=sorted(compact(g) for g in prior["manifest_matches"])
    check(games==old,"Conteúdo normalizado alterado")
    rr=(folder/"rsssf-c2017.html").read_text()
    reverse={n:i for grp in GROUPS.values() for i,n in grp.items()}
    rsssf_games={(reverse[a],reverse[b]):(hg,ag) for a,hg,ag,b in fixtures(rr,"Standings")}
    cbf_games={(g[5],g[6]):(g[7],g[8]) for g in games}
    check(len(rsssf_games)==179 and all(cbf_games[k]==v for k,v in rsssf_games.items()),"Placar RSSSF divergente")
    check("Mogi Mirim/SP      0-WO Ypiranga/RS" in rr and set(cbf_games)-set(rsssf_games)=={(20221,20379)},"Exceção W.O. não identificada")
    section=rr.split("Standings",1)[1].split("Second Phase",1)[0]
    rsssf={r[1]:(int(r[0]),list(map(int,r[2:9]))) for r in rows(section) if len(r)==14 and r[0].isdigit()}
    uol=(folder/"uol-c2017.html").read_text()
    standings={}
    for gr,teams in GROUPS.items():
        raw=re.search(rf'<table grupo="Grupo {gr}"[^>]*>(.*?)</table>',uol,re.S).group(1)
        uol_rows={int(r[0].rstrip("°")):list(map(int,r[2:9])) for r in rows(raw) if r and re.fullmatch(r"\d+°",r[0])}
        standings[gr]=[]
        for prev in prior["standings"][gr]:
            i=prev["id"];p=prev["position"];name=teams[i]
            check(rsssf[name][0]==p,"Posição RSSSF divergente")
            standings[gr].append({"cbf_id":i,"name":name,"position":p,"values":prev["values"],"rsssf":rsssf[name][1],"uol":uol_rows[p]})
    rec=(folder/"rec-c2017.txt").read_text()
    check("últimos colocados de cada um dos grupos A e B" in clean(rec) and "sofrerão decesso para a Série D em 2018" in clean(rec),"REC art.18 indisponível")
    rc=(folder/"rec-c2018.txt").read_text();rd=(folder/"rec-d2018.txt").read_text();dst=fixtures((folder/"rsssf-d2018.html").read_text(),"Second Phase")
    b=[];c=[]
    for name,uf,full,i,key in B_DEST:
        check(re.search(rf"^\s*\d+\.\s+{re.escape(name)}\s+{uf}\s+{re.escape(full)}\s+Série B\s*$",rc,re.M),"Origem B2017 ausente")
        b.append({"name":name,"uf":uf,"cbf_id":i,"designation":"Série B","catalogue_id":key})
    for name,uf,full,i in C_DEST:
        check(re.search(rf"^\s*\d+\.\s+{re.escape(name)}\s+{uf}\s+{re.escape(full)}\s+Série C/2017\s*$",rd,re.M),"Destino C2017 ausente")
        c.append({"club":name+"/"+uf,"cbf_id":i,"values":EXPECTED[i],"destination_matches":sum(name+"/"+uf in (a,b) for a,_,_,b in dst),"catalogue_id":None})
    source_files=["rsssf-c2017.html","uol-c2017.html","rec-c2017.pdf","rec-c2018.pdf","rec-d2018.pdf","rsssf-d2018.html"]
    # Reuse exact catalogue snapshot; no proposed internal identities are promoted.
    catalogue={c["id"]:c for c in json.loads((folder/"observatory.json").read_text())["clubs"]}
    for _,uf,_,_,cid in B_DEST:check(catalogue[cid]["state"]==uf,"Vínculo de catálogo B divergente")
    d=dict(prior_manifest_sha256=PRIOR_SHA,normalized_match_sha256=digest(games),
           prior_normalized_match_sha256=digest(old),matches=games,round_sources=current["round_sources"],standings=standings,
           rsssf_played_matches_agree=179,rsssf_wo_count=1,c_to_d=c,b_to_c_destination_supplement=b,
           source_file_hashes={n:hashlib.sha256((folder/n).read_bytes()).hexdigest() for n in source_files},
           origin_table_verified=False,accepted_results=0)
    validate(d);return d

if __name__=="__main__":
    print(json.dumps(build(Path(sys.argv[1]),Path(sys.argv[2])),ensure_ascii=False,indent=2))
