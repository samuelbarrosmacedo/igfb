"""Provas de cobertura e de separação entre pesquisa e catálogo."""
from copy import deepcopy
import json
import unittest

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_identity_review import CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW
from igfb_agent.serie_a_historical_identity_1991_1996 import (
    ROOT, build_overlay, build_review, review_91_92, review_93, review_94, review_95_96,
)


class HistoricalIdentity19911996Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config = json.loads((ROOT / "config/observatory.json").read_text(encoding="utf-8"))
        cls.catalog = {c["id"] for c in config["clubs"]} - CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW
        cls.reports = [review_91_92(y) for y in (1991, 1992)] + [
            review_93(), review_94(), review_95_96(1995), review_95_96(1996),
        ]
        cls.archives = {r["year"]: r["archived_sha256"] for r in cls.reports}

    def test_counts_and_exclusions(self):
        report = build_review()
        self.assertEqual((len(report["rows"]), report["proposed_count"], len(report["coverage"])), (144, 29, 10))
        self.assertEqual(sum(x["club_id"] is not None for x in report["rows"]), 115)
        self.assertEqual({x["year"] for x in report["rows"]}, set(range(1991, 1997)))
        self.assertTrue(all(p["club_id"] is None and p["approved"] is False for p in report["proposals"]))
        desportiva, = [p for p in report["proposals"] if p["source_label"] == "Desportiva"]
        self.assertEqual((desportiva["year"], desportiva["source_city"], desportiva["source_group"]), (1993, "Vitória", "D"))
        self.assertTrue(desportiva["identity_fixture_url"].endswith("1993_09_03.pdf#page=16"))
        rows_95 = [p for p in report["proposals"] if p["year"] == 1995]
        self.assertEqual(len(rows_95), 5)
        self.assertTrue(all(p["source_city"] is None and p["source_uf"] is None and p["source_roster"] is None
                            and p["raw_roster_present"] is False for p in rows_95))
        p = next(r for r in report["proposals"] if r["year"] == 1994 and r["source_label"] == "Criciúma")
        self.assertEqual(p["source_roster"], "CRICIÚMA Esporte Clube (SC)")

    def test_no_rio_alias_or_forced_canonical_id(self):
        for key, replacement in (("source_table_name", "América-RJ"), ("club_id", "corinthians"),
                                 ("approved", True), ("source_roster", "AMÉRICA Futebol Clube (Natal-RN)")):
            with self.subTest(key=key):
                reports = deepcopy(self.reports)
                row = next(r for r in reports[2]["participants"] if r.get("source_table_name") == "América-MG")
                row[key] = replacement
                with self.assertRaises(ValueError):
                    build_overlay(reports, self.archives, self.catalog)

    def test_public_snapshot_does_not_read_overlay(self):
        keys = {"commit_sha": "a" * 40, "generated_at": "2026-12-05T12:30:00Z"}
        before = build_public_data(**keys)
        report = build_review()
        self.assertEqual(build_public_data(**keys), before)
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])

    def test_1993_literal_city_and_1995_absent_roster_are_fail_closed(self):
        for year, label, field, value in ((1993, "Desportiva", "source_city", "Cariacica"),
                                         (1995, "Criciúma", "source_group", "A"),
                                         (1995, "Paysandu", "raw_roster_present", True),
                                         (1995, "Paraná", "source_city", "Curitiba")):
            reports = deepcopy(self.reports)
            r = next(i for i in reports if i["year"] == year)
            next(p for p in r["participants"] if p["match_name"] == label)[field] = value
            with self.assertRaises(ValueError):
                build_overlay(reports, self.archives, self.catalog)
