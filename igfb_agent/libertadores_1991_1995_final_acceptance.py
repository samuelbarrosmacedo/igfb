"""Aceite interno das finais da Libertadores 1991–1995, sem pontuação."""
import json

from .libertadores_1991_1995_final_review import ROOT, YEARS, build_review
from .libertadores_2011_2015_final_acceptance import load_two_leg_results

ALIASES = {
    "São Paulo": "sao_paulo", "Grêmio": "gremio", "Colo Colo": "Colo-Colo",
    "Newell's Old Boys": "Newell’s Old Boys", "Univ. Católica": "Universidad Católica",
}


def load_documentary_accepted_libertadores_1991_1995(root=ROOT):
    return load_two_leg_results(root, review_builder=build_review, years=YEARS,
                                aliases=ALIASES, checked_at="2026-12-08T20:00:00Z")


if __name__ == "__main__":
    rows = load_documentary_accepted_libertadores_1991_1995()
    print(json.dumps({"accepted_results": len(rows), "editions": list(YEARS),
                      "ranking_authorized": False}, ensure_ascii=False))
