import unittest
from igfb_agent.observatory import build_observatory
from igfb_agent.serie_a_runner_up_review import compare_candidates


class RunnerUpEvidenceTests(unittest.TestCase):
    def test_archive_checks_are_not_homologation(self):
        review = compare_candidates()
        self.assertEqual(review["confirmed_for_review"], 25)
        self.assertEqual(review["archive_checks"],
                         {"complete_table": 19, "reviewed_archive_anchor": 6, "pending": 30})
        self.assertTrue(all(r["approved"] is False for r in review["rows"]))
        self.assertEqual(review["approved_results"], 0)
        self.assertFalse(review["ranking_authorized"])
        y = next(r for r in review["rows"] if r["year"] == 1987)
        self.assertEqual((y["club_id"], y["status"]), (None, "disputed"))

    def test_source_backed_identities_without_unreviewed_crests(self):
        catalog = build_observatory()
        ids = {c["id"]: c for c in catalog["clubs"]}
        sources = {s["id"] for s in catalog["sources"]}
        for cid in ("bangu", "bragantino", "vitoria", "portuguesa", "sao_caetano"):
            self.assertTrue(ids[cid]["identity_source_ids"])
            self.assertLessEqual(set(ids[cid]["identity_source_ids"]), sources)
            self.assertIsNone(ids[cid]["crest"])
