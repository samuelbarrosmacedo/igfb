"""Internal acceptance of the 1989 pair; no public scoring."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .serie_a_placement_1989_replay import ARCHIVE, ROOT, RULE, verify_receipt

AID = "serie-a-colocacoes-1989-art69-art72"
RECEIPT = "docs/evidence/serie-a-1989-terceiro-quarto-recibo.json"
DIGEST = "3ac0062dbaf0cece9d95690e03c35657f177aa30d3ff2000d61830a90e88a054"
FINAL = "https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22527.pdf#page=43"
BFR = "https://botafogo.com.br/noticias/1381"
PAIR = {"third": "cruzeiro", "fourth": "botafogo"}

def reconcile(receipt, replay):
    rule = receipt["rule"]
    if (receipt["year"],receipt["scope"],rule["organizer"],rule["source"],rule["articles"],rule["article_57"]) != (
        1989,"internal_pair_only","CBF",RULE,["69 §4","69 §5","72"],"not_located"
    ):
        raise ValueError("Escopo ou regra de 1989 divergiu")
    leading = replay["nonfinalists"][:3]
    source = receipt["contemporary"]
    if (source["source"] != FINAL or source["positions"] != [x["name"] for x in leading]
        or source["points"] != [x["statistics"][6] for x in leading]
        or source["votes"] != [21-x["position"] for x in leading]
        or source["positions"] != ["Cruzeiro","Botafogo","Palmeiras"]
        or leading[0]["position"] != 3 or leading[1]["position"] != 4
        or replay["retained_in_1990"] != 16):
        raise ValueError("Classificação, votos ou permanência divergentes")
    if receipt["institutional"] != {"source":BFR,"date":"2015-05-26","club":"Botafogo","position":4}:
        raise ValueError("Corroboração institucional divergente")
    return PAIR

def load_accepted_1989_placements(root=ROOT):
    root=Path(root)
    raw_receipt=(root/RECEIPT).read_bytes()
    if sha256(raw_receipt).hexdigest()!=DIGEST:
        raise ValueError("Recibo de corroboração alterado")
    replay=verify_receipt(root)
    pair=reconcile(json.loads(raw_receipt),replay)
    edition=Edition("brasileirao:1989","brasileirao",1989,"CBF","BR")
    digest=replay["archive_hashes"]["1989"]
    url="https://www.rsssfbrasil.com/tablesae/br1989.htm"
    evidence=Evidence(AID,url,digest,"historical_archive")
    decisions=[Decision(f"serie-a-1989-{role}-regra-v1",edition.edition_id,club,role,AID,
                         "igfb:validacao-documental-v1","2027-01-01T19:06:00Z",
                         f"CBF arts. 69 §4/§5 e 72 ({RULE}); classificação e votos no Conselho ({FINAL}); permanência 1990. Art. 57 não localizado.")
               for role,club in pair.items()]
    with ZipFile(root/ARCHIVE) as z: raw=z.read("br1989.bin")
    with TemporaryDirectory(prefix="igfb-1989-") as d:
        (Path(d)/f"{AID}.bin").write_bytes(raw)
        return tuple(materialize_approved(decisions,[edition],[evidence],archive_root=Path(d)))
