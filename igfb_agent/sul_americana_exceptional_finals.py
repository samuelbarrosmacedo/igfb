"""Exceções documentais: partida interrompida não é final não disputada."""
from hashlib import sha256
from html import unescape
from pathlib import Path
import re

from .sul_americana_finals_documentary import ARCHIVE, DIGEST, ROOT

SPFC = "https://www.saopaulofc.net/ha-seis-anos-tricolor-conquistava-o-inedito-titulo-da-sul-americana/"
CONMEBOL_2012 = "https://www.conmebol.com/wp-content/uploads/documents/SUDAMERICANA-2020-port.pdf#page=21"
CONMEBOL_2016 = "https://www.conmebol.com/wp-content/uploads/2022/01/Suplemento-6-An%CC%83os-Conmebol_Esp.pdf#page=6"


def build_exceptional_finals(root=ROOT):
    raw = (Path(root) / ARCHIVE).read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Hash do acervo da Sul-Americana diverge")
    html = raw.decode("latin-1")
    section = re.search(r"<h4>Finals</h4>\s*<pre>(.*?)</pre>", html, re.I | re.S)
    if not section:
        raise ValueError("Seção de finais ausente")
    rendered = unescape(re.sub(r"<[^>]*>", "", section[1]))
    # O token histórico 'abd' é distinto de 'n/p'; nenhum deles é placar.
    for pattern in (
        r"^2012 +Tigre +0-0 +abd +São Paulo +\[2nd leg abandoned at 2-0 for .*\] *$",
        r"^2016 +Atlético Nacional +n/p +Chapecoense +\[awarded to Chapecoense\] *$",
    ):
        if len(re.findall(pattern, rendered, re.M)) != 1:
            raise ValueError("Evidência excepcional ausente ou duplicada")
    return {
        "scope": "documentary_exception_only",
        "approved_results": 0,
        "ranking_authorized": False,
        "editions": [
            {"year": 2012, "resolution": "interrupted_return_leg", "champion": "sao_paulo",
             "other_finalist": "Tigre", "first_leg_score": (0, 0),
             "observed_return_leg_score": (2, 0), "completed_return_leg_score": None,
             "sources": (SPFC, CONMEBOL_2012)},
            {"year": 2016, "resolution": "administrative_award_without_play",
             "champion": "chapecoense", "other_finalist": "Atlético Nacional",
             "first_leg_score": None, "observed_return_leg_score": None,
             "completed_return_leg_score": None, "sources": (CONMEBOL_2016,)},
        ],
    }
