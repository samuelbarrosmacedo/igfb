from collections import Counter
from copy import deepcopy
import json
import unittest

from igfb_agent.serie_a_identity_review import CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW
from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_historical_identity_2001_2002 import ROOT, build_overlay, build_review, participation_review


class HistoricalIdentity2001And2002Test(unittest.TestCase):
    def setUp(self):
        self.reports = [participation_review(year) for year in (2001, 2002)]
        self.catalog = {r["id"] for r in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]} - CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW

    def test_separate_proposals_and_canonical_rows(self):
        before = deepcopy(self.reports)
        report = build_overlay(self.reports, self.catalog)
        self.assertEqual(self.reports, before)
        self.assertEqual(report, build_review())
        self.assertEqual(Counter(r["year"] for r in report["rows"] if r["club_id"]), {2001: 21, 2002: 20})
        self.assertEqual(Counter(r["year"] for r in report["proposals"]), {2001: 7, 2002: 6})
        self.assertEqual((len(report["rows"]), report["proposed_count"], len(report["coverage"])), (54, 13, 9))
        proposals = {r["source_label"]: r for r in report["proposals"]}
        self.assertNotIn("Botafogo-RJ", proposals)
        self.assertEqual(proposals["Botafogo-SP"]["source_city"], "Ribeirão Preto")
        self.assertEqual(proposals["Botafogo-SP"]["club_id_candidate"], "historical:botafogo_sp")
        self.assertEqual(proposals["Figueirense"]["source_city"], "Florianópolis")
        self.assertTrue(all(r["club_id"] is None and r["approved"] is False for r in proposals.values()))

    def test_refuses_changed_exact_documentary_key_or_approval(self):
        for field, bad in (("source_city", "Rio de Janeiro"), ("source_uf", "RJ"),
                           ("source_roster", "Botafogo FR (Rio de Janeiro-RJ)"),
                           ("played_witness", {"source_fixture": "Botafogo  2-2  São Paulo"}),
                           ("approved", True), ("club_id", "botafogo")):
            reports = deepcopy(self.reports)
            row = next(r for r in reports[0]["participants"] if r["match_name"] == "Botafogo-SP")
            row[field] = bad
            with self.subTest(field=field), self.assertRaises(ValueError):
                build_overlay(reports, self.catalog)
        reports = deepcopy(self.reports)
        reports[0]["archived_sha256"] = reports[1]["archived_sha256"]
        with self.assertRaisesRegex(ValueError, "Arquivo"):
            build_overlay(reports, self.catalog)

    def test_public_export_invariance(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        build_review()
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertFalse(before["ranking.json"]["publication_authorized"])
