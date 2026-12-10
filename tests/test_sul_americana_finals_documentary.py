import unittest

from igfb_agent.sul_americana_finals_documentary import (
    ARCHIVE, ROOT, build_documentary_finals, decode_finals,
)


class SulAmericanaFinalsTest(unittest.TestCase):
    def test_years_and_brazilian_results(self):
        batch = build_documentary_finals()
        self.assertFalse(batch["ranking_authorized"])
        self.assertEqual(batch["approved_results"], 0)
        self.assertEqual(batch["brazilian_results_documented"], 6)
        self.assertEqual([e["year"] for e in batch["editions"]], list(range(2021, 2026)))
        self.assertEqual([c["club_id"] for e in batch["editions"] for c in e["brazilian_results"]],
                         ["athletico_pr", "bragantino", "sao_paulo", "fortaleza", "cruzeiro", "atletico_mg"])
        self.assertEqual(sum(c["outcome"] == "champion" for e in batch["editions"]
                             for c in e["brazilian_results"]), 1)

    def test_penalties_do_not_replace_match_score(self):
        ed = {e["year"]: e for e in build_documentary_finals()["editions"]}
        self.assertEqual((ed[2023]["score"], ed[2023]["penalties"]), ((1, 1), (4, 3)))
        self.assertEqual((ed[2025]["score"], ed[2025]["penalties"]), ((0, 0), (5, 4)))
        self.assertIsNone(ed[2021]["penalties"])

    def test_modified_archive_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Hash"):
            decode_finals((ROOT / ARCHIVE).read_bytes() + b"\n")
