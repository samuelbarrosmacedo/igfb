import unittest
from collections import Counter

from igfb_agent.copa_do_brasil_final_acceptance import (
    EVIDENCE_ID, ROOT, YEARS, build_review, decode_finals,
    load_documentary_accepted_copa_do_brasil_2021_2025, reconcile_finals,
)


class CopaDoBrasilFinalAcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.raw = (ROOT / "docs/evidence" / f"{EVIDENCE_ID}.bin").read_bytes()

    def test_exact_results(self):
        rows = load_documentary_accepted_copa_do_brasil_2021_2025()
        self.assertEqual(len(rows), 10)
        self.assertEqual(Counter(r.outcome for r in rows), {"champion": 5, "runner_up": 5})
        self.assertEqual({r.year for r in rows}, set(YEARS))
        self.assertEqual({r.club for r in rows if r.year == 2025}, {"corinthians", "vasco"})

    def test_penalties_not_part_of_match_score(self):
        _, legs, penalties = decode_finals(self.raw)[2022]
        self.assertEqual(legs, [[0, 0], [1, 1]])
        self.assertEqual(penalties, [6, 5])

    def test_modified_archive_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Hash"):
            decode_finals(self.raw + b"\n")

    def test_cbf_conflict_is_rejected(self):
        review = build_review()
        row = next(row for row in review["editions"] if row["year"] == 2022)
        row["final"]["penalties"] = [5, 6]
        with self.assertRaisesRegex(ValueError, "divergem: 2022"):
            reconcile_finals(review, decode_finals(self.raw))
