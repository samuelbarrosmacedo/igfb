from unittest import TestCase
from unittest.mock import patch

from igfb_agent.recopa_finals_documentary import ROWS, build_recopa_finals


class RecopaDocumentaryTests(TestCase):
    def test_edition_distinct_from_archive_cycle(self):
        rows = build_recopa_finals()["editions"]
        self.assertEqual([e["year"] for e in rows], list(range(2003, 2026)))
        self.assertEqual([e["rsssf_label"] for e in rows], list(range(2002, 2025)))
        self.assertEqual(rows[-1]["champion"], "Racing Club")

    def test_shootouts_not_added_to_match_scores(self):
        rows = {e["year"]: e for e in build_recopa_finals()["editions"]}
        self.assertEqual((rows[2021]["aggregate"], rows[2021]["penalties"]), ((3, 3), (4, 3)))
        self.assertEqual((rows[2023]["aggregate"], rows[2023]["penalties"]), ((1, 1), (5, 4)))
        self.assertEqual(rows[2024]["aggregate"], (2, 1))
        self.assertEqual((rows[2018]["aggregate"], rows[2018]["penalties"]), ((1, 1), (5, 4)))

    def test_only_eighteen_brazilian_entries_and_no_public_approval(self):
        d = build_recopa_finals()
        self.assertEqual({(r["year"], r["club_id"], r["placing"]) for r in d["brazilian_results"]}, {
            (2006, "sao_paulo", "runner_up"), (2007, "internacional", "champion"),
            (2009, "internacional", "runner_up"), (2011, "internacional", "champion"),
            (2012, "santos", "champion"), (2013, "corinthians", "champion"),
            (2013, "sao_paulo", "runner_up"), (2014, "atletico_mg", "champion"),
            (2017, "chapecoense", "runner_up"), (2018, "gremio", "champion"),
            (2019, "athletico_pr", "runner_up"), (2020, "flamengo", "champion"),
            (2021, "palmeiras", "runner_up"), (2022, "palmeiras", "champion"),
            (2022, "athletico_pr", "runner_up"), (2023, "flamengo", "runner_up"),
            (2024, "fluminense", "champion"), (2025, "botafogo", "runner_up"),
        })
        self.assertEqual(d["approved_results"], 0)
        self.assertIs(d["ranking_authorized"], False)

    def test_mismatched_shootout_rejected(self):
        bad = ROWS[0][:7] + ((3, 4), ROWS[0][8])
        with patch("igfb_agent.recopa_finals_documentary.ROWS", (bad, *ROWS[1:])):
            with self.assertRaises(ValueError):
                build_recopa_finals()

    def test_single_match_final_with_and_without_penalties(self):
        rows = {e["year"]: e for e in build_recopa_finals()["editions"]}
        self.assertIsNone(rows[2003]["return_leg"])
        self.assertIsNone(rows[2004]["return_leg"])
        self.assertEqual((rows[2003]["aggregate"], rows[2003]["penalties"]), ((2, 0), None))
        self.assertEqual((rows[2004]["aggregate"], rows[2004]["penalties"]), ((1, 1), (4, 2)))
