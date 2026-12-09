"""Aceite interno da final inaugural e das finais de 1992 a 1997."""
import json

from .copa_do_brasil_final_acceptance import ROOT, load_standard_window

YEARS = (1989, *range(1992, 1998))
EVIDENCE_ID = "rsssf-copa-do-brasil-finais-1989-1992-1997"
DIGEST = "f2c697221df3afa930a9c50c2857bf0ee627f0939a253b4407a29f6cd1ab8661"


def load_documentary_accepted_copa_do_brasil_1989_1992_1997(root=ROOT):
    return load_standard_window(root, years=YEARS, evidence_id=EVIDENCE_ID,
                                digest=DIGEST, checked_at="2026-12-09T02:00:00Z")


if __name__ == "__main__":
    print(json.dumps({"accepted_results": len(load_documentary_accepted_copa_do_brasil_1989_1992_1997()),
                      "editions": list(YEARS), "ranking_authorized": False}))
