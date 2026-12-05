import json
import unittest
from igfb_agent.observatory import ROOT, build_observatory
from igfb_agent.serie_a_runner_up_review import _read_final_table, compare_candidates


class RunnerUpEvidenceTests(unittest.TestCase):
    def test_archive_checks_are_not_homologation(self):
        review = compare_candidates()
        self.assertEqual(review["confirmed_for_review"], 54)
        self.assertEqual(review["archive_checks"],
                         {"complete_table": 19, "reviewed_archive_anchor": 6,
                          "final_archive_table": 23, "final_archive_series": 4, "pending": 3}
        )
        self.assertEqual(review["archived_for_review"], 52)
        self.assertEqual(review["institutional_only_reviews"], 2)
        self.assertEqual([r["year"] for r in review["rows"] if r["institutional_url"]], [2019, 2021]
        )
        self.assertTrue(all(r["approved"] is False for r in review["rows"]))
        self.assertEqual(review["approved_results"], 0)
        self.assertFalse(review["ranking_authorized"])
        y = next(r for r in review["rows"] if r["year"] == 1987)
        self.assertEqual((y["club_id"], y["status"]), (None, "disputed"))

    def test_intermediate_table_is_rejected(self):
        with self.assertRaises(ValueError):
            _read_final_table(["Group 1", "1.Santos  38", "2.Palmeiras  38"], 2019)

    def test_source_backed_identities_without_unreviewed_crests(self):
        catalog = build_observatory()
        ids = {c["id"]: c for c in catalog["clubs"]}
        sources = {s["id"] for s in catalog["sources"]}
        for cid in ("bangu", "bragantino", "vitoria", "portuguesa", "sao_caetano"):
            self.assertTrue(ids[cid]["identity_source_ids"])
            self.assertLessEqual(set(ids[cid]["identity_source_ids"]), sources)
            crest = ids[cid]["crest"]
            if crest is not None:
                self.assertEqual(cid, "vitoria")
                entries = json.loads((ROOT / "config/crest_sources.json").read_text())["sources"]
                reviewed = next(item for item in entries if item["club_id"] == cid)
                self.assertEqual(crest["source_url"], reviewed["source_url"])
                self.assertEqual(crest["license"], reviewed["license"])
