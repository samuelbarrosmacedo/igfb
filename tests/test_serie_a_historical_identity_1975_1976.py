import unittest

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_historical_identity_1975_1976 import _overlay, build_review
from igfb_agent.serie_a_historical_identity_completion import build_review as prior_review
from igfb_agent.serie_a_participation_1975_1976 import build_review as participation_review


class HistoricalIdentity1975And1976Test(unittest.TestCase):
    def test_continuity_is_exact_and_candidate_only(self):
        report = build_review()
        self.assertEqual((report["canonical_count"], report["base_null_count"],
                          report["proposed_count"], report["remaining_unproposed_count"]), (42, 54, 10, 44))
        self.assertEqual(report["proposed_by_year"], {1975: 5, 1976: 5})
        expected = {1975: {"america_mg", "nacional_am", "remo", "nautico", "santa_cruz"},
                    1976: {"america_mg", "nacional_am", "abc_rn", "nautico", "santa_cruz"}}
        for year, ids in expected.items():
            candidates = [r for r in report["rows"] if r["year"] == year and r["club_id_candidate"]]
            self.assertEqual({r["club_id_candidate"] for r in candidates}, ids)
            self.assertTrue(all(r["club_id"] is None and r["approved"] is False for r in candidates))
            self.assertTrue(all(h["identity_evidence_url"].startswith("https://")
                                for r in candidates for h in r["identity_precedents"]))
        rows = {(r["year"], r["game_label"]): r for r in report["rows"]}
        self.assertIsNone(rows[1976, "Remo"]["club_id_candidate"])
        self.assertIsNone(rows[1975, "América-RJ"]["club_id_candidate"])
        self.assertIsNone(rows[1976, "Flamengo-PI"]["club_id_candidate"])

    def test_refuses_ambiguity_and_does_not_change_exports(self):
        prior = prior_review()
        a = next(r for r in prior["rows"] if r["club_id_candidate"] == "america_mg")
        prior["rows"].append({**a, "club_id_candidate": "unrelated"})
        with self.assertRaisesRegex(ValueError, "conflitantes"):
            _overlay(prior, participation_review())
        opts = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**opts)
        build_review()
        self.assertEqual(build_public_data(**opts), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertIs(before["ranking.json"]["publication_authorized"], False)
