"""Aceite interno das finais da Copa do Brasil de 2011 a 2015."""
import json

from .copa_do_brasil_final_acceptance import ROOT, load_standard_window

YEARS = tuple(range(2011, 2016))
EVIDENCE_ID = "rsssf-copa-do-brasil-finais-2011-2015"
DIGEST = "b05027cece912d6e01870fd0469b262140c62a44fa3dcf3b7ccb6017cd905034"


def load_documentary_accepted_copa_do_brasil_2011_2015(root=ROOT):
    return load_standard_window(root, years=YEARS, evidence_id=EVIDENCE_ID,
                                digest=DIGEST, checked_at="2026-12-09T00:00:00Z")


if __name__ == "__main__":
    print(json.dumps({"accepted_results": len(load_documentary_accepted_copa_do_brasil_2011_2015()),
                      "editions": list(YEARS), "ranking_authorized": False}))
