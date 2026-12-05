import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_1989 import ARCHIVE, ROOT, _archive_lines, build_review, review_lines


class Participation1989Test(unittest.TestCase):
    def test_played_evidence_separate_from_administrative_result(self):
        report = build_review()
        rows = {r["match_name"]: r for r in report["participants"]}
        self.assertEqual(report["archived_sha256"], "f89e01968e32a3283fce533af630aa9104e5e8c24ea503be74bb9174bc1cbfb8")
        self.assertEqual((len(rows), report["mapped_count"], report["numeric_fixtures"]), (22, 19, 109))
        self.assertIsNone(report["group_evidence"]["A"]["source_group"])
        self.assertIn("22436", report["group_evidence"]["A"]["derived_source_url"])
        self.assertEqual(report["group_evidence"]["B"]["source_group"], "B")
        self.assertEqual({r["match_name"] for r in rows.values() if r["played_games"] != r["source_table_games"]},
                         {"Coritiba", "Santos"})
        self.assertIn("2-1", rows["Coritiba"]["played_witness"]["source_fixture"])
        self.assertEqual(rows["Coritiba"]["played_games"], 9)
        self.assertFalse(report["administrative_context"]["treated_as_played"])
        self.assertFalse(report["later_phases_context"]["used_for_participation"])
        self.assertEqual(rows["Internacional-RS"]["club_id"], "internacional")
        self.assertIsNone(rows["Internacional-SP"]["club_id"])
        self.assertTrue(all(not r["approved"] for r in rows.values()))

    def test_no_laundering_of_added_group_heading_or_dns(self):
        with ZipFile(ROOT / ARCHIVE) as bundle:
            lines = _archive_lines(bundle.read("br1989.bin"))
        catalog = {r["club_id"] for r in build_review()["participants"] if r["club_id"]}
        table = lines.index("Tables")
        with self.assertRaisesRegex(ValueError, "sem cabeçalho"):
            review_lines(lines[:table + 1] + ["Group A"] + lines[table + 1:], catalog)
        altered = [s.replace("dns  Santos", "0-1  Santos") for s in lines]
        self.assertNotEqual(altered, lines)
        with self.assertRaisesRegex(ValueError, "administrativo"):
            review_lines(altered, catalog)

    def test_public_export_invariance(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        build_review()
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertFalse(before["ranking.json"]["publication_authorized"])
