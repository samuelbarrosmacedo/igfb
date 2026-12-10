from copy import deepcopy
import json
import unittest

from igfb_agent.serie_a_identity_review import CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW
from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_historical_identity_1988_1990 import (
    ROOT, build_overlay, build_review, review_1988, review_1989, review_1990,
)


class HistoricalIdentity1988To1990Test(unittest.TestCase):
    def setUp(self):
        self.reports = [read() for read in (review_1988, review_1989, review_1990)]
        self.catalog = {r["id"] for r in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]} - CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW

    def test_proposed_identities_are_separate_from_originals(self):
        originals = deepcopy(self.reports)
        result = build_overlay(self.reports, self.catalog)
        self.assertEqual(self.reports, originals)
        self.assertEqual(result, build_review())
        self.assertEqual(result["proposed_identity_count"], 7)
        self.assertEqual(len(result["proposals"]), 11)
        self.assertEqual([r["canonical_count"] for r in result["coverage"].values()], [20, 19, 16])
        self.assertEqual([r["proposed_count"] for r in result["coverage"].values()], [4, 3, 4])
        self.assertTrue(all(r["unproposed_count"] == 0 for r in result["coverage"].values()))
        self.assertEqual(result["proposed_occurrences"]["historical:goias"], 3)
        for r in result["proposals"]:
            self.assertIsNone(r["club_id"])
            self.assertIs(r["approved"], False)
            self.assertNotIn(r["proposed_identity_id"], self.catalog)
        ids = {r["match_name"]: r for r in result["proposals"]}
        self.assertEqual(ids["América"]["source_uf"], "RJ")
        self.assertEqual(ids["América"]["proposed_identity_id"], "historical:america_gb")
        self.assertEqual(ids["Internacional-SP"]["source_city"], "Limeira")
        self.assertEqual(ids["Internacional-SP"]["proposed_identity_id"], "historical:internacional_limeira_sp")
        self.assertNotIn("Internacional-RS", ids)

    def test_crosswalk_refuses_approximate_or_promoted_rows(self):
        for field, value in (("source_uf", "GB"), ("source_city", "Rio de Janeiro"),
                             ("source_roster", "AMÉRICA FUTEBOL CLUBE"), ("club_id", "america_gb"),
                             ("approved", True)):
            reports = deepcopy(self.reports)
            row = next(r for r in reports[0]["participants"] if r["match_name"] == "América")
            row[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                build_overlay(reports, self.catalog)
        reports = deepcopy(self.reports)
        reports[0]["archived_sha256"] = reports[1]["archived_sha256"]
        with self.assertRaisesRegex(ValueError, "arquivo"):
            build_overlay(reports, self.catalog)

    def test_export_invariance(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        build_review()
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertFalse(before["ranking.json"]["publication_authorized"])
