import unittest

from igfb_agent.copa_do_brasil_historical_final_review import build_review
from igfb_agent.copa_do_brasil_historical_identity_overlay import build_overlay
from igfb_agent.copa_do_brasil_historical_result_overlay import load_overlay, reconcile, summarize_internal_coverage


class TestHistoricalResultOverlay(unittest.TestCase):
    def test_coverage_never_promotes_results(self):
        self.assertEqual(summarize_internal_coverage(), {
            "validated_internal_finals": 37, "validated_internal_results": 74,
            "finals_with_catalog_ids": 31, "finals_with_internal_identity": 6,
            "ranking_authorized": False,
        })
        rows = load_overlay()
        self.assertEqual(len(rows), 12)
        self.assertEqual(sum(r["catalog_club_id"] is None for r in rows), 6)
        self.assertTrue(all(r["ranking_authorized"] is False for r in rows))
        self.assertEqual({r["decided_by"] for r in rows if r["year"] == 1991}, {"away_goals"})
        self.assertEqual(sum(r["source_disagreement"] is not None for r in rows), 2)

    def test_rejects_wrong_2002_return_score(self):
        editions = build_review()["editions"]
        editions[2]["final"]["legs"][1]["score_home_away"] = [1, 2]
        with self.assertRaisesRegex(ValueError, "Placares históricos"):
            reconcile(editions, build_overlay()["resolved_identities"])

    def test_rejects_promoted_or_missing_id(self):
        editions = build_review()["editions"]
        ids = build_overlay()["resolved_identities"]
        with self.assertRaises(ValueError):
            reconcile(editions, ids[:-1])
        ids[0]["catalog_club_id"] = "goias"
        with self.assertRaises(ValueError):
            reconcile(editions, ids)
