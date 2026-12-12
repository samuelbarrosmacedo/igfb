"""Corroborated Série A third/fourth places for 2012–2014."""
from .serie_a_placement_2015_2017 import review_archived_tables
from .serie_a_standings_review import ROOT

UOL = "https://www.uol.com.br/esporte/futebol/campeonatos/brasileirao/{}/jogos/"
ROWS = {
    2012: (("Grêmio", "gremio", (3, 71, 38, 20, 11, 7, 56, 33)),
           ("São Paulo", "sao_paulo", (4, 66, 38, 20, 6, 12, 59, 37))),
    2013: (("Atlético/PR", "athletico_pr", (3, 64, 38, 18, 10, 10, 65, 49)),
           ("Botafogo", "botafogo", (4, 61, 38, 17, 10, 11, 55, 41))),
    2014: (("Internacional", "internacional", (3, 69, 38, 21, 6, 11, 53, 41)),
           ("Corinthians", "corinthians", (4, 69, 38, 19, 12, 7, 49, 31))),
}
EVIDENCE = {year: ("UOL", UOL.format(year), rows) for year, rows in ROWS.items()}


def build_placement_review(root=ROOT):
    return review_archived_tables(EVIDENCE, {}, root=root)
