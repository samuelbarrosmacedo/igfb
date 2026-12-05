import json
import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_1997_1998 import ARCHIVE, ROOT, _archive_lines, build_review, review_lines


class Participation1997And1998Test(unittest.TestCase):
    def test_1997_literal_roster_and_irregular_round_blocks(self):
        r = build_review(1997)
        self.assertEqual((r["candidate_count"], r["mapped_count"], r["numeric_fixtures"]), (26, 21, 325))
        self.assertEqual((r["source_numbered_rounds"], r["dates_missing"]), (25, 205))
        self.assertEqual(r["source_block_fixture_counts_1997"][:5], [13, 12, 13, 13, 14])
        rows = {entry["match_name"]: entry for entry in r["participants"]}
        self.assertEqual((rows["América/RN"]["source_city"], rows["América/RN"]["source_uf"]), ("Natal", "RN"))
        self.assertNotIn("1987", rows["Sport"]["source_roster"])
        self.assertTrue(all(entry["raw_roster_present"] and entry["played_games"] == 25
                            and not entry["approved"] for entry in rows.values()))

    def test_1998_no_roster_and_amercas_distinct(self):
        r = build_review(1998)
        self.assertEqual((r["candidate_count"], r["mapped_count"], r["numeric_fixtures"]), (24, 19, 276))
        self.assertEqual((r["source_numbered_rounds"], r["dates_missing"]), (22, 43))
        rows = {entry["match_name"]: entry for entry in r["participants"]}
        for name in ("América/MG", "América/RN"):
            self.assertIsNone(rows[name]["club_id"])
            self.assertIsNone(rows[name]["source_uf"])
        self.assertEqual(rows["América/MG"]["played_witness"]["source_away_name"], "America/MG")
        self.assertEqual(rows["América/RN"]["played_witness"]["source_home_name"], "America/RN")
        self.assertTrue(all(not entry["raw_roster_present"] and entry["source_city"] is None
                            and entry["played_games"] == 23 for entry in rows.values()))

    def test_unqualified_america_not_valid_1998_and_stage_excluded(self):
        catalog = {r["id"] for r in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        with ZipFile(ROOT / ARCHIVE) as bundle:
            a, b = (_archive_lines(bundle.read(f"br{y}.bin")) for y in (1997, 1998))
        self.assertEqual(review_lines(a, 1997, catalog),
                         review_lines(a[:a.index("Second Stage:") + 1], 1997, catalog))
        modified = [line.replace("2-1 America/MG", "2-1 America") for line in b]
        self.assertNotEqual(b, modified)
        with self.assertRaisesRegex(ValueError, "Par fora"):
            review_lines(modified, 1998, catalog)

    def test_public_export_invariance(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        for year in (1997, 1998):
            build_review(year)
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertFalse(before["ranking.json"]["publication_authorized"])
