"""O lote só vincula coordenadas literais verificadas e não promove resultados."""
from copy import deepcopy
from importlib import import_module
import json
import unittest

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_historical_identity_1979_1986 import KEY_YEARS, ROOT, build_overlay, build_review


class HistoricalIdentity19791986Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reports = [import_module(f"igfb_agent.serie_a_participation_{y}").build_review() for y in KEY_YEARS]
        cls.archives = {r["year"]: r["archived_sha256"] for r in cls.reports}
        config = json.loads((ROOT / "config/observatory.json").read_text(encoding="utf-8"))
        cls.catalog = {c["id"] for c in config["clubs"]}

    def test_coverage_and_preservation(self):
        r = build_review()
        self.assertEqual(r["proposed_count"], 44)
        self.assertEqual(r["coverage"], {
            "historical:america_gb": 7, "historical:goias": 7, "historical:joinville": 6,
            "historical:nautico": 8, "historical:paysandu": 6, "historical:remo": 4, "historical:santa_cruz": 6,
        })
        self.assertEqual(len(r["rows"]), 403)
        self.assertEqual(sum(x["club_id"] is not None for x in r["rows"]),
                         sum(x["mapped_count"] for x in self.reports))
        self.assertTrue(all(p["club_id"] is None and p["approved"] is False for p in r["proposals"]))
        self.assertNotIn((1984, "historical:joinville"), {(p["year"], p["club_id_candidate"]) for p in r["proposals"]})
        self.assertNotIn((1986, "historical:joinville"), {(p["year"], p["club_id_candidate"]) for p in r["proposals"]})

    def test_rejects_fabricated_coordinates_and_approval(self):
        for field, value in (("source_location", "Recife-RN"), ("approved", True), ("club_id", "sport")):
            with self.subTest(field=field):
                reports = deepcopy(self.reports)
                row = next(r for r in reports[0]["participants"] if r.get("match_name") == "Náutico")
                row[field] = value
                with self.assertRaises(ValueError):
                    build_overlay(reports, self.archives, self.catalog)
        reports = deepcopy(self.reports)
        reports[0]["archived_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "arquivo"):
            build_overlay(reports, self.archives, self.catalog)

    def test_public_snapshot_unchanged(self):
        s = dict(commit_sha="a" * 40, generated_at="2026-12-05T12:00:00Z")
        before = build_public_data(**s)
        build_review()
        self.assertEqual(build_public_data(**s), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertIs(before["ranking.json"]["publication_authorized"], False)
        self.assertEqual(before["ranking.json"]["ranking"], [])
