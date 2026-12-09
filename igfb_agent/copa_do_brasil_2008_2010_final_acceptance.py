"""Aceite interno das finais da Copa do Brasil de 2008 a 2010."""
import json

from .copa_do_brasil_final_acceptance import ROOT, load_standard_window

YEARS = tuple(range(2008, 2011))
EVIDENCE_ID = "rsssf-copa-do-brasil-finais-2008-2010"
DIGEST = "c591f0c5f01d09031081b724a13f95494da8f810793d69943215fe1ae4652fed"


def load_documentary_accepted_copa_do_brasil_2008_2010(root=ROOT):
    return load_standard_window(root, years=YEARS, evidence_id=EVIDENCE_ID,
                                digest=DIGEST, checked_at="2026-12-09T00:30:00Z")


if __name__ == "__main__":
    print(json.dumps({"accepted_results": len(load_documentary_accepted_copa_do_brasil_2008_2010()),
                      "editions": list(YEARS), "ranking_authorized": False}))
