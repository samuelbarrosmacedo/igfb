import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_1987_context import (
    ARCHIVE, ROOT, _archive_lines, build_review, review_lines,
)


class Participation1987ContextTest(unittest.TestCase):
    def test_separate_modules_played_not_announced(self):
        review = build_review()
        self.assertEqual(review["archived_sha256"],
                         "a1bbad713334ab18fcc3490f63419af0497dcb812595134faab7aaa86f86374c")
        self.assertNotIn("participants", review)
        self.assertFalse(review["included_in_standard_participation"])
        self.assertFalse(review["ranking_authorized"])
        self.assertEqual(review["approved_results"], 0)
        self.assertEqual(review["excluded_modules"], ["azul", "branco"])
        green, yellow = (review["modules"][k] for k in ("verde", "amarelo"))
        self.assertEqual([(r["played_club_count"], r["numeric_fixtures"]) for r in (green, yellow)],
                         [(16, 64), (15, 56)])
        self.assertEqual(yellow["source_table_groups"], {"A": 8, "B": 7})
        self.assertEqual(yellow["invited_not_played"][0]["source_name"], "América-RJ")
        self.assertEqual(yellow["invited_not_played"][0]["source_wo_count"], 8)
        for module, uf in ((green, "RS"), (yellow, "SP")):
            entries = {r["match_name"]: r for r in module["played_clubs"]}
            self.assertEqual(entries["Internacional"]["source_uf"], uf)
            self.assertNotIn("América-RJ", entries)
            self.assertTrue(all(not row["approved"] and row["played_fixture_count"] == row["source_table_games"]
                                for row in entries.values()))
        self.assertIn("Sport", {r["match_name"] for r in yellow["played_clubs"]})

    def test_homonym_and_wo_are_not_played_shortcuts(self):
        with ZipFile(ROOT / ARCHIVE) as bundle:
            lines = _archive_lines(bundle.read("br1987.bin"))
        for raw, replacement in (
            ("(Limeira-SP)", "(Porto Alegre-RS)"),
            ("0-WO América-RJ", "0-1 América-RJ"),
        ):
            rewritten = [line.replace(raw, replacement) for line in lines]
            self.assertNotEqual(rewritten, lines)
            with self.assertRaises(ValueError):
                review_lines(rewritten)

    def test_public_export_invariance(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        build_review()
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertFalse(before["ranking.json"]["publication_authorized"])
