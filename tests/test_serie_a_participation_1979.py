import json
import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_1979 import ARCHIVE, ROOT, _archive_lines, build_review, review_lines


class Participation1979Test(unittest.TestCase):
    def test_positive_entries_separate_from_withdrawals(self):
        report = build_review()
        self.assertEqual(report["positive_entries_by_phase"], {1: 80, 2: 12, 3: 2})
        self.assertEqual(report["mapped_count"], 18)
        self.assertEqual(len(report["participants"]), 94)
        entries = {row["match_name"]: row for row in report["participants"]}
        withdrawn = {row["club_id"]: row for row in report["withdrawn_before_playing"]}
        self.assertEqual(set(withdrawn), {"corinthians", "portuguesa", "santos", "sao_paulo"})
        self.assertFalse(set(withdrawn) & {r["club_id"] for r in entries.values()})
        self.assertTrue(all(r["approved"] is False and r["counts_as_participation"] is False
                            and r["institutional_1979_source_url"] for r in withdrawn.values()))
        self.assertEqual({name for name, row in entries.items() if row.get("advanced_as_replacement")},
                         {"São Paulo-RS", "Botafogo-PB", "Náutico", "ABC"})
        self.assertEqual({name for name, row in entries.items() if row["entry_phase"] == 3},
                         {"Guarani", "Palmeiras"})
        self.assertEqual(entries["Atlético-MG"]["entry_phase"], 1)
        self.assertIsNone(entries["São Paulo-RS"]["club_id"])
        self.assertEqual([entries[name]["source_location"] for name in
                          ("Operário-MS", "Operário-MT", "Operário-PR")],
                         ["Campo Grande-MS", "Várzea Grande-MT", "Ponta Grossa-PR"])
        correction, = report["documented_fixture_corrections"]
        self.assertEqual((correction["source_away"], correction["derived_away"]), ("Goiás", "Goytacaz"))
        self.assertEqual([sum(report["groups"][key]["numeric_score_fixtures"] for key in letters)
                          for letters in ("ABCDEFGH", "IJKLMNO", "PQRS")], [358, 194, 22])
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)

    def test_rejects_unreviewed_source_drift(self):
        with ZipFile(ROOT / ARCHIVE) as source:
            lines = _archive_lines(source.read("br1979.bin"))
        clubs = {r["id"] for r in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        variants = [
            [line.replace("these four teams refused", "these three teams refused") for line in lines],
            [line.replace(" n/p  Guará", " 0-0  Guará") for line in lines],
            [line.replace("São Paulo-RS      1-0  Goiás", "São Paulo-RS      1-0  Goiânia") for line in lines],
        ]
        for variant in variants:
            self.assertNotEqual(variant, lines)
            with self.assertRaises(ValueError):
                review_lines(variant, clubs)

    def test_public_export_is_unchanged(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        build_review()
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertIs(before["ranking.json"]["publication_authorized"], False)
