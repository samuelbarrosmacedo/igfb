import unittest
from igfb_agent.serie_a_placement_museum_crosscheck import verify_crosscheck, compare
from igfb_agent.serie_a_placement_1971_1993_review import verify_receipt


class MuseumPlacementCrosscheckTests(unittest.TestCase):
    def test_scope_and_conflict(self):
        r=verify_crosscheck()
        self.assertEqual(r["counts"],{"third_only_in_crfb":1,"matches_archive_order":19,
                                     "order_only_in_retrospective_sources":1,"conflict_blocked":1})
        self.assertEqual(r["approved_results"],0)
        self.assertFalse(r["ranking_authorized"])
        self.assertEqual(r["control_1998"]["role_candidates"],["santos","portuguesa"])
        self.assertTrue(r["control_1998"]["matches_accepted_rule"])

    def test_no_guessed_order_in_1975(self):
        rows={x["year"]:x for x in verify_receipt()["editions"]}
        self.assertEqual(compare(1975,("fluminense","santa_cruz"),rows[1975]),
                         "order_only_in_retrospective_sources")
        with self.assertRaises(ValueError):
            compare(1975,("fluminense","botafogo"),rows[1975])

    def test_1971_pair_stays_incomplete_and_1982_conflicts(self):
        r={x["year"]:x for x in verify_crosscheck()["editions"]}
        self.assertEqual(r[1971]["role_candidates"],["botafogo",None])
        self.assertEqual(r[1982]["status"],"conflict_blocked")
        self.assertEqual(r[1982]["role_candidates"],["atletico_mg","athletico_pr"])
