"""Aceite interno das finais da Copa do Brasil de 2001, 2003 e 2006."""
import json

from .copa_do_brasil_final_acceptance import ROOT, load_standard_window

YEARS = (2001, 2003, 2006)
EVIDENCE_ID = "rsssf-copa-do-brasil-finais-2001-2003-2006"
DIGEST = "447c0356c353d7757ee9447d7905762da55a496cd24ca31a9ee04827ac5c9705"


def load_documentary_accepted_copa_do_brasil_2001_2003_2006(root=ROOT):
    return load_standard_window(root, years=YEARS, evidence_id=EVIDENCE_ID,
                                digest=DIGEST, checked_at="2026-12-09T01:00:00Z")


if __name__ == "__main__":
    print(json.dumps({"accepted_results": len(load_documentary_accepted_copa_do_brasil_2001_2003_2006()),
                      "editions": list(YEARS), "ranking_authorized": False}))
