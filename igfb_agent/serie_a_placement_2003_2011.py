"""Corroborate the earliest third/fourth places in the modern Série A tables."""
from .serie_a_placement_2012_2014 import UOL
from .serie_a_placement_2015_2017 import review_archived_tables
from .serie_a_standings_review import ROOT

ROWS = {
    2003: (("São Paulo", "sao_paulo", (3, 78, 46, 22, 12, 12, 81, 67)),
           ("São Caetano", "sao_caetano", (4, 74, 46, 19, 14, 13, 53, 37))),
    2004: (("São Paulo", "sao_paulo", (3, 82, 46, 24, 10, 12, 78, 43)),
           ("Palmeiras", "palmeiras", (4, 79, 46, 22, 13, 11, 72, 47))),
    2005: (("Goiás", "goias", (3, 74, 42, 22, 8, 12, 68, 51)),
           ("Palmeiras", "palmeiras", (4, 70, 42, 20, 10, 12, 81, 65))),
    2006: (("Grêmio", "gremio", (3, 67, 38, 20, 7, 11, 64, 45)),
           ("Santos", "santos", (4, 64, 38, 18, 10, 10, 58, 36))),
    2007: (("Flamengo", "flamengo", (3, 61, 38, 17, 10, 11, 55, 49)),
           ("Fluminense", "fluminense", (4, 61, 38, 16, 13, 9, 57, 39))),
    2008: (("Cruzeiro", "cruzeiro", (3, 67, 38, 21, 4, 13, 59, 44)),
           ("Palmeiras", "palmeiras", (4, 65, 38, 19, 8, 11, 55, 45))),
    2009: (("São Paulo", "sao_paulo", (3, 65, 38, 18, 11, 9, 57, 42)),
           ("Cruzeiro", "cruzeiro", (4, 62, 38, 18, 8, 12, 58, 53))),
    2010: (("Corinthians", "corinthians", (3, 68, 38, 19, 11, 8, 65, 41)),
           ("Grêmio", "gremio", (4, 63, 38, 17, 12, 9, 68, 43))),
    2011: (("Fluminense", "fluminense", (3, 63, 38, 20, 3, 15, 60, 51)),
           ("Flamengo", "flamengo", (4, 61, 38, 15, 16, 7, 59, 47))),
}
OVERRIDES = {
    2003: ("Folha de S.Paulo", "https://www1.folha.uol.com.br/folha/especial/2003/campeonatobrasileiro/serie_a-classificacao.shtml"),
    2008: ("UOL", "https://www.uol.com.br/esporte/futebol/campeonatos/brasileiro/2008/classificacao.jhtm"),
}
EVIDENCE = {year: (*OVERRIDES.get(year, ("UOL", UOL.format(year))), rows) for year, rows in ROWS.items()}
SUPPORT = {
    2003: ("São Paulo FC confirma o 3º lugar", "https://www.saopaulofc.net/enciclopedia-campeonato-brasileiro-2/"),
    2004: ("Folha registra a classificação e a sanção de 2004",
           "https://www1.folha.uol.com.br/folha/especial/2004/campeonatobrasileiro/serie_a-classificacao.shtml"),
}


def build_placement_review(root=ROOT):
    return review_archived_tables(EVIDENCE, SUPPORT, root=root)
