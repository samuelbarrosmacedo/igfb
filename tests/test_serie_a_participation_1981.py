import json
import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_1981 import (
    ARCHIVE, ROOT, _archive_lines, _crosscheck_current_prata_routes, build_review, review_lines,
)


class Participation1981Test(unittest.TestCase):
    def test_initial_and_current_prata_routes_stay_distinct(self):
        report = build_review()
        rows = {r["group_match_label"]: r for r in report["participants"]}
        self.assertEqual((report["state_roster_entries"], report["prior_prata_entries"],
                          report["current_prata_to_ouro_entries"], report["mapped_count"]), (38, 2, 4, 18))
        self.assertEqual(len(rows), 44)
        self.assertEqual({r["group_match_label"]: r["entry_group"] for r in rows.values() if r["entry_phase"] == 2},
                         {"Bahia": "F", "Náutico": "H", "Palmeiras": "J", "Uberaba": "L"})
        self.assertEqual({r["group_match_label"]: r["entry_group"] for r in rows.values()
                          if r["entry_route"] == "prior_year_taca_de_prata"}, {"Londrina": "A", "CSA": "C"})
        self.assertEqual(rows["Internacional-RS"]["club_id"], "internacional")
        self.assertEqual((rows["Bangu"]["club_id"], rows["Bangu"]["entry_group"], rows["Bangu"]["source_city"]),
                         ("bangu", "A", "Rio de Janeiro"))
        self.assertIsNone(rows["Internacional-SP"]["club_id"])
        self.assertEqual(rows["Palmeiras"]["source_location"], "São Paulo-SP")
        evidence = report["group_evidence"]
        self.assertIsNone(evidence["G"]["source_group"])
        self.assertIn("1981_03_28", evidence["G"]["derived_group_source_url"])
        self.assertEqual([sum(evidence[k]["score_fixtures"] for k in keys)
                          for keys in ("ABCD", "EFGHIJKL")], [180, 96])
        self.assertEqual(sum(len(e["literal_fixture_exceptions"]) for e in evidence.values()), 3)
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)
        self.assertTrue(all(r["approved"] is False for r in rows.values()))

    def test_rejects_source_and_roster_drift(self):
        with ZipFile(ROOT / ARCHIVE) as bundle:
            source = _archive_lines(bundle.read("br1981.bin"))
        clubs = {row["id"] for row in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        mark = next(i for i, line in enumerate(source) if line.startswith("4-Corinthians") and "5   4-14" in line)
        with self.assertRaisesRegex(ValueError, "sem cabeçalho"):
            review_lines(source[:mark + 1] + ["Group G"] + source[mark + 1:], clubs)
        for bad in (
                [line.replace("Uberaba-MG", "Uberlândia-MG") for line in source],
                [line.replace("Corinthiians", "Corinthiaans") for line in source],
                [line.replace("Londrina-PR", "Londrina-SP") for line in source]):
            self.assertNotEqual(source, bad)
            with self.assertRaises(ValueError):
                review_lines(bad, clubs)

    def test_public_export_invariance(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        build_review()
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertIs(before["ranking.json"]["publication_authorized"], False)


class SerieA1981PrataPrimaryRoutesTests(unittest.TestCase):
    def test_four_group_winners_appear_in_the_regulated_ouro_groups(self):
        r = build_review()
        source = r["documented_current_prata_routes"]
        self.assertEqual(source["regulation"]["ouro_articles_pdf_pages"], [29, 30])
        self.assertEqual(source["regulation"]["prata_article_7_pdf_page"], 37)
        self.assertEqual([(x["prata_group"], x["ouro_group"], x["club"]) for x in source["routes"]],
                         [("G", "F", "Bahia"), ("H", "H", "Náutico"),
                          ("I", "J", "Palmeiras"), ("J", "L", "Uberaba")])
        self.assertEqual(r["approved_results"], 0)
        self.assertIs(r["ranking_authorized"], False)

    def test_missing_and_swapped_groups_are_not_accepted(self):
        entries = [dict(r) for r in build_review()["participants"] if r["entry_phase"] == 2]
        with self.assertRaisesRegex(ValueError, "Ingressos da Prata"):
            _crosscheck_current_prata_routes(entries[1:])
        entries[0]["entry_group"], entries[1]["entry_group"] = entries[1]["entry_group"], entries[0]["entry_group"]
        with self.assertRaisesRegex(ValueError, "Ingressos da Prata"):
            _crosscheck_current_prata_routes(entries)
