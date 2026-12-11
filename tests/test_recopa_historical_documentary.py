from unittest import TestCase

from igfb_agent.recopa_historical_documentary import build_historical_recopa


class HistoricalRecopaTests(TestCase):
    def test_olimpia_award_creates_no_played_final_or_runner_up(self):
        d = build_historical_recopa()
        self.assertEqual(len(d["played_editions"]), 9)
        a = d["awarded_edition"]
        self.assertEqual((a["afa_label"], a["rsssf_label"], a["champion"]), (1991, 1990, "Olimpia"))
        self.assertIsNone(a["runner_up"])
        self.assertIsNone(a["aggregate"])
        self.assertIsNone(a["played_year"])
        self.assertEqual(a["legs"], ())
        self.assertEqual(d["approved_results"], 0)
        self.assertIs(d["ranking_authorized"], False)

    def test_delayed_cruzeiro_final_has_three_distinct_year_fields(self):
        r = next(e for e in build_historical_recopa()["played_editions"] if e["champion"] == "Cruzeiro")
        self.assertEqual((r["afa_label"], r["rsssf_label"], r["played_year"]), (1998, 1997, 1999))
        self.assertEqual(r["aggregate"], (5, 0))

    def test_1993_continental_tie_break_kept_separate(self):
        r = next(e for e in build_historical_recopa()["played_editions"] if e["afa_label"] == 1993)
        self.assertEqual((r["aggregate"], r["penalties"]), ((0, 0), (4, 2)))
