from unittest import TestCase
from igfb_agent.serie_a_historical_placement_1994_1996 import build_review


class HistoricalPlacement1994To1996Test(TestCase):
    def test_preserves_archive_order_without_assigning_places(self):
        report = build_review()
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)
        self.assertEqual([x["archival_order_only"] for x in report["editions"]],
                         [("guarani", "atletico_mg"), ("cruzeiro", "fluminense"), ("atletico_mg", "goias")])
        self.assertTrue(all(x["third_documented"] is None and x["fourth_documented"] is None
                            for x in report["editions"]))
