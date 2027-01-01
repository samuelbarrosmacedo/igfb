"""Reprodução documental das candidaturas 3ª/4ª de 1989; não altera o índice."""
import hashlib
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile

EXPECTED_SHA = "f89e01968e32a3283fce533af630aa9104e5e8c24ea503be74bb9174bc1cbfb8"
SOURCE = "https://www.rsssfbrasil.com/tablesae/br1989.htm"
RULE = "https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22443.pdf#page=42"
GROUPS = "https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22520.pdf#page=45"
FINAL = "https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22527.pdf#page=43"
CLUB = "https://www.botafogo.com.br/noticias/tu-s-o-glorioso-17"
# Apenas campos necessários à regra 69 §4 e 72 I; resultados da transcrição
# da imprensa de dezembro têm divergências em outras colunas, não aceitas aqui.
CORROBORATED = {"Cruzeiro": (23, 9), "Botafogo": (22, 9), "Palmeiras": (22, 8)}
TOP = ("Cruzeiro", "Botafogo", "Palmeiras")
CLUBS = {"Cruzeiro": ("cruzeiro", "MG"), "Botafogo": ("botafogo", "RJ"),
         "Palmeiras": ("palmeiras", "SP")}
ROW = re.compile(r"^\s*(\d+)-(.*?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-(\d+)\s+(\d+)(?:\s+(.*))?$")

def parse_rows(text):
    rows = []
    for line in text.splitlines():
        m = ROW.fullmatch(line)
        if not m:
            continue
        pos, name, j, v, e, d, gf, ga, pts = m.groups()[:9]
        pos, j, v, e, d, gf, ga, pts = map(int,(pos,j,v,e,d,gf,ga,pts))
        rows.append(dict(pos=pos, name=name, played=j, wins=v, draws=e,
                         losses=d, gf=gf, ga=ga, points=pts))
    return rows

def replay(raw, catalog):
    if hashlib.sha256(raw).hexdigest() != EXPECTED_SHA:
        raise ValueError("Original 1989 divergente")
    s = raw.decode("cp1252")
    if "You are free to copy this document" not in s:
        raise ValueError("Atribuição ausente")
    stage = s.rsplit("Tables", 1)[-1].split("Relegation Tournament", 1)[0]
    a, b = stage.split("Group B", 1)
    groups = [parse_rows(a), parse_rows(b)]
    if any(len(g) != 8 or [r["pos"] for r in g] != list(range(1,9)) for g in groups):
        raise ValueError("Composição da segunda fase divergente")
    all_rows = groups[0]+groups[1]
    if len({r["name"] for r in all_rows}) != 16:
        raise ValueError("Clube repetido")
    for r in all_rows:
        if r["played"] != 18 or r["wins"] + r["draws"] + r["losses"] != 18 or 2*r["wins"] + r["draws"] != r["points"]:
            raise ValueError("Campanha divergente")
    if [g[0]["name"] for g in groups] != ["São Paulo","Vasco da Gama"]:
        raise ValueError("Finalistas inesperados")
    nonfinalists = groups[0][1:] + groups[1][1:]
    # Não usar saldo como primeiro desempate. Para as três primeiras posições
    # candidatas, pontos e vitórias já distinguem cada clube dos demais.
    ranked = sorted(nonfinalists, key=lambda r:(r["points"],r["wins"]), reverse=True)
    if tuple(r["name"] for r in ranked[:3]) != TOP:
        raise ValueError("Ordem esperada divergente")
    if any((x["points"],x["wins"]) <= (y["points"],y["wins"]) for x,y in zip(ranked[:3],ranked[1:4])):
        raise ValueError("Desempate adicional necessário")
    table = parse_rows(s.split("Final Table",1)[1].split("</pre>",1)[0])
    if len(table) != 21: # Coritiba termina com asterisco, propositalmente excluído.
        raise ValueError("Tabela final inesperada")
    result = []
    for pos,r in enumerate(ranked[:3],3):
        if (r["points"],r["wins"]) != CORROBORATED[r["name"]]:
            raise ValueError("Divergência da imprensa nos campos decisivos")
        f = table[pos-1]
        if f["pos"] != pos or any(r[k] != f[k] for k in r if k != "pos"):
            raise ValueError("Tabela final não reproduz a candidata")
        cid, uf = CLUBS[r["name"]]
        if catalog.get(cid) != uf:
            raise ValueError("Identidade divergente")
        result.append(dict(position=pos,club_id=cid,state=uf,points=r["points"],wins=r["wins"]))
    return {"year":1989,"scope":"candidate_only","approved_results":0,
            "ranking_authorized":False,"source_sha256":EXPECTED_SHA,
            "sources":[SOURCE,RULE,GROUPS,FINAL,CLUB],
            "candidates":result[:2],"tie_break_control":result[2],
            "limitations":"OCR de republicação regulamentar e tabelas sem conferência visual do PDF; sem tabela original CBF. Não homologa as demais posições ou colunas."}

def main():
    root=Path(__file__).resolve().parents[2]
    archive=Path(sys.argv[1]) if len(sys.argv)>1 else root/"docs/evidence/rsssf-serie-a-1971-2025.zip"
    cfg=Path(sys.argv[2]) if len(sys.argv)>2 else root/"config/observatory.json"
    catalog={r["id"]:r["state"] for r in json.loads(cfg.read_text(encoding="utf-8"))["clubs"]}
    with ZipFile(archive) as ar:
        raw=ar.read("br1989.bin")
    print(json.dumps(replay(raw,catalog),ensure_ascii=False,indent=2))
if __name__=="__main__":
    main()
