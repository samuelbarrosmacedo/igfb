"""Documentary zero for the 1992 expansion, not a scoring result."""
import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from .serie_a_historical_placement_1997_1999 import ARCHIVE, ROOT
from .serie_a_participation_1991_1992 import build_review as review_1992
from .serie_a_participation_1993 import build_review as review_1993

RECEIPT = "docs/evidence/serie-a-expansao-1992-recibo.json"
RECEIPT_SHA = "0924d45b2de027976fa0b981307cb12c6c3d00c20562022029b84dfc82547360"
SOURCES = {
    "contemporary_expansion": "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1991/12/DIARIO_DA_MANHA_1991_12_19.pdf#page=14",
    "contemporary_no_relegation": "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1992/01/DIARIO_DA_MANHA_1992_01_20.pdf#page=16",
    "contemporary_independent": "https://static-storage.dnoticias.pt/www-assets.dnoticias.pt/documents/Diario.25.01.1992.pdf#page=21",
    "institutional_retrospective": "https://centroatleticanodememoria.com.br/enciclopedia/Campeonato_Brasileiro_1993",
}

def _key(r):
    return r["match_name"], r["source_uf"]

def reconcile(packet, raw92, raw93, roster92, roster93):
    if packet["status"] != "documentation_only" or packet["origin_year"] != 1992 or packet["destination_year"] != 1993:
        raise ValueError("Escopo documental 1992–1993 divergente")
    if packet["archive_sha256"] != {"1992":sha256(raw92).hexdigest(), "1993":sha256(raw93).hexdigest()} or packet["sources"] != SOURCES:
        raise ValueError("Fontes ou hashes de 1992–1993 divergentes")
    old, new = ({_key(x) for x in roster} for roster in (roster92, roster93))
    if len(roster92) != len(old) or len(roster93) != len(new) or (len(old),len(new)) != (20,32) or old-new:
        raise ValueError("Conjunto de participantes de 1992–1993 divergente")
    additions = sorted([list(x) for x in new-old])
    if packet["added_to_a"] != additions or len(additions) != 12:
        raise ValueError("Expansão de participantes divergente")
    if not {("Náutico","PE"),("Paysandu","PA")} <= old & new or packet["effective_descents"] != 0:
        raise ValueError("Descenso previsto não equivale à transição efetiva")
    return {"year":1992,"retained":len(old),"added":len(additions),"effective_descents":0}

def build_exception(root=ROOT):
    root = Path(root)
    raw = (root / RECEIPT).read_bytes()
    if sha256(raw).hexdigest() != RECEIPT_SHA:
        raise ValueError("Recibo de expansão de 1992 alterado")
    with ZipFile(root / ARCHIVE) as ar:
        a92,a93 = (ar.read(f"br{y}.bin") for y in (1992,1993))
    return reconcile(json.loads(raw),a92,a93,review_1992(1992,root=root)["participants"],review_1993(root=root)["participants"])
