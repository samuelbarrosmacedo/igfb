import json
import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_1993 import ARCHIVE, ROOT, STOP, _archive_lines, build_review, review_lines


class Participation1993Test(unittest.TestCase):
    def test_paired_positive_fixtures_and_four_tables(self):
        r = build_review()
        self.assertEqual(r["archived_sha256"], "9b286025828dda798b9603653f332106cf47a6ff60c4ebfbf6b79387120f1d06")
        self.assertEqual((r["candidate_count"], r["mapped_count"], r["numeric_fixtures"]), (32, 22, 224))
        self.assertEqual([v["numeric_fixtures"] for v in r["group_evidence"].values()], [56] * 4)
        self.assertEqual([v["structural_path"] for v in r["group_evidence"].values()],
                         ["direct_route", "direct_route", "playoff_route", "playoff_route"])
        self.assertIn("Recopa Sudamericana", r["group_evidence"]["A"]["dual_scope_fixture_notes"][0])
        rows = {x["match_name"]: x for x in r["participants"]}
        self.assertEqual((rows["América"]["source_uf"], rows["América"]["source_table_name"]), ("MG", "América-MG"))
        self.assertIsNone(rows["América"]["club_id"])
        self.assertTrue(all(x["played_games"] == x["source_table_games"] == 14 and not x["approved"]
                            for x in rows.values()))

    def test_duplicate_pair_and_scope_boundary(self):
        with ZipFile(ROOT / ARCHIVE) as bundle:
            lines = _archive_lines(bundle.read("br1993.bin"))
        catalog = {r["id"] for r in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        stop_at = lines.index(STOP)
        self.assertEqual(lines[stop_at - 1], "2nd Level.")
        self.assertEqual(review_lines(lines, catalog), review_lines(lines[:stop_at + 1], catalog))
        row = next(n for n, line in enumerate(lines) if line.startswith("São Paulo       3-2  Internacional"))
        bad = lines[:row] + [lines[row]] + lines[row:]
        with self.assertRaisesRegex(ValueError, "duplicada"):
            review_lines(bad, catalog)

    def test_public_export_invariance(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        build_review()
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertFalse(before["ranking.json"]["publication_authorized"])
