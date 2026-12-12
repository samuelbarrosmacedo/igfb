"""Preserve semifinal evidence and archived order, distinct from endorsed ranks."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from .serie_a_participation_1971_1972 import _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

EDITION = {
    1994: (
        "86042ac326f434d38f5ad97cf90286ce3f4aad139596e519ae73009ed38f3723",
        "Semifinals", "Finals",
        ("Atletico-MG 3-2 Corinthians", "Corinthians 1-0 Atlético-MG",
         "Palmeiras 3-1 Guarani", "Guarani 1-2 Palmeiras"),
        "3-Guarani ", "4-Atlético-MG ", ("guarani", "atletico_mg"),
    ),
    1995: (
        "acb9a2fa54fa0dff3d41db56bc13f7c0a7dfe878a2cb4d021de64b007d65f76b",
        "Semi-Finals", "Finals",
        ("Cruzeiro 1-1 Botafogo", "Botafogo 0-0 Cruzeiro",
         "Fluminense 4-1 Santos", "Santos 5-2 Fluminense"),
        "3.Cruzeiro ", "4.Fluminense ", ("cruzeiro", "fluminense"),
    ),
    1996: (
        "49c7c804f998efcc6cc533edd2c781e4f75093199eaf5a7ca950a4ed38b968a5",
        "Semifinals (1st leg Dec 5; 2nd leg Dec 8)", "FINAL (1st leg Dec 11; 2nd leg Dec 15)",
        ("Portuguesa 1-0 2-2 Atlético-MG", "Goiás 1-3 2-2 Grêmio"),
        "3.Atlético Mineiro ", "4.Goiás ", ("atletico_mg", "goias"),
    ),
}


def validate_edition(year, raw):
    digest, start, stop, expected, third, fourth, archive_order = EDITION[year]
    if sha256(raw).hexdigest() != digest:
        raise ValueError("Original RSSSF divergente")
    lines = [" ".join(x.split()) for x in _archive_lines(raw)]
    i = lines.index(start)
    j = lines.index(stop, i + 1)
    if any(lines[i+1:j].count(match) != 1 for match in expected):
        raise ValueError("Confronto fora do bloco semifinal")
    if sum(a.startswith(third) and b.startswith(fourth)
           for a, b in zip(lines[j+1:], lines[j+2:])) != 1:
        raise ValueError("Ordem do arquivo não confirmada na tabela após as finais")
    return {"year": year, "source_sha256": digest, "match_lines": expected,
            "archival_order_only": archive_order,
            "third_documented": None, "fourth_documented": None}


def build_review(root=ROOT):
    with ZipFile(Path(root) / ARCHIVE) as archive:
        editions = [validate_edition(y, archive.read(f"br{y}.bin")) for y in EDITION]
    return {"scope": "historical_placement_evidence_only", "editions": editions,
            "approved_results": 0, "ranking_authorized": False}
