import json
import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_2001_2002 import ARCHIVE, ROOT, _archive_lines, build_review, review_lines


class Participation2001And2002Test(unittest.TestCase):
    def test_2001_full_pairs_and_botafogos_distinct(self):
        report = build_review(2001)
        self.assertEqual((report["candidate_count"], report["mapped_count"], report["numeric_fixtures"]), (28, 21, 378))
        self.assertEqual(report["source_numbered_blocks"], 27)
        self.assertEqual(report["source_block_fixture_counts"][8], 16)
        rows = {row["match_name"]: row for row in report["participants"]}
        self.assertEqual((rows["Botafogo-RJ"]["club_id"], rows["Botafogo-RJ"]["source_uf"]), ("botafogo", "RJ"))
        self.assertEqual((rows["Botafogo-SP"]["club_id"], rows["Botafogo-SP"]["source_city"]), (None, "Ribeirão Preto"))
        self.assertEqual(rows["Sport"]["source_table_name"], "Sport Recife")
        self.assertEqual(rows["América-MG"]["played_witness"]["source_away_name"], "América")
        self.assertTrue(all(row["played_games"] == 27 and not row["approved"] for row in rows.values()))

    def test_2002_twenty_nine_blocks_are_not_club_game_count(self):
        report = build_review(2002)
        self.assertEqual((report["candidate_count"], report["mapped_count"], report["numeric_fixtures"]), (26, 20, 325))
        self.assertEqual(report["source_numbered_blocks"], 29)
        rows = {row["match_name"]: row for row in report["participants"]}
        self.assertEqual(rows["Botafogo-RJ"]["source_table_name"], "Botafogo")
        self.assertNotIn("Botafogo-SP", rows)
        self.assertEqual((rows["Santos"]["source_city"], rows["Santos"]["source_uf"]), (None, "SP"))
        self.assertEqual(rows["Figueirense"]["played_witness"]["source_date"], "Aug 10")
        self.assertTrue(all(row["played_games"] == 25 and not row["approved"] for row in rows.values()))

    def test_quarterfinals_excluded_and_missing_or_duplicate_pairs_rejected(self):
        catalog = {r["id"] for r in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        with ZipFile(ROOT / ARCHIVE) as bundle:
            for year in (2001, 2002):
                lines = _archive_lines(bundle.read(f"br{year}.bin"))
                stop = next(i for i, line in enumerate(lines) if line.startswith("Quarterfinals"))
                self.assertEqual(review_lines(lines, year, catalog), review_lines(lines[:stop + 1], year, catalog))
                at = lines.index("Round 1") + 2
                game = lines[at]
                with self.assertRaisesRegex(ValueError, "repetida"):
                    review_lines(lines[:at] + [game] + lines[at:], year, catalog)
                with self.assertRaisesRegex(ValueError, "pares numéricos"):
                    review_lines(lines[:at] + lines[at + 1:], year, catalog)

    def test_public_export_invariance(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        for year in (2001, 2002):
            build_review(year)
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertFalse(before["ranking.json"]["publication_authorized"])
