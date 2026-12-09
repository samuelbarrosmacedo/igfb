import unittest

from igfb_agent.copa_do_brasil_2008_2010_final_acceptance import (
    ROOT, YEARS, DIGEST, EVIDENCE_ID, load_documentary_accepted_copa_do_brasil_2008_2010,
)
from igfb_agent.copa_do_brasil_final_acceptance import decode_finals


class Copa2008To2010Tests(unittest.TestCase):
    def test_exact_outcomes(self):
        rows = load_documentary_accepted_copa_do_brasil_2008_2010()
        self.assertEqual(len(rows), 6)
        self.assertEqual({(r.year, r.club, r.outcome) for r in rows}, {
            (2008, "sport", "champion"), (2008, "corinthians", "runner_up"),
            (2009, "corinthians", "champion"), (2009, "internacional", "runner_up"),
            (2010, "santos", "champion"), (2010, "vitoria", "runner_up"),
        })

    def test_2008_no_final_shootout(self):
        raw = (ROOT / "docs/evidence" / f"{EVIDENCE_ID}.bin").read_bytes()
        clubs, legs, pens = decode_finals(raw, years=YEARS, digest=DIGEST)[2008]
        self.assertEqual(clubs, ["sport", "corinthians"])
        self.assertEqual(legs, [[1, 3], [2, 0]])
        self.assertIsNone(pens)
