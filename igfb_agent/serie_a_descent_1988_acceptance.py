"""Aceite factual dos descensos da A para a Divisão Especial em 1988."""
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .serie_a_historical_placement_1997_1999 import ARCHIVE, ROOT, _archive_lines

RECEIPT = "docs/evidence/serie-a-descensos-1988-recibo.json"
RECEIPT_SHA = "6413b1bed67d8f1502d934b2f81de1d55c1da711059bd96c1c04005c7b1ae7de"
AID = "serie-a-descenso-1988-divisao-especial"
SOURCE = "https://www.rsssfbrasil.com/tablesae/br1988.htm"
ROUTES={
    "Bangu": (21, "bangu", "RJ", "Bangu Atlético Clube (Rio de Janeiro-RJ)", "L"),
    "Santa Cruz": (22, "santa_cruz", "PE", "Santa Cruz Futebol Clube (Recife-PE)", "F"),
    "Criciúma": (23, "criciuma", "SC", "Cricúma Esporte Clube (Cricúma-SC)", "Q"),
    "América-RJ": (24, "america_gb", "RJ", "América Futebol Clube (Rio de Janeiro-RJ)", "L"),
}
PROOF={
  "closing_contemporary":"https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22191.pdf#page=43",
  "second_level_roster_contemporary":"https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22287.pdf#page=12",
  "america_identity":"https://www.fferj.com.br/clubes/america-fc-rj",
}
ROW=re.compile(r"(\d+)-(.*?) (\d+) (\d+) (\d+)/\s*(\d+) (\d+) (\d+)-(\d+) (\d+) Relegated")

def _lines(data): return [" ".join(x.split()) for x in _archive_lines(data)]

def replay(a,b):
    origin,dest=map(_lines,(a,b))
    if not all(any("You are free to copy this document" in x for x in doc) for doc in (origin,dest)):
        raise ValueError("Acervo sem licença e crédito")
    if "Divisão Especial" not in dest:
        raise ValueError("Divisão Especial de destino não reconhecida")
    rows=origin[origin.index("Final Table - First Phase"):origin.index("Quarterfinals")]
    relegated=[m.groups() for line in rows if (m:=ROW.fullmatch(line))]
    if [x[1] for x in relegated]!=list(ROUTES):
        raise ValueError("Quatro descendentes não identificados")
    first=dest[dest.index("First Phase"):dest.index("Second Phase")]
    verified=[]
    for pos,name,games,wins,pw,pl,loss,gf,ga,pts in relegated:
        pos,games,wins,pw,pl,loss,gf,ga,pts=map(int,(pos,games,wins,pw,pl,loss,gf,ga,pts))
        rank,cid,uf,member,g=ROUTES[name]
        if pos!=rank or games!=23 or wins+pw+pl+loss!=games or 3*wins+2*pw+pl!=pts:
            raise ValueError("Linha do descenso diverge no arquivo")
        at=[i for i,x in enumerate(first) if x==member]
        if len(at)!=1:
            raise ValueError("Participação no segundo nível não identificada de modo único")
        group=next((x[-1] for x in reversed(first[:at[0]]) if re.fullmatch(r"Group [A-Q]",x)),None)
        if group!=g:
            raise ValueError("Grupo na Divisão Especial diverge")
        verified.append(dict(club_id=cid,name=name,state=uf,position_as_archived=pos,points_as_archived=pts,
                             second_level_group=group,member_as_archived=member))
    return verified


def reconcile(packet, a, b, catalogue):
    if packet["status"] != "candidate_only" or packet["corroboration"] != PROOF:
        raise ValueError("Escopo ou fontes de 1988 divergentes")
    if packet["source_sha256"] != {"a_1988": sha256(a).hexdigest(), "b_1989": sha256(b).hexdigest()}:
        raise ValueError("Acervos de 1988–1989 divergentes")
    observed = replay(a, b)
    if observed != packet["observed"]:
        raise ValueError("Recibo altera as transições da Divisão Especial")
    if any(catalogue.get(row["club_id"]) != row["state"] for row in observed):
        raise ValueError("Identidade estadual do clube diverge")
    return tuple(row["club_id"] for row in observed)


def load_accepted_a_b_1988(root=ROOT):
    root = Path(root)
    b = (root / "docs/evidence/rsssf-serie-b-1989-original.bin").read_bytes()
    payload = (root / RECEIPT).read_bytes()
    if sha256(payload).hexdigest() != RECEIPT_SHA:
        raise ValueError("Recibo de 1988 alterado")
    packet = json.loads(payload)
    catalogue = {x["id"]: x["state"] for x in json.loads((root / "config/observatory.json").read_bytes())["clubs"]}
    with ZipFile(root / ARCHIVE) as ar:
        a = ar.read("br1988.bin")
    ids = reconcile(packet, a, b, catalogue)
    eid = "relegation_a_b:1988"
    event = Edition(eid, "relegation_a_b", 1988, "CBF", "BR")
    evidence = Evidence(AID, SOURCE, packet["source_sha256"]["a_1988"], "historical_archive")
    decisions = [
        Decision(f"serie-a-descenso-1988-{cid}-fato-v1", eid, cid, "relegated", AID,
                 "igfb:validacao-documental-v1", "2026-12-12T19:36:00Z",
                 "Descenso corroborado pela imprensa e pela participação na Divisão Especial de 1989; sem pontos.")
        for cid in ids
    ]
    with TemporaryDirectory(prefix="igfb-descenso-1988-") as temp:
        archive_root = Path(temp)
        (archive_root / f"{AID}.bin").write_bytes(a)
        return tuple(materialize_approved(decisions, [event], [evidence], archive_root=archive_root))
