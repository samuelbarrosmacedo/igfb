from unittest import TestCase

from igfb_agent.serie_a_placement_2003_2011 import ROWS, build_placement_review


class Placement2003To2011Test(TestCase):
    def test_covers_exact_nine_seasons_and_18_places(self):
        review = build_placement_review()
        self.assertEqual(review["positions_documented"], 18)
        self.assertEqual([r["year"] for r in review["editions"]], list(range(2003, 2012)))
        self.assertEqual(review["approved_results"], 0)
        self.assertIs(review["ranking_authorized"], False)
        self.assertEqual(review["editions"][4]["third_club_id"], "flamengo")
        self.assertEqual(review["editions"][4]["fourth_club_id"], "fluminense")

    def test_sao_caetano_retains_points_attributed_administratively(self):
        row = ROWS[2003][1][2]
        self.assertEqual(row[0], 4)
        self.assertEqual(row[1] - (3 * row[3] + row[4]), 3)
        self.assertEqual(build_placement_review()["editions"][0]["fourth_club_id"], "sao_caetano")
