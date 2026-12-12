"""Document final-stage distinctions in 1997–99 without assigning ordinal results."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from .serie_a_participation_1971_1972 import _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

HASHES = {
    1997: "889fa65d3ca0741d74f08858b671c077feb82f3c1a5419d6af86442b1f176ece",
    1998: "8eca7b274694553701d50473792f5e26a248c2faad04bd75dfce8df249fb0cb1",
    1999: "f715fd77cdcfc6a15b875f6ebab4ecd766f3e6b99d9632efb08d895ff75bb476",
}
SOURCES = {
    1997: ("https://www1.folha.uol.com.br/fsp/esporte/fk011201.htm",
           "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1997/12/DIARIO_DA_MANHA_1997_12_04.pdf#page=13"),
    1998: ("https://www1.folha.uol.com.br/fsp/esporte/fk30119803.htm",
           "https://www1.folha.uol.com.br/fsp/esporte/fk13129802.htm"),
    1999: ("https://www1.folha.uol.com.br/fsp/esporte/fk2511199917.htm",
           "https://www1.folha.uol.com.br/fsp/esporte/fk0612199901.htm",
           "https://www1.folha.uol.com.br/fol/esp/ult11121999015.htm"),
}


def _block(lines, start, end):
    i = lines.index(start)
    return lines[i + 1:lines.index(end, i + 1)]


def _verify_lines(block, expected):
    if any(block.count(x) != 1 for x in expected):
        raise ValueError("A evidência da fase não coincide com o bloco arquivado")


def validate_edition(year, raw):
    digest = sha256(raw).hexdigest()
    if digest != HASHES[year]:
        raise ValueError("Original RSSSF divergente")
    lines = [" ".join(x.split()) for x in _archive_lines(raw)]
    if year == 1997:
        start = lines.index("Final [Dec 14,21]")
        group_a = max(i for i, line in enumerate(lines[:start]) if line == "Group A")
        group_b = lines.index("Group B", group_a + 1, start)
        a = lines[group_a + 1:group_b]
        b = lines[group_b + 1:start]
        _verify_lines(a, ["1.Vasco da Gama 6 4 2 0 14- 5 14 Qualified for Final", "2.Flamengo 6 2 2 2 7- 8 8"])
        _verify_lines(b, ["1.Palmeiras 6 5 1 0 10- 4 16 Qualified for Final", "2.Santos 6 2 1 3 9-10 7"])
        detail = {"stage": "semifinal_groups", "second_in_group": ["flamengo", "santos"],
                  "finalists": ["vasco", "palmeiras"]}
    elif year == 1998:
        block = _block(lines, "Semifinals", "Final")
        _verify_lines(block, ["Cruzeiro 3-1 Portuguesa", "Portuguesa 2-1 Cruzeiro",
                              "Portuguesa 0-1 Cruzeiro", "Santos 2-1 Corinthians",
                              "Corinthians 2-0 Santos", "Corinthians 1-1 Santos"])
        detail = {"stage": "title_knockout", "eliminated": ["portuguesa", "santos"],
                  "finalists": ["cruzeiro", "corinthians"]}
    else:
        block = _block(lines, "Second Round", "Final")
        _verify_lines(block, ["São Paulo 2-3 Corinthians", "Corinthians 2-1 São Paulo",
                              "Atlético/MG 3-0 Vitória", "Vitória 2-1 Atlético/MG",
                              "Vitória 0-3 Atlético/MG"])
        path = lines.index("Qualification Copa Libertadores 2000:")
        _verify_lines(lines[path:], ["Atlético/PR 4-2 São Paulo", "Cruzeiro 3-1 Vitória",
                                    "Final for Fourth Copa Libertadores Place"])
        detail = {"stage": "title_knockout", "eliminated": ["sao_paulo", "vitoria"],
                  "finalists": ["corinthians", "atletico_mg"], "separate_libertadores_qualifier": True}
    return {"year": year, "source_sha256": digest, "source_urls": SOURCES[year],
            "third_documented": None, "fourth_documented": None, **detail}


def build_review(root=ROOT):
    with ZipFile(Path(root) / ARCHIVE) as archive:
        editions = [validate_edition(y, archive.read(f"br{y}.bin")) for y in HASHES]
    return {"scope": "historical_placement_evidence_only", "editions": editions,
            "approved_results": 0, "ranking_authorized": False}
