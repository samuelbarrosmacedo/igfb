import json
import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_1984 import ARCHIVE, ROOT, _archive_lines, build_review, review_lines


class Participation1984Test(unittest.TestCase):
    def test_only_uberlandia_enters_after_first_phase(self):
        report = build_review()
        rows = {r["group_match_label"]: r for r in report["participants"]}
        self.assertEqual((report["state_roster_entries"], report["historical_ranking_source_entries"],
                          report["current_taca_cbf_entries"], report["mapped_count"]), (38, 2, 1, 18))
        self.assertEqual(len(rows), 41)
        self.assertEqual({r["group_match_label"] for r in rows.values()
                          if r["entry_route"] == "source_historical_ranking_route"}, {"Vasco da Gama", "Grêmio"})
        self.assertEqual({r["group_match_label"]: (r["entry_phase"], r["entry_group"]) for r in rows.values()
                          if r["entry_phase"] != 1}, {"Uberlândia": (3, "Q")})
        self.assertEqual((rows["Bangu"]["club_id"], rows["Bangu"]["entry_group"],
                          rows["Bangu"]["entry_route"]), ("bangu", "B", "state_roster"))
        self.assertIsNone(rows["Uberlândia"]["club_id"])
        self.assertIsNone(rows["Santo André"]["source_city"])
        self.assertEqual(rows["Operário-MT"]["source_uf"], "MT")
        self.assertEqual(rows["Operário-MS"]["source_uf"], "MS")
        self.assertEqual({r["winner_from_archive"] for r in report["playoff_fixtures"]},
                         {"Treze", "Coritiba", "Goiás", "Joinville"})
        self.assertTrue(all(rows[r["winner_from_archive"]]["entry_phase"] == 1 for r in report["playoff_fixtures"]))
        self.assertEqual([sum(report["group_evidence"][k]["score_fixtures"] for k in keys)
                          for keys in ("ABCDEFGH", "IJKLMNO", "PQRS")], [160, 84, 48])
        exception, = report["group_evidence"]["E"]["fixture_exceptions"]
        self.assertIn("Operario-MS", exception["source_fixture"])
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)
        self.assertTrue(all(row["approved"] is False for row in rows.values()))

    def test_rejects_unreviewed_route_match_and_table_changes(self):
        with ZipFile(ROOT / ARCHIVE) as bundle:
            lines = _archive_lines(bundle.read("br1984.bin"))
        clubs = {r["id"] for r in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        for original, changed in (("Qualified to Third Phase from Taça CBF", "Qualified to Second Phase from Taça CBF"),
                                  ("Uberlândia     1-0  Fortaleza", "Uberlândia     0-0  Fortaleza"),
                                  ("* - Qualified (as best 3rd place)", ""),
                                  ("Operario-MS", "Operario-MT")):
            altered = [line.replace(original, changed) for line in lines]
            self.assertNotEqual(lines, altered)
            with self.assertRaises(ValueError):
                review_lines(altered, clubs)

    def test_public_export_invariance(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        build_review()
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertIs(before["ranking.json"]["publication_authorized"], False)
