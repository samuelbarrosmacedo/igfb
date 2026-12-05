import json
import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_1975_1976 import ARCHIVE, ROOT, _archive_lines, build_review, review_edition


class Participation1975And1976Test(unittest.TestCase):
    def test_roster_games_table_and_archived_bytes(self):
        report = build_review()
        first, second = report["editions"]
        self.assertEqual(report["participation_candidates"], 96)
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)
        self.assertEqual(first["first_phase_group_counts"], dict(A=10, B=10, C=11, D=11))
        self.assertEqual(second["first_phase_group_counts"], dict.fromkeys("ABCDEF", 9))
        self.assertEqual([first["source_roster_count"], second["source_roster_count"]], [42, 56])
        self.assertEqual([first["participant_count"], second["participant_count"]], [42, 54])
        self.assertEqual([first["mapped_count"], second["mapped_count"]], [21, 21])
        self.assertEqual(first["first_phase_score_line_counts"], [100, 121])
        self.assertEqual(second["first_phase_score_line_counts"], [36] * 6)
        self.assertEqual({r["game_label"] for r in second["ignored_roster_duplicates"]}, {"Atlético-PR", "Londrina"})
        rows = {r["game_label"]: r for r in second["participants"]}
        self.assertEqual(rows["Atlético-PR"]["source_group"], "B")
        self.assertEqual(rows["Londrina"]["source_group"], "B")
        self.assertEqual(rows["Flamengo-RJ"]["club_id"], "flamengo")
        self.assertIsNone(rows["Flamengo-PI"]["club_id"])
        self.assertEqual(rows["São Paulo"]["source_name"], "São Paulo FC")
        self.assertEqual(rows["Botafogo-RJ"]["club_id"], "botafogo")
        self.assertIsNone(rows["Botafogo-SP"]["club_id"])
        self.assertIsNone(rows["Botafogo-PB"]["club_id"])
        self.assertEqual(rows["Fluminense-RJ"]["club_id"], "fluminense")
        self.assertIsNone(rows["Fluminense-BA"]["club_id"])
        self.assertTrue(all(rows[label]["source_uf"] == "ES" and rows[label]["club_id"] is None
                            for label in ("Rio Branco", "Desportiva")))
        self.assertEqual((rows["Remo"]["source_uf"], rows["Remo"]["identity_context_uf"]), ("SP", "PA"))
        self.assertEqual(rows["Operário"]["source_location"], "Campo Grande-MT")

    def test_rejects_changed_roster_and_joined_line(self):
        with ZipFile(ROOT / ARCHIVE) as source:
            lines = _archive_lines(source.read("br1976.bin"))
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        changed = [line.replace("EC Flamengo (Teresina-PI)", "EC Flamengo (Teresina-RJ)") for line in lines]
        with self.assertRaisesRegex(ValueError, "alias exato"):
            review_edition(changed, 1976, clubs)
        changed = [line.replace("[Zé Carlos; Gilva]Flamengo-RJ", "[Gilva]Flamengo-RJ") for line in lines]
        with self.assertRaisesRegex(ValueError, "Nota de gol"):
            review_edition(changed, 1976, clubs)

    def test_public_invariance(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        build_review()
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertIs(before["ranking.json"]["publication_authorized"], False)
