"""Dois lugares documentais de 1998, regidos pelo art. 10, sem pontos."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json
import re

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .serie_a_historical_placement_1997_1999 import ARCHIVE, HASHES, _archive_lines, validate_edition

ROOT=Path(__file__).resolve().parents[1]
RECEIPT="docs/evidence/serie-a-1998-terceiro-quarto-recibo.json"
RECEIPT_DIGEST="3fdc6d119ac8bc74ec240cd9703f0f00521a8988f62807a3b870950c86a57422"
MIRROR="https://www.uol.com.br/esporte/futebol/bras98reg.htm"
RSSSF="https://www.rsssfbrasil.com/tablesae/br1998.htm"
PLACAR="https://www.spfcpedia.com.br/ebooks/site/placar_1366b_guia-do-brasileiro-2012.pdf#page=27"
AID="serie-a-colocacoes-1998-regra-art10"
YEAR=1998
EID=f"brasileirao:{YEAR}"
NAMES={"portuguesa":"Portuguesa","santos":"Santos"}

def reconcile_1998(receipt, raw):
    rule=receipt["rule"]; back=receipt["independent_outcome"]
    if (receipt["year"],receipt["scope"],rule["organizer"],rule["mirror"],rule["edition_date"],rule["article"],rule["rule_id"],rule["organizer_scope"])!=(
        YEAR,"verified_regulation_and_archive_not_public_scoring","CBF",MIRROR,"1998-05-15",10,
        "cbf_1998_art10_melhor_fase_inicial_dos_eliminados","general_placements_3_to_8_in_technical_council_section"
    ) or not re.fullmatch(r"[0-9a-f]{64}",rule["sha256"]):
        raise ValueError("A regra de 1998 ou seu escopo diverge")
    if receipt["archive"]!={"url":RSSSF,"sha256":HASHES[YEAR],"member":"br1998.bin"}:
        raise ValueError("O acervo da edição não coincide")
    replay=validate_edition(YEAR,raw)
    if replay["stage"]!="title_knockout" or set(replay["eliminated"])!=set(NAMES) or set(replay["finalists"])!={"cruzeiro","corinthians"}:
        raise ValueError("Semifinais ou finalistas de 1998 divergentes")
    lines=[" ".join(x.split()) for x in _archive_lines(raw)]
    # A página também contém outras tabelas. Usar só as 24 linhas da fase de 23 jogos.
    first=lines.index("Table:")
    last=next(i for i in range(first+1,len(lines)) if lines[i].startswith("[Jul "))
    pattern=r"^(\d+)\.([^\d]+?) 23 \d+ \d+ \d+ \d+-\s*\d+ (\d+)(?:\s.*)?$"
    matches=[m.groups() for line in lines[first+1:last] if (m:=re.match(pattern,line))]
    parsed=[(int(i),name,int(points)) for i,name,points in matches]
    if [x[0] for x in parsed]!=list(range(1,25)):
        raise ValueError("A primeira fase exige 24 posições distintas")
    chosen=[{"id":cid,"position":pos,"points":pts} for pos,name,pts in parsed for cid,label in NAMES.items() if name==label]
    if len(chosen)!=2 or chosen!=receipt["regular_stage"] or chosen[0]["points"]<=chosen[1]["points"]:
        raise ValueError("A ordem inicial não sustenta a ordem final")
    clubs=[v["id"] for v in chosen]
    if back!={"source":PLACAR,"reported":clubs}:
        raise ValueError("A colocação calculada diverge da corroboração")
    return clubs

def load_accepted_1998_placements(root=ROOT):
    root=Path(root)
    blob=(root/RECEIPT).read_bytes()
    if sha256(blob).hexdigest()!=RECEIPT_DIGEST:
        raise ValueError("Recibo da regra de 1998 foi alterado")
    with ZipFile(root/ARCHIVE) as z:
        raw=z.read("br1998.bin")
    clubs=reconcile_1998(json.loads(blob),raw)
    edition=Edition(EID,"brasileirao",YEAR,"CBF","BR")
    evidence=Evidence(AID,RSSSF,HASHES[YEAR],"historical_archive")
    approvals=[Decision(f"serie-a-1998-{role}-regra-v1",EID,cid,role,AID,"igfb:validacao-documental-v1",
                      "2026-12-12T18:30:00Z",f"Art. 10 das normas CBF de 1998 ({MIRROR}), primeira fase e semifinais cruzadas.")
               for role,cid in zip(("third","fourth"),clubs,strict=True)]
    with TemporaryDirectory(prefix="igfb-1998-") as d:
        (Path(d)/f"{AID}.bin").write_bytes(raw)
        return tuple(materialize_approved(approvals,[edition],[evidence],archive_root=Path(d)))
