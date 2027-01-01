"""Reproduce 1989 positions under CBF articles 69 and 72, without acceptance."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .serie_a_participation_1971_1972 import _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

RULE = "https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22443.pdf#page=42"
RECEIPT = "docs/evidence/serie-a-1989-colocacoes-replay.json"
ROW = re.compile(r"^(\d+)-(.+?)\s{2,}(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-\s*(\d+)\s+(\d+)(?:\s.*)?$")
MATCH = re.compile(r"^(.+?)\s+(\d+)-(\d+)\s+(.+?)$")
A = ("São Paulo", "Botafogo", "Corinthians", "Atlético-MG", "Flamengo", "Náutico", "Internacional-SP", "Internacional-RS")
B = ("Vasco da Gama", "Cruzeiro", "Palmeiras", "Portuguesa", "Goiás", "Grêmio", "Santos", "Fluminense")
ROSTER = {"São Paulo":"SÃO PAULO Futebol Clube", "Botafogo":"BOTAFOGO de Futebol and Regatas",
          "Corinthians":"Sport Club CORINTHIANS Paulista", "Atlético-MG":"Clube ATLÉTICO Mineiro",
          "Flamengo":"Clube de Regatas FLAMENGO", "Náutico":"Clube NÁUTICO Capibaribe",
          "Internacional-SP":"Associação Atlética INTERNACIONAL", "Internacional-RS":"Sport Club INTERNACIONAL",
          "Vasco da Gama":"Clube de Regatas VASCO DA GAMA", "Cruzeiro":"CRUZEIRO Esporte Clube",
          "Palmeiras":"Sociedade Esportiva PALMEIRAS", "Portuguesa":"Associação PORTUGUESA de Desportos",
          "Goiás":"Esporte Clube GOIÁS", "Grêmio":"GRÊMIO Foot-Ball Porto Alegrense",
          "Santos":"SANTOS Futebol Clube", "Fluminense":"FLUMINENSE Football Club"}

def games(lines):
    rows=[]
    for line in lines:
        if line.startswith("[") or line.startswith("Round"):
            continue
        if m:=MATCH.fullmatch(line):
            a,x,y,b=m.groups()
            rows.append((a,b,int(x),int(y)))
        elif line.startswith("Coritiba") and "dns" in line and "awarded 0-1" in line:
            rows.append(("Coritiba","Santos",0,1))
        elif line not in ("play the match earlier than the","others of the round, as a result","the club was eliminated from the","tournament]"):
            raise ValueError(f"Linha da fase inesperada: {line}")
    return rows

def table(lines):
    result={}
    for line in lines:
        if m:=ROW.fullmatch(line):
            _,name,*nums=m.groups()
            result[name]=list(map(int,nums))
        else:
            raise ValueError(f"Linha de tabela inesperada: {line}")
    return result

def replay(raw89,raw90):
    lines=_archive_lines(raw89)
    first=lines.index("First Phase")
    split=lines.index("Tables",first)
    group_b=lines.index("Group B",split)
    table_b=lines.index("Table",group_b)
    second=lines.index("Second Phase",table_b)
    end=lines.index("Tables",second)
    games_a=games(lines[first+1:split])
    games_b=games(lines[group_b+1:table_b])
    games_cross=games(lines[second+2:end])
    for gs,expected in [(games_a,set(A)|{"Guarani","Atlético-PR","Vitória"}),(games_b,set(B)|{"Sport","Bahia","Coritiba"})]:
        if len(gs)!=55 or {frozenset((a,b)) for a,b,_,_ in gs}!={frozenset(p) for p in combinations(expected,2)}:
            raise ValueError("Primeira fase incompleta ou duplicada")
    if len(games_cross)!=64 or {frozenset((a,b)) for a,b,_,_ in games_cross}!={frozenset(p) for p in product(A,B)}:
        raise ValueError("Fase cruzada incompleta ou duplicada")
    stats=defaultdict(lambda:[0]*7)
    for a,b,x,y in games_a+games_b+games_cross:
        for club,gf,ga in [(a,x,y),(b,y,x)]:
            row=stats[club]
            for i,n in enumerate([1,int(gf>ga),int(gf==ga),int(gf<ga),gf,ga,2*int(gf>ga)+int(gf==ga)]):
                row[i]+=n
    expected=table(lines[end+2:end+10])|table(lines[end+11:end+19])
    if set(expected)!=set(A+B) or any(stats[c]!=expected[c] for c in A+B):
        raise ValueError("Campanhas somadas divergem da tabela de grupos")
    if set((max(A,key=lambda c:stats[c][6]), max(B,key=lambda c:stats[c][6])))!={"São Paulo","Vasco da Gama"}:
        raise ValueError("Finalistas divergentes")
    final=lines.index("Final Table")
    final_rows=table(lines[final+1:final+17])
    candidates=[c for c in A+B if c not in {"São Paulo","Vasco da Gama"}]
    key=lambda c:(stats[c][6],stats[c][1],stats[c][4]-stats[c][5])
    if len({key(c) for c in candidates})!=14:
        raise ValueError("Desempate adicional necessário")
    ordered=sorted(candidates,key=key,reverse=True)
    if ordered!=list(final_rows)[2:] or any(final_rows[c]!=stats[c] for c in ordered):
        raise ValueError("Ordem da tabela final diverge do replay")
    roster= _archive_lines(raw90)
    roster=roster[roster.index("Participants")+1:roster.index("First Phase")]
    if len(roster)!=20 or any(sum(x.startswith(ROSTER[c]+" (") for x in roster)!=1 for c in A+B):
        raise ValueError("Alguma identidade da fase final não consta em 1990")
    return {"status":"candidate_only","rule":RULE,"article_57":"not_located",
            "match_counts":{"first_a":55,"first_b":55,"cross":64},
            "finalists":["Vasco da Gama","São Paulo"],"retained_in_1990":len(A+B),
            "statistics":["games","wins","draws","losses","goals_for","goals_against","points"],
            "nonfinalists":[{"position":i,"name":c,"statistics":stats[c]} for i,c in enumerate(ordered,3)],
            "archive_hashes":{"1989":sha256(raw89).hexdigest(),"1990":sha256(raw90).hexdigest()},
            "approved_results":0,"ranking_authorized":False}

def build_replay(root=ROOT):
    root=Path(root)
    inventory=json.loads((root/"config/evidence_inventory.json").read_text())["evidence"]
    refs={r["year"]:r for r in inventory if r["evidence_id"] in {"rsssf-a-1989","rsssf-a-1990"}}
    with ZipFile(root/ARCHIVE) as z:
        raw=[z.read(f"br{y}.bin") for y in (1989,1990)]
    for y,b in zip((1989,1990),raw):
        if refs[y]["sha256"]!=sha256(b).hexdigest() or refs[y]["archive_member"]!=f"br{y}.bin":
            raise ValueError("Acervo diverge do inventário")
    return replay(*raw)

def verify_receipt(root=ROOT):
    result=json.loads((Path(root)/RECEIPT).read_text())
    if result!=build_replay(root):
        raise ValueError("Recibo diverge do replay")
    return result
