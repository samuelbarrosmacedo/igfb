"""Aceite interno das finais da Libertadores 1996–2000, sem pontuação."""
import json

from .libertadores_1996_2000_final_review import ROOT, YEARS, build_review
from .libertadores_2011_2015_final_acceptance import load_two_leg_results

# Nomes específicos deste recorte. Barcelona não é um alias global.
ALIASES = {
    "América Cali": "América de Cali", "Cruzeiro": "cruzeiro",
    "Vasco da Gama": "vasco", "Barcelona": "Barcelona SC",
    "Palmeiras": "palmeiras",
}


def load_documentary_accepted_libertadores_1996_2000(root=ROOT):
    return load_two_leg_results(root, review_builder=build_review, years=YEARS,
                                aliases=ALIASES, checked_at="2026-12-08T19:00:00Z")


if __name__ == "__main__":
    rows = load_documentary_accepted_libertadores_1996_2000()
    print(json.dumps({"accepted_results": len(rows), "editions": list(YEARS),
                      "ranking_authorized": False}, ensure_ascii=False))
