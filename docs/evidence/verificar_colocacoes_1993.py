"""Reconstituição candidata da Série A de 1993; não altera o índice."""
import hashlib
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile

RAW_SHA = "9b286025828dda798b9603653f332106cf47a6ff60c4ebfbf6b79387120f1d06"
SOURCES = {
    "rsssf": "https://www.rsssfbrasil.com/tablesae/br1993.htm",
    "spfc_pesquisa": "https://www.saopaulofc.net/especial-brasileirao-o-historico-do-tricolor/",
    "spfc_jogos": "https://www.saopaulofc.net/sao-paulo-completa-1000-jogos-em-brasileiros/",
    "placar_1993_regulamento": "https://www.spfcpedia.com.br/ebooks/site/placar_1087_guia-do-brasileiro-1993.pdf#page=3",
    "placar_2007": "https://www.spfcpedia.com.br/ebooks/site/placar_1305a_guia-do-brasileiro-2007.pdf#page=18",
    "placar_2012": "https://www.spfcpedia.com.br/ebooks/site/placar_1366b_guia-do-brasileiro-2012.pdf#page=26",
    "galo": "https://galodigital.com.br/enciclopedia/Campeonato_Brasileiro_1993",
}
ROW = re.compile(r"^\s*(\d+)-(.*?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-\s*(\d+)\s+(\d+)(?:\s+.*)?$")
MATCH = re.compile(r"^([^\d\[\s].*?)\s+(\d+)-(\d+)\s+([^\d\[\s].*?)(?:\s{2,}\[.*)?\s*$")
CLUBS = {"Corinthians": ("corinthians", "SP", "E", "Vitória"), "São Paulo": ("sao_paulo", "SP", "F", "Palmeiras")}
FIELDS = ("j","w","d","l","gf","ga","p")

def parse_table(section, n):
    rows={}
    for line in section.splitlines():
        if m := ROW.fullmatch(line):
            pos,name,*nums=m.groups()
            j,w,d,l,gf,ga,p=map(int,nums)
            if name in rows or w+d+l!=j or 2*w+d!=p:
                raise ValueError("Tabela inconsistente")
            rows[name]=dict(pos=int(pos),j=j,w=w,d=d,l=l,gf=gf,ga=ga,p=p)
    if len(rows)!=n or [v["pos"] for v in rows.values()]!=list(range(1,n+1)):
        raise ValueError("Tabela incompleta")
    return rows

def totals(scores):
    return dict(j=len(scores),w=sum(a>b for a,b in scores),d=sum(a==b for a,b in scores),l=sum(a<b for a,b in scores),gf=sum(a for a,b in scores),ga=sum(b for a,b in scores),p=sum(2*(a>b)+(a==b) for a,b in scores))

def games_group(block,name,n):
    matches,table=block.split("\r\nTable\r\n",1)
    rows=parse_table(table,n)
    games={}
    for line in matches.splitlines():
        if m:=MATCH.fullmatch(line):
            home,x,y,away=m.groups()
            if name not in (home,away): continue
            other=away if name==home else home
            key=(home,away)
            if other not in rows or key in games: raise ValueError("Adversário ou mando duplicado")
            games[key]=(int(x),int(y)) if name==home else (int(y),int(x))
    expected={(name,o) for o in rows if o!=name}|{(o,name) for o in rows if o!=name}
    if set(games)!=expected: raise ValueError("Confrontos incompletos")
    result=totals(list(games.values()))
    if any(result[k]!=rows[name][k] for k in FIELDS): raise ValueError("Tabela de fase divergente")
    return rows, result, list(games.values())

def replay(raw,catalog):
    if hashlib.sha256(raw).hexdigest()!=RAW_SHA: raise ValueError("Original divergente")
    text=raw.decode("cp1252")
    if "You are free to copy this document" not in text: raise ValueError("Atribuição ausente")
    a=text.split("\r\nGroup A\r\n",1)[1].split("\r\nGroup B\r\n",1)[0]
    e=text.split("\r\nGroup E\r\n",1)[1].split("\r\nGroup F\r\n",1)[0]
    f=text.split("\r\nGroup F\r\n",1)[1].split("\r\nFinals\r\n",1)[0]
    final=parse_table(text.split("\r\nFinal Table\r\n",1)[1].split("</pre>",1)[0],32)
    if list(final)[:4]!=["Palmeiras","Vitória","Corinthians","São Paulo"]:
        raise ValueError("Posições divergentes")
    entries=[]
    for name,(cid,uf,group,opponent) in CLUBS.items():
        if catalog.get(cid)!=uf: raise ValueError("Identidade divergente")
        initial,initial_result,first_scores=games_group(a,name,8)
        second,second_result,second_scores=games_group(e if group=="E" else f,name,4)
        if initial[name]["pos"]>3 or second[name]["pos"]!=2 or second[opponent]["pos"]!=1 or second[opponent]["p"]<=second[name]["p"]:
            raise ValueError("Classificação para fase ou eliminação divergente")
        result=totals(first_scores+second_scores)
        if any(result[k]!=final[name][k] for k in FIELDS): raise ValueError("Tabela final divergente")
        entries.append(dict(club_id=cid,state=uf,position=final[name]["pos"],first_phase=initial_result,second_phase_group=group,second_phase=second_result,group_winner=opponent,final=result))
    if entries[0]["final"]["p"]<=entries[1]["final"]["p"]: raise ValueError("Ordem de pontos divergente")
    return dict(year=1993,scope="candidate_only",approved_results=0,ranking_authorized=False,source_sha256=RAW_SHA,sources=SOURCES,candidates=entries,limitations=["CBF: classificação original não localizada", "Placar 1993 reproduz formato e classificação por grupos; não é regulamento homologado", "As fontes secundárias podem compartilhar os mesmos dados; independência não presumida"])

def main():
    root=Path(__file__).resolve().parents[2]
    archive=Path(sys.argv[1]) if len(sys.argv)>1 else root/"docs/evidence/rsssf-serie-a-1971-2025.zip"
    cfg=Path(sys.argv[2]) if len(sys.argv)>2 else root/"config/observatory.json"
    cat={c["id"]:c["state"] for c in json.loads(cfg.read_text(encoding="utf8"))["clubs"]}
    with ZipFile(archive) as z: raw=z.read("br1993.bin")
    print(json.dumps(replay(raw,cat),ensure_ascii=False,indent=2))

if __name__=="__main__": main()
