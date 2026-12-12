from unittest import TestCase

from igfb_agent.serie_a_placement_2012_2014 import build_placement_review


class Placement2012To2014Test(TestCase):
    def test_archived_tables_correspond_to_the_exact_published_order(self):
        review = build_placement_review()
        self.assertEqual(review["positions_documented"], 6)
        self.assertEqual(review["approved_results"], 0)
        self.assertIs(review["ranking_authorized"], False)
        self.assertEqual([(r["year"], r["third_club_id"], r["fourth_club_id"]) for r in review["editions"]],
                         [(2012, "gremio", "sao_paulo"), (2013, "athletico_pr", "botafogo"),
                          (2014, "internacional", "corinthians")])
        self.assertTrue(all(r["administrative_difference"] is None for r in review["editions"]))
