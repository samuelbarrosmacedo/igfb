"""Reconstituição candidata da Série A de 1991; sem alterar o índice."""
import hashlib
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile

RAW_SHA = "465857ec058d76302c8dc2f2fdb550e5db094abc732b7f9a60fd9cdfb9bc66b2"
SOURCES = {
    "rsssf": "https://www.rsssfbrasil.com/tablesae/br1991.htm",
    "spfc": "https://www.saopaulofc.net/a-conquista-do-campeonato-brasileiro-de-1991-2/",
    "galo": "https://centroatleticanodememoria.com.br/enciclopedia/Campeonato_Brasileiro_1991",
    "placar": "https://www.spfcpedia.com.br/ebooks/site/placar_1305a_guia-do-brasileiro-2007.pdf#page=18",
    "flu_bota": "https://www.netflu.com.br/fluminense-e-botafogo-se-enfrentarao-pela-353a-vez/",
    "jornal": "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1991/02/DIARIO_DA_MANHA_1991_02_02.pdf#page=9",
}
ROW = re.compile(r"^\s*(\d+)-(.*?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-\s*(\d+)\s+(\d+)(?:\s+.*)?$")
MATCH = re.compile(r"^([^\d\[\s].*?)\s+(\d+)-(\d+)\s+([^\d\[\s].*?)(?:\s{2,}\[.*)?\s*$")
CLUBS = {"Atlético-MG": ("atletico_mg", "MG", "São Paulo", [(1,1),(0,0)]), "Fluminense": ("fluminense", "RJ", "Bragantino", [(0,1),(1,1)])}
FIELDS = ("j","w","d","l","gf","ga","p")

def parse_table(section):
    rows = {}
    for line in section.splitlines():
        if m := ROW.fullmatch(line):
            pos, name, *nums = m.groups()
            j,w,d,l,gf,ga,p = map(int,nums)
            if name in rows or w+d+l!=j or 2*w+d!=p:
                raise ValueError("Tabela inconsistente")
            rows[name] = dict(pos=int(pos),j=j,w=w,d=d,l=l,gf=gf,ga=ga,p=p)
    if len(rows)!=20 or list(row["pos"] for row in rows.values())!=list(range(1,21)):
        raise ValueError("Tabela incompleta")
    return rows

def totals(scores):
    return dict(j=len(scores),w=sum(a>b for a,b in scores),d=sum(a==b for a,b in scores),l=sum(a<b for a,b in scores),gf=sum(a for a,b in scores),ga=sum(b for a,b in scores),p=sum(2*(a>b)+(a==b) for a,b in scores))

def replay(raw,catalog):
    if hashlib.sha256(raw).hexdigest()!=RAW_SHA:
        raise ValueError("Original divergente")
    text=raw.decode("cp1252")
    if "You are free to copy this document" not in text:
        raise ValueError("Atribuição ausente")
    games,after=text.split("First Phase\r\n",1)[1].split("\r\nTable\r\n",1)
    first,sf=after.split("Semifinals",1)
    sf,rest=sf.split("\r\nFinal\r\n",1)
    final=rest.split("Final Table",1)[1].split("</pre>",1)[0]
    a,b=parse_table(first),parse_table(final)
    if list(b)[:4]!=["São Paulo","Bragantino","Atlético-MG","Fluminense"]:
        raise ValueError("Posições divergentes")
    if "São Paulo and Bragantino won a bonus point due to better first phase record" not in sf:
        raise ValueError("Vantagem regulamentar ausente")
    entries=[]
    for name,(cid,uf,opponent,semi) in CLUBS.items():
        if catalog.get(cid)!=uf:
            raise ValueError("Identidade divergente")
        scores={}
        for line in games.splitlines():
            if m:=MATCH.fullmatch(line):
                home,x,y,away=m.groups()
                if name not in (home,away): continue
                other,pair=(away,(int(x),int(y))) if name==home else (home,(int(y),int(x)))
                if other in scores or other not in a: raise ValueError("Adversário divergente")
                scores[other]=pair
        if name=="Fluminense":
            if "Fluminense      awd  Botafogo              [awarded 1-0, abandoned at 0-0" not in games or "Botafogo" in scores:
                raise ValueError("Decisão administrativa não identificada")
            scores["Botafogo"]=(1,0)
        if set(scores)!=set(a)-{name}: raise ValueError("19 adversários não confirmados")
        initial=totals(list(scores.values()))
        diff={k:initial[k]-a[name][k] for k in FIELDS if initial[k]!=a[name][k]}
        expected={"gf":1} if name=="Atlético-MG" else {}
        if diff!=expected: raise ValueError("Divergência inesperada")
        pat=r"^\s*"+re.escape(name)+r"\s+"+r"\s+".join(f"{x}-{y}" for x,y in semi)+r"\s+"+re.escape(opponent)+r"\s*$"
        if len(re.findall(pat,sf,re.M))!=1: raise ValueError("Semifinal divergente")
        if a[opponent]["p"]<=a[name]["p"] or sum(x for x,y in semi)>sum(y for x,y in semi):
            raise ValueError("Eliminação inesperada")
        result=totals(list(scores.values())+semi)
        if any(result[k]!=b[name][k] for k in FIELDS): raise ValueError("Tabela final divergente")
        entries.append(dict(club_id=cid,state=uf,position=b[name]["pos"],first_phase_reconstructed=initial,first_phase_table_discrepancy=diff,semifinals=semi,final=result))
    return dict(year=1991,scope="candidate_only",approved_results=0,ranking_authorized=False,source_sha256=RAW_SHA,sources=SOURCES,candidates=entries,limitations=["CBF: classificação/regulamento original ausente", "RSSSF cita Placar [pla]; independência não presumida", "Atlético-MG: tabela inicial 28 GP, jogos somam 29, tabela final SPFC/RSSSF 30; tabela Galo Digital 29 GP. Causa documental não estabelecida.", "Fluminense: 1–0 administrativo contra Botafogo, sem gol em jogo; decisão original não localizada."])

def main():
    root=Path(__file__).resolve().parents[2]
    archive=Path(sys.argv[1]) if len(sys.argv)>1 else root/"docs/evidence/rsssf-serie-a-1971-2025.zip"
    cfg=Path(sys.argv[2]) if len(sys.argv)>2 else root/"config/observatory.json"
    cat={c["id"]:c["state"] for c in json.loads(cfg.read_text(encoding="utf8"))["clubs"]}
    with ZipFile(archive) as z: raw=z.read("br1991.bin")
    print(json.dumps(replay(raw,cat),ensure_ascii=False,indent=2))

if __name__=="__main__": main()
