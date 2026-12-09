"""Aceite interno das finais da Copa do Brasil de 1998 a 2000."""
import json

from .copa_do_brasil_final_acceptance import ROOT, load_standard_window

YEARS = (1998, 1999, 2000)
EVIDENCE_ID = "rsssf-copa-do-brasil-finais-1998-2000"
DIGEST = "8221f702f2f0b6aebd5ad5357e16ab53a3f0717a89f2205c1d93922d028e1531"


def load_documentary_accepted_copa_do_brasil_1998_2000(root=ROOT):
    return load_standard_window(root, years=YEARS, evidence_id=EVIDENCE_ID,
                                digest=DIGEST, checked_at="2026-12-09T01:30:00Z")


if __name__ == "__main__":
    print(json.dumps({"accepted_results": len(load_documentary_accepted_copa_do_brasil_1998_2000()),
                      "editions": list(YEARS), "ranking_authorized": False}))
