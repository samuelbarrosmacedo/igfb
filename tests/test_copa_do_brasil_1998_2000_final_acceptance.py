import unittest

from igfb_agent.copa_do_brasil_1998_2000_final_acceptance import (
    DIGEST, EVIDENCE_ID, ROOT, YEARS, load_documentary_accepted_copa_do_brasil_1998_2000,
)
from igfb_agent.copa_do_brasil_final_acceptance import decode_finals, reconcile_finals
from igfb_agent.copa_do_brasil_final_review import JUVENTUDE_1999_SCORES, build_review


class Copa1998To2000Tests(unittest.TestCase):
    def test_exact_outcomes(self):
        rows = load_documentary_accepted_copa_do_brasil_1998_2000()
        self.assertEqual(len(rows), 6)
        self.assertEqual({(r.year, r.club, r.outcome) for r in rows}, {
            (1998, "palmeiras", "champion"), (1998, "cruzeiro", "runner_up"),
            (1999, "juventude", "champion"), (1999, "botafogo", "runner_up"),
            (2000, "cruzeiro", "champion"), (2000, "sao_paulo", "runner_up"),
        })

    def test_1999_keeps_club_source_and_match_order(self):
        raw = (ROOT / "docs/evidence" / f"{EVIDENCE_ID}.bin").read_bytes()
        finals = decode_finals(raw, years=YEARS, digest=DIGEST)
        self.assertEqual(finals[1999][1], [[2, 1], [0, 0]])
        decisions = reconcile_finals(build_review(), finals, years=YEARS, evidence_id=EVIDENCE_ID)
        self.assertTrue(all(JUVENTUDE_1999_SCORES in d.rationale for d in decisions
                            if d.edition_id.endswith(":1999")))
