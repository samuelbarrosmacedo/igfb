"""Aceite interno das finais da Libertadores 2001–2005, sem pontuação."""
import json

from .libertadores_2001_2005_final_review import ROOT, YEARS, build_review
from .libertadores_2011_2015_final_acceptance import load_two_leg_results

ALIASES = {
    "São Caetano": "sao_caetano", "Santos": "santos", "São Paulo": "sao_paulo",
    "Atlético-PR": "athletico_pr", "Atlético Paranaense": "athletico_pr",
}


def load_documentary_accepted_libertadores_2001_2005(root=ROOT):
    return load_two_leg_results(root, review_builder=build_review, years=YEARS,
                                aliases=ALIASES, checked_at="2026-12-08T18:00:00Z")


if __name__ == "__main__":
    rows = load_documentary_accepted_libertadores_2001_2005()
    print(json.dumps({"accepted_results": len(rows), "editions": list(YEARS),
                      "ranking_authorized": False}, ensure_ascii=False))
