"""Verifica a transição efetiva Série A 1997 → Série B 1998, sem pontuação."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json
import re

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .serie_a_historical_placement_1997_1999 import ARCHIVE, HASHES, _archive_lines

ROOT=Path(__file__).resolve().parents[1]
EVIDENCE_ID="serie-a-descenso-1997-transicao-observada"
RECEIPT="docs/evidence/serie-a-descenso-1997-recibo.json"
RECEIPT_DIGEST="6ac8e292ad619f861aa32031a0a9dd4dc4280fd22e357c65cdc00edae9fd4bfb"
B_DIGEST="8712b2071c1b810b756e02ec2baf44e32ac440143abe66446d024b6b553c0bc2"
EID="relegation_a_b:1997"
SOURCES={
    "season_a":"https://www.rsssfbrasil.com/tablesae/br1997.htm",
    "season_b":"https://www.rsssfbrasil.com/tablesae/br1998l2.htm",
    "printed_rule":"https://www.folhadelondrina.com.br/esporte/classificacao---serie-a-49389.html",
    "cutoff_confirmation":"https://www1.folha.uol.com.br/fsp/1997/11/27/esporte/13.html",
    "published_before_start":"https://www1.folha.uol.com.br/fsp/1997/6/26/esporte/19.html",
}
CASES=(
    ("Bragantino","Bragantino","bragantino","SP",22,None),
    ("Bahia","Bahia","bahia","BA",23,"C"),
    ("Criciúma","Criciuma","criciuma","SC",24,"B"),
    ("Fluminense","Fluminense","fluminense","RJ",25,"D"),
    ("União São João","Uniao Sao Joao","uniao_sao_joao_araras","SP",26,"A"),
)
MATCH=r"^(.*?)\s+(\d+)\s*-\s*(\d+)\s+(.*?)(?:\s+\[.*)?$"

def assert_fact(ok,why):
    if not ok:
        raise ValueError(why)

def replay(brief,a,b,catalogue):
    assert_fact(brief["status"]=="observed_not_accepted" and brief["origin_rule_original_recovered"] is False and brief["sources"]==SOURCES,
                "O lote documenta o descenso efetivo; não contém o REC original de 1997")
    assert_fact((sha256(a).hexdigest(),sha256(b).hexdigest())==(HASHES[1997],B_DIGEST)
                and (brief["archive_a_sha256"],brief["archive_b_sha256"])==(HASHES[1997],B_DIGEST),"O acervo diverge")
    xs=[" ".join(l.split()) for l in _archive_lines(a)]
    start=xs.index("Round 1 [Jul 5,6]")
    stop=xs.index("Table:",xs.index("Round 25 [Nov 8,9]"))
    data=[m.groups() for row in xs[start:stop] if (m:=re.fullmatch(MATCH,row))]
    def fix(n):
        return "America/RN" if n in ("America","America/RN") else n
    data=[(fix(h),int(s),int(c),fix(v)) for h,s,c,v in data]
    teams=Counter(n for h,_,_,v in data for n in (h,v))
    assert_fact(len(data)==len({frozenset((h,v)) for h,_,_,v in data})==325 and len(teams)==26 and set(teams.values())=={25},
                "A fase inicial requer uma partida por par e 25 por clube")
    lines=[" ".join(l.split()) for l in _archive_lines(b)]
    licensing=" ".join(lines)
    assert_fact("Marcelo Leme de Arruda, Miguel Alvim Gonzalez, RSSSF" in licensing and "You are free to copy this document" in licensing,
                "Arquivo de destino sem atribuição esperada")
    groups=lines[lines.index("First Phase"):lines.index("Second Phase")]
    observed=[];ids=[]
    for label,key,cid,uf,pos,expected_group in CASES:
        games=[(s,c) if h==key else (c,s) for h,s,c,v in data if key in (h,v)]
        assert_fact(len(games)==25 and catalogue.get(cid)==uf,"Clube de origem ou ficha editorial divergente")
        w,d,l,gf,ga=(sum(s>c for s,c in games),sum(s==c for s,c in games),sum(s<c for s,c in games),
                     sum(s for s,c in games),sum(c for s,c in games))
        pts=3*w+d
        expected=f"{pos}.{label} 25 {w} {d} {l} {gf}-{ga} {pts}"+(" Relegated" if expected_group else "")
        assert_fact(expected in xs[:start],f"Classificação arquivada não coincide para {label}")
        found=[]; group=None
        for line in groups:
            if re.fullmatch(r"Group [A-D]",line):
                group=line[-1]
            if re.match(rf"^\d+\.{re.escape(label)} 10 ",line):
                found.append((group,line))
        assert_fact(not found if expected_group is None else (len(found)==1 and found[0][0]==expected_group),
                    "Presença na Série B de 1998 não coincide")
        if found: ids.append(cid)
        observed.append(dict(club=label,rank_A=pos,points_A=pts,wins_A=w,draws_A=d,losses_A=l,goals_for_A=gf,goals_against_A=ga,
                             destination_group=expected_group,destination_classification=found[0][1] if found else None))
    assert_fact(observed==brief["cases"],"Os números reproduzidos não coincidem com o recibo")
    assert_fact(observed[0]["points_A"]==observed[1]["points_A"]==26 and observed[0]["wins_A"]==7>observed[1]["wins_A"]==6,
                "O desempate é por vitórias, não por saldo")
    return ids

def load_accepted_a_b_1997(root=ROOT):
    root=Path(root)
    packet=(root/RECEIPT).read_bytes()
    assert_fact(sha256(packet).hexdigest()==RECEIPT_DIGEST,"Recibo 1997 alterado")
    with ZipFile(root/ARCHIVE) as archive:
        raw=archive.read("br1997.bin")
    dest=(root/"docs/evidence/rsssf-serie-b-1998-original.bin").read_bytes()
    ids=replay(json.loads(packet),raw,dest,{v["id"]:v["state"] for v in json.loads((root/"config/observatory.json").read_text())["clubs"]})
    source=Evidence(EVIDENCE_ID,SOURCES["season_a"],HASHES[1997],"historical_archive")
    ed=Edition(EID,"relegation_a_b",1997,"CBF","BR")
    decisions=[Decision(f"serie-a-descenso-1997-{cid}-v1",EID,cid,"relegated",EVIDENCE_ID,"igfb:validacao-documental-v1",
                        "2026-12-12T19:00:00Z","Transição observada e corroborada por tabela, partidas e imprensa da época; não recupera o REC de 1997.")
               for cid in ids]
    with TemporaryDirectory(prefix="igfb-descenso-1997-") as stage:
        (Path(stage)/f"{EVIDENCE_ID}.bin").write_bytes(raw)
        return tuple(materialize_approved(decisions,[ed],[source],archive_root=Path(stage)))
