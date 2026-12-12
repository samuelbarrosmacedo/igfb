"""Só a transição observada Série A 1998 → Série B 1999, sem pontuar."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json
import re

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .serie_a_historical_placement_1997_1999 import ARCHIVE, HASHES, _archive_lines
from .serie_a_placement_1998_acceptance import MIRROR

ROOT=Path(__file__).resolve().parents[1]
EVIDENCE_ID="serie-a-descenso-1998-documental-original"
RECEIPT="docs/evidence/serie-a-descenso-1998-recibo.json"
RECEIPT_DIGEST="d87728b0e7c9d4d68a7f303695ae9823e2701bd4737838ec649fff84271cc19a"
A_SOURCE="https://www.rsssfbrasil.com/tablesae/br1998.htm"
B_SOURCE="https://www.rsssfbrasil.com/tablesae/br1999l2.htm"
B_DIGEST="2a15f7232eb68fb6f68a6f4f0433c8c7b09eba3aa6249a08f1651fc7b41f8d8d"
RULE_DIGEST="1e5bda1671a5c90f5d6e8f12efed02a427973b76d032d316ea5e309903f02c8c"
BRAGANCA="https://www.cbf.com.br/futebol-brasileiro/noticias/detalhes/competicoes-campeonato-brasileiro-serie-a/red-bull-bragantino-completa-97-anos"
PRESS_A="https://www1.folha.uol.com.br/fsp/campinas/cm13119814.htm"
PRESS_B="https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1999/08/DIARIO_DA_MANHA_1999_08_16.pdf#page=14"
CASES={
    "América/MG":("america_mg","MG","América-MG",5),
    "Goiás":("goias","GO","Goiás",3),
    "Bragantino":("bragantino","SP","Bragantino",12),
    "América/RN":("america_rn","RN","América-RN",21),
}
YEAR=1998
EID=f"relegation_a_b:{YEAR}"

def block(raw,end):
    lines=[" ".join(x.split()) for x in _archive_lines(raw)]
    start=lines.index("Table:")
    stop=lines.index(end,start+1)
    return lines[start+1:stop]

def reconcile(brief,a,b,catalogue):
    if (brief["year"],brief["destination_year"],brief["phase"],brief["status"])!=(1998,1999,"primeira_fase","observed_not_accepted"):
        raise ValueError("A transição prevista é só 1998–1999")
    if brief["rule"]!={"article":9,"sha256":RULE_DIGEST,"url":MIRROR}:
        raise ValueError("Art. 9 do regulamento de 1998 não coincide")
    if (brief["origin"],brief["destination"])!=(
        {"file":"br1998.bin","sha256":HASHES[1998],"url":A_SOURCE},
        {"file":"rsssf-br1999l2.html","sha256":B_DIGEST,"url":B_SOURCE}
    ) or (sha256(a).hexdigest(),sha256(b).hexdigest())!=(HASHES[1998],B_DIGEST):
        raise ValueError("Originais de origem/destino divergentes")
    b_text=" ".join(_archive_lines(b))
    if "Copyright Ricardo Pontes, RSSSF and RSSSF Brazil" not in b_text or "You are free to copy" not in b_text:
        raise ValueError("Acervo de 1999 sem atribuição ou licença prevista")
    if brief["crosscheck"]!={"origin_press":PRESS_A,"destination_press":PRESS_B,"bragantino_sporting_identity":BRAGANCA,
                             "same_legal_entity":False,"id_labels_preserved":True}:
        raise ValueError("A continuidade do Bragantino não equivale a identidade jurídica")
    origin=block(a,"[Jul 25]")
    target=block(b,"Round 1")
    matches=[m.groups() for l in origin if (m:=re.fullmatch(r"(2[1-4])\.(.*?) 23 (\d+) (\d+) (\d+) (\d+)-(\d+) (\d+) Relegated",l))]
    if [int(r[0]) for r in matches]!=list(range(21,25)) or len(brief["rows"])!=4:
        raise ValueError("Os quatro últimos precisam estar no bloco da primeira fase")
    seen=[]
    for (pos,label,w,d,l,gf,ga,pts), observed in zip(matches,brief["rows"],strict=True):
        cid,uf,b_label,b_pos=CASES[label]
        b_lines=[m.groups() for v in target if (m:=re.fullmatch(rf"(\d+)\.{re.escape(b_label)} 21 (\d+) (\d+) (\d+) (\d+)-(\d+) (\d+)(?: (?:Qualified|Relegated))?",v))]
        if len(b_lines)!=1 or int(b_lines[0][0])!=b_pos or catalogue.get(cid)!=uf:
            raise ValueError(f"Identidade ou presença na B não demonstrada: {label}")
        expected=dict(id=cid,state=uf,cbf_archive_label=label,division_b_label=b_label,position_A=int(pos),games_A=23,
                      wins=int(w),draws=int(d),losses=int(l),goals_for=int(gf),goals_against=int(ga),points=int(pts),
                      position_B=b_pos,games_B=21,points_B=int(b_lines[0][6]))
        if observed!=expected:
            raise ValueError(f"Classificação ou números divergem na edição: {label}")
        seen.append(cid)
    return seen

def load_accepted_a_b_1998(root=ROOT):
    root=Path(root)
    raw=(root/RECEIPT).read_bytes()
    if sha256(raw).hexdigest()!=RECEIPT_DIGEST:
        raise ValueError("Recibo de 1998 alterado")
    with ZipFile(root/ARCHIVE) as ar:
        a=ar.read("br1998.bin")
    b=(root/"docs/evidence/rsssf-serie-b-1999-original.bin").read_bytes()
    catalog={x["id"]:x["state"] for x in json.loads((root/"config/observatory.json").read_text())["clubs"]}
    ids=reconcile(json.loads(raw),a,b,catalog)
    source=Evidence(EVIDENCE_ID,A_SOURCE,HASHES[YEAR],"historical_archive")
    ed=Edition(EID,"relegation_a_b",YEAR,"CBF","BR")
    decisions=[Decision(f"serie-a-descenso-1998-{cid}-v1",EID,cid,"relegated",EVIDENCE_ID,"igfb:validacao-documental-v1",
                        "2026-12-12T18:30:00Z","Art. 9 exclusivo de 1998 e presença observada na Série B de 1999; sem inferir regra para outras edições.") for cid in ids]
    with TemporaryDirectory(prefix="igfb-descenso-1998-") as d:
        (Path(d)/f"{EVIDENCE_ID}.bin").write_bytes(a)
        return tuple(materialize_approved(decisions,[ed],[source],archive_root=Path(d)))
