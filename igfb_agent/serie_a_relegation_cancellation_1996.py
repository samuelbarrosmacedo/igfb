"""Prova documental da continuidade de 1996 a 1997, sem emitir resultados."""
import json
from hashlib import sha256
from pathlib import Path
import re
from zipfile import ZipFile

from .serie_a_historical_placement_1997_1999 import ARCHIVE, ROOT, _archive_lines
from .serie_a_participation_1995_1996 import build_review as review_1996
from .serie_a_participation_1997_1998 import build_review as review_1997

RECEIPT = "docs/evidence/serie-a-cancelamento-1996-recibo.json"
RECEIPT_SHA = "b1864531d55dc6546371fb4ea9e90299da8f37cadcb7d2120d8185dadb99178b"
SOURCE_DECISION = "https://www1.folha.uol.com.br/fol/esp/s2028230.htm"
SOURCE_B = "https://www1.folha.uol.com.br/fsp/1997/7/02/esporte/17.html"


def _key(row):
    name = row["match_name"]
    exact_aliases = {"Atlético/MG": "Atlético-MG", "Atlético/PR": "Atlético-PR"}
    return exact_aliases.get(name, name), row["source_uf"]


def _lines(raw):
    return [" ".join(x.split()) for x in _archive_lines(raw)]


def reconcile(packet, a96, a97, b97, roster96, roster97):
    sources = {"a96": a96, "a97": a97, "b97": b97}
    if packet["source_sha256"] != {k: sha256(v).hexdigest() for k, v in sources.items()}:
        raise ValueError("Acervos de 1996–1997 divergentes")
    if ((packet["status"], packet["origin_year"], packet["contemporary_decision"], packet["contemporary_b_roster"])
            != ("documentation_only", 1996, SOURCE_DECISION, SOURCE_B)):
        raise ValueError("Escopo documental ou fontes divergentes")
    old, new = ({_key(x) for x in roster} for roster in (roster96, roster97))
    if (len(old), len(new)) != (24, 26) or new - old != {("América/RN", "RN"), ("União São João", "SP")} or old - new:
        raise ValueError("O conjunto da Série A não confirma o cancelamento")
    marked = re.compile(r"(\d+)\.(Fluminense|Bragantino) \d.* Relegated")
    rows = {m.groups() for line in _lines(a96) if (m := marked.fullmatch(line))}
    if rows != {("23", "Fluminense"), ("24", "Bragantino")}:
        raise ValueError("Posições e marca esportiva de 1996 divergentes")
    dest = _lines(b97)
    start = dest.index("Participating Clubs:")
    end = next(i for i, x in enumerate(dest[start + 1:], start + 1) if x.startswith("Note:"))
    clubs = dest[start + 1:end]
    if len(clubs) != 25 or len(set(clubs)) != 25 or any("Bragantino" in x or "Fluminense" in x for x in clubs):
        raise ValueError("Lista da Série B de 1997 diverge")
    if not any("You are free to copy this document" in x for x in dest):
        raise ValueError("Licença de reprodução da Série B ausente")
    observed = {
        x: {"in_a_1997": (x, uf) in new, "in_b_1997": False, "label": "cancelado_sem_transicao"}
        for x, uf in (("Fluminense", "RJ"), ("Bragantino", "SP"))
    }
    if (not all(r["in_a_1997"] for r in observed.values()) or packet["records"] != observed
            or (packet["retained_in_a"], packet["added_to_a"], packet["actual_a_b_descents"]) != (24, 2, 0)):
        raise ValueError("Continuidade de 1996 ou natureza do caso diverge")
    return {"year": 1996, "retained": len(old), "effective_descents": 0, "records": observed}


def build_exception(root=ROOT):
    root = Path(root)
    payload = (root / RECEIPT).read_bytes()
    if sha256(payload).hexdigest() != RECEIPT_SHA:
        raise ValueError("Recibo de cancelamento de 1996 alterado")
    with ZipFile(root / ARCHIVE) as ar:
        a96, a97 = (ar.read(f"br{y}.bin") for y in (1996, 1997))
    b97 = (root / "docs/evidence/rsssf-serie-b-1997-original.bin").read_bytes()
    return reconcile(json.loads(payload), a96, a97, b97, review_1996(1996, root=root)["participants"],
                     review_1997(1997, root=root)["participants"])
