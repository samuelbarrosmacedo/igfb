import unittest

from igfb_agent.sul_americana_finals_documentary import (
    ARCHIVE, ROOT, build_documentary_finals, decode_finals,
)


class SulAmericanaFinalsTest(unittest.TestCase):
    def test_years_and_brazilian_results(self):
        batch = build_documentary_finals()
        self.assertFalse(batch["ranking_authorized"])
        self.assertEqual(batch["approved_results"], 0)
        self.assertEqual(batch["brazilian_results_documented"], 12)
        self.assertEqual([e["year"] for e in batch["editions"]], [y for y in range(2002, 2026) if y not in {2012, 2016}])
        self.assertEqual([c["club_id"] for e in batch["editions"] for c in e["brazilian_results"]],
                         ["internacional", "fluminense", "goias", "ponte_preta", "flamengo", "athletico_pr", "athletico_pr", "bragantino", "sao_paulo", "fortaleza", "cruzeiro", "atletico_mg"])
        self.assertEqual(sum(c["outcome"] == "champion" for e in batch["editions"]
                             for c in e["brazilian_results"]), 3)

    def test_penalties_do_not_replace_match_score(self):
        ed = {e["year"]: e for e in build_documentary_finals()["editions"]}
        self.assertEqual((ed[2023]["score"], ed[2023]["penalties"]), ((1, 1), (4, 3)))
        self.assertEqual((ed[2025]["score"], ed[2025]["penalties"]), ((0, 0), (5, 4)))
        self.assertIsNone(ed[2021]["penalties"])

    def test_two_legs_and_reverse_archive_orientation(self):
        ed = {e["year"]: e for e in build_documentary_finals()["editions"]}
        self.assertEqual((ed[2017]["legs"], ed[2017]["score"], ed[2017]["penalties"]),
                         (((2, 1), (1, 1)), (3, 2), None))
        self.assertEqual((ed[2018]["winner"], ed[2018]["score"], ed[2018]["penalties"]),
                         ("Athletico Paranaense", (2, 2), (4, 3)))
        self.assertEqual(ed[2019]["brazilian_results"], [])
        self.assertEqual(ed[2020]["brazilian_results"], [])

    def test_early_order_tiebreak_and_internal_identity(self):
        ed = {e["year"]: e for e in build_documentary_finals()["editions"]}
        self.assertEqual((ed[2008]["legs"], ed[2008]["score"]), (((1, 0), (1, 1)), (2, 1)))
        self.assertEqual((ed[2010]["legs"], ed[2010]["score"], ed[2010]["penalties"]),
                         (((0, 2), (3, 1)), (3, 3), (5, 3)))
        self.assertEqual(ed[2013]["brazilian_results"],
                         [{"club_id": "ponte_preta", "outcome": "runner_up",
                           "identity_scope": "documentary_only"}])

    def test_2007_away_goals_are_not_penalties(self):
        ed = {e["year"]: e for e in build_documentary_finals()["editions"]}
        self.assertEqual((ed[2007]["score"], ed[2007]["away_goals"], ed[2007]["penalties"]),
                         ((4, 4), (3, 2), None))
        self.assertTrue(all(e["away_goals"] is None for year, e in ed.items() if year != 2007))
        self.assertEqual(ed[2005]["legs"], ((1, 1), (1, 1)))
        self.assertEqual(ed[2015]["penalties"], (3, 1))

    def test_modified_archive_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Hash"):
            decode_finals((ROOT / ARCHIVE).read_bytes() + b"\n")
