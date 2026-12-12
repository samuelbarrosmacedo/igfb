from unittest import TestCase

from igfb_agent.serie_a_historical_placement_1997_1999 import build_review


class HistoricalPlacement1997To1999Test(TestCase):
    def test_group_and_qualification_phase_are_not_title_places(self):
        r = build_review()
        self.assertEqual(r["approved_results"], 0)
        self.assertIs(r["ranking_authorized"], False)
        a, b, c = r["editions"]
        self.assertEqual(a["second_in_group"], ["flamengo", "santos"])
        self.assertEqual(b["eliminated"], ["portuguesa", "santos"])
        self.assertTrue(c["separate_libertadores_qualifier"])
        self.assertEqual(c["eliminated"], ["sao_paulo", "vitoria"])
        self.assertTrue(all(x["third_documented"] is None and x["fourth_documented"] is None
                            for x in r["editions"]))
