"""Aceite interno dos quatro resultados brasileiros da Libertadores 1971–1980."""
import json

from .libertadores_1971_1980_final_review import ROOT, build_review
from .libertadores_1981_1990_final_acceptance import load_playoff_results

BRAZILIAN_YEARS = (1974, 1976, 1977, 1980)
VENUES = {1974: "(in Santiago)", 1976: "(in Santiago)", 1977: "(in Montevideo)"}
ALIASES = {"São Paulo": "sao_paulo", "Cruzeiro": "cruzeiro", "Internacional": "internacional"}


def load_documentary_accepted_libertadores_1971_1980(root=ROOT):
    return load_playoff_results(root, review_builder=build_review, years=BRAZILIAN_YEARS,
                                venues=VENUES, aliases=ALIASES,
                                checked_at="2026-12-08T22:00:00Z")


if __name__ == "__main__":
    rows = load_documentary_accepted_libertadores_1971_1980()
    print(json.dumps({"accepted_results": len(rows), "editions": list(BRAZILIAN_YEARS),
                      "ranking_authorized": False}, ensure_ascii=False))
