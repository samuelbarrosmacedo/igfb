"""Aceite interno das finais da Libertadores 2006–2010, sem pontuação."""
import json

from .libertadores_2006_2010_final_review import ROOT, YEARS, build_review
from .libertadores_2011_2015_final_acceptance import load_two_leg_results

ALIASES = {
    "São Paulo": "sao_paulo", "Internacional": "internacional",
    "Grêmio": "gremio", "LDU (Quito)": "LDU Quito",
    "Fluminense": "fluminense", "Estudiantes": "Estudiantes de La Plata",
    "Cruzeiro": "cruzeiro", "Guadalajara": "Chivas Guadalajara",
}


def load_documentary_accepted_libertadores_2006_2010(root=ROOT):
    return load_two_leg_results(root, review_builder=build_review, years=YEARS,
                                aliases=ALIASES, checked_at="2026-12-08T17:00:00Z")


if __name__ == "__main__":
    rows = load_documentary_accepted_libertadores_2006_2010()
    print(json.dumps({"accepted_results": len(rows), "editions": list(YEARS),
                      "ranking_authorized": False}, ensure_ascii=False))
