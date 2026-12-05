import json
import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_1995_1996 import ARCHIVE, ROOT, _archive_lines, build_review, review_lines


class Participation1995And1996Test(unittest.TestCase):
    def test_1995_table_and_fixtures_without_roster(self):
        r = build_review(1995)
        self.assertEqual((r["candidate_count"], r["mapped_count"], r["numeric_fixtures"]), (24, 19, 132))
        self.assertEqual([x["numeric_fixtures"] for x in r["phase_evidence"].values()], [66, 66])
        rows = {x["match_name"]: x for x in r["participants"]}
        self.assertEqual(rows["Sport"]["source_table_name"], "Sport Recife")
        self.assertEqual(rows["Atlético-MG"]["club_id"], "atletico_mg")
        self.assertTrue(all(not x["raw_roster_present"] and x["source_city"] is None
                            and x["source_uf"] is None and x["played_games"] == 11 for x in rows.values()))

    def test_1996_two_column_roster_and_null_dates(self):
        r = build_review(1996)
        self.assertEqual((r["candidate_count"], r["mapped_count"], r["numeric_fixtures"]), (24, 21, 276))
        self.assertEqual(r["phase_evidence"]["first_phase"]["dates_missing"], 195)
        rows = {x["match_name"]: x for x in r["participants"]}
        self.assertEqual((rows["Santos"]["source_city"], rows["Santos"]["source_uf"]), (None, "SP"))
        dated = rows["Paraná"]["played_witness"]
        self.assertEqual((dated["source_date"], dated["source_round_heading"]), ("Aug 11", "Round 1"))
        self.assertIsNone(rows["Bahia"]["played_witness"]["source_date"])
        self.assertTrue(all(x["raw_roster_present"] and x["played_games"] == 23 and not x["approved"]
                            for x in rows.values()))

    def test_later_scope_excluded_and_duplicate_refused(self):
        catalog = {r["id"] for r in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        with ZipFile(ROOT / ARCHIVE) as bundle:
            a, b = (_archive_lines(bundle.read(f"br{year}.bin")) for year in (1995, 1996))
        stop = a.index("Second Stage")
        self.assertEqual(review_lines(a, 1995, catalog), review_lines(a[:stop + 1], 1995, catalog))
        marker = b.index("Round 1")
        with self.assertRaisesRegex(ValueError, "repetido"):
            review_lines(b[:marker + 1] + [b[marker + 1]] + b[marker + 1:], 1996, catalog)

    def test_public_export_invariance(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        for year in (1995, 1996):
            build_review(year)
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertFalse(before["ranking.json"]["publication_authorized"])
