"""Corroboração candidata de 1990; não altera o índice."""
import hashlib
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile

RAW_SHA = "796407bd3df7efed70d5d14b78d8e33584cb39d7bcb7717248c3b3775436400a"
PLACAR_SHA = "29176ffd21e2b1fe01a689fa4510758924437e8b6d9a85ec938be6a6868f1442"
SOURCES = {
    "rsssf": "https://www.rsssfbrasil.com/tablesae/br1990.htm",
    "placar": "https://www.spfcpedia.com.br/ebooks/site/placar_1305a_guia-do-brasileiro-2007.pdf#page=18",
    "tv_bahia": "https://ge.globo.com/ba/noticia/2025/03/10/tv-bahia-40-anos-personagens-de-conquistas-historicas-de-bahia-e-vitoria-revivem-decada-de-ouro.ghtml",
    "ge_memoria": "https://ge.globo.com/platb/memoriaec/2012/05/16/os-numeros-de-corinthians-x-vasco/",
    "diario_da_manha": "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1990/12/DIARIO_DA_MANHA_1990_12_04.pdf#page=11"
}
ROW = re.compile(r"^\s*(\d+)-(.*?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-\s*(\d+)\s+(\d+)(?:\s+.*)?$")
MATCHES = {
    "Grêmio": [("Palmeiras", "Grêmio", ((1,0),(0,2))), ("São Paulo","Grêmio",((2,0),(0,1)))],
    "Bahia": [("Bragantino","Bahia",((1,1),(2,3))), ("Corinthians","Bahia",((2,1),(0,0)))],
}
CLUBS = {"Grêmio": ("gremio","RS"),"Bahia":("bahia","BA")}
PLACAR_TOP4 = ["Corinthians","São Paulo","Grêmio","Bahia"]

def parse_table(section):
    rows = []
    for line in section.splitlines():
        if m := ROW.fullmatch(line):
            pos, name, *nums = m.groups()
            j,w,d,l,gf,ga,p = map(int,nums)
            if w+d+l != j or 2*w+d != p:
                raise ValueError("Aritmética inválida")
            rows.append(dict(pos=int(pos),name=name,j=j,w=w,d=d,l=l,gf=gf,ga=ga,p=p))
    if len(rows) != 20 or [x["pos"] for x in rows] != list(range(1,21)) or len({x["name"] for x in rows}) != 20:
        raise ValueError("Tabela incompleta")
    return rows

def replay(raw, catalog, placar=None):
    if hashlib.sha256(raw).hexdigest() != RAW_SHA:
        raise ValueError("Original divergente")
    if placar is not None and hashlib.sha256(placar).hexdigest() != PLACAR_SHA:
        raise ValueError("Digitalização Placar divergente")
    text = raw.decode("cp1252")
    if "You are free to copy this document" not in text:
        raise ValueError("Atribuição ausente")
    first, knock = text.split("First Phase - Final Table",1)[1].split("Quarterfinals",1)
    qf, sf = knock.split("Semifinals",1)
    sf, rem = sf.split("<strong>Finals",1)
    final = rem.split("Final Table",1)[1].split("</pre>",1)[0]
    first_rows, final_rows = parse_table(first), parse_table(final)
    if any(r["j"] != 19 for r in first_rows) or [r["name"] for r in final_rows[:4]] != PLACAR_TOP4:
        raise ValueError("Fase ou quatro primeiras posições divergentes")
    before = {r["name"]:r for r in first_rows}
    result = []
    for name, stages in MATCHES.items():
        c = before[name].copy()
        for i, (a,b,scores) in enumerate(stages):
            stage = qf if i==0 else sf
            literal = r"^\s*"+re.escape(a)+r"\s+"+r"\s+".join(f"{x}-{y}" for x,y in scores)+r"\s+"+re.escape(b)+r"\s*$"
            if len(re.findall(literal,stage,re.M)) != 1:
                raise ValueError("Confronto não identificado unicamente")
            # Confirma passagem nas quartas e derrota na semifinal pelo agregado,
            # não inventa critério de desempate ou colocação regulamentar.
            own,opp=sum(y for x,y in scores),sum(x for x,y in scores)
            if (i==0 and own<=opp) or (i==1 and own>=opp):
                raise ValueError("Resultado de fase inesperado")
            for x,y in scores:
                c["j"]+=1;c["gf"]+=y;c["ga"]+=x
                c["w"]+=y>x;c["d"]+=y==x;c["l"]+=y<x;c["p"]+=2*(y>x)+(y==x)
        f = next(r for r in final_rows if r["name"]==name)
        if any(c[k]!=f[k] for k in ["j","w","d","l","gf","ga","p"]):
            raise ValueError("Campanha final divergente")
        cid,uf=CLUBS[name]
        if catalog.get(cid)!=uf:
            raise ValueError("Identidade divergente")
        result.append(dict(club_id=cid,state=uf,position=f["pos"],matches=f["j"],wins=f["w"],draws=f["d"],losses=f["l"],gf=f["gf"],ga=f["ga"],points=f["p"]))
    return dict(year=1990,scope="candidate_only",approved_results=0,ranking_authorized=False,source_sha256=RAW_SHA,placar_pdf_sha256=PLACAR_SHA,placar_page=18,placar_printed_page=101,sources=SOURCES,candidates=result,limitations="Regulamento/classificação original CBF ausente; Placar é retrospectiva e RSSSF cita [pla], sem presumir independência. Eliminação e campanha reproduzidas, colocação corroborada por tabela e imprensa, nenhum aceite.")

def main():
    root=Path(__file__).resolve().parents[2]
    archive=Path(sys.argv[1]) if len(sys.argv)>1 else root/"docs/evidence/rsssf-serie-a-1971-2025.zip"
    config=Path(sys.argv[2]) if len(sys.argv)>2 else root/"config/observatory.json"
    placar=Path(sys.argv[3]).read_bytes() if len(sys.argv)>3 else None
    cat={c["id"]:c["state"] for c in json.loads(config.read_text(encoding="utf8"))["clubs"]}
    with ZipFile(archive) as z: raw=z.read("br1990.bin")
    print(json.dumps(replay(raw,cat,placar),ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
