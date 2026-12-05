import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from igfb_agent.serie_a_participation_1971_1972 import (
    ARCHIVE, ROOT, _archive_lines, _opening_games, _roster, build_review,
)


class HistoricalParticipationPilotTests(unittest.TestCase):
    def test_roster_fixture_and_qualification_coverage(self):
        report = build_review()
        self.assertEqual(report["participation_candidates"], 46)
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)
        observed = [(e["year"], e["participant_count"], e["opening_game_count"], e["mapped_count"])
                    for e in report["editions"]]
        self.assertEqual(observed, [(1971, 20, 10, 17), (1972, 26, 13, 17)])
        for edition in report["editions"]:
            clubs = {row["match_name"]: row for row in edition["participants"]}
            self.assertEqual(clubs["América-MG"]["source_uf"], "MG")
            self.assertEqual(clubs["América-GB"]["source_uf"], "GB")
            for alias in ("América-MG", "América-GB"):
                self.assertIsNone(clubs[alias]["club_id"])
                self.assertTrue(clubs[alias]["source_name"].startswith("América FC"))
            self.assertFalse(any("América-RN" in label for label in clubs))
            self.assertEqual(clubs["Flamengo"]["club_id"], "flamengo")
            self.assertTrue(all(row["approved"] is False for row in clubs.values()))
        self.assertEqual(report["editions"][1]["opening_games"][-1], {
            "date_label": "Nov 21", "home": "Internacional", "away": "Portuguesa",
            "home_goals": 5, "away_goals": 1,
        })

    def test_integrity_guard_rejects_unverified_bytes(self):
        data = json.loads((ROOT / "config/evidence_inventory.json").read_text())
        target = next(row for row in data["evidence"] if row["evidence_id"] == "rsssf-a-1971")
        target["sha256"] = "0" * 64
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "inventory.json"
            path.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "SHA-256 divergente"):
                build_review(inventory_path=path)

    def test_wrong_uf_and_wrong_fixture_cannot_pass(self):
        with ZipFile(ROOT / ARCHIVE) as archive:
            lines = _archive_lines(archive.read("br1972.bin"))
        corrupted_roster = [line.replace("América FC (Belo Horizonte-MG)", "América FC (Natal-RN)") for line in lines]
        with self.assertRaisesRegex(ValueError, "correspondência exata"):
            _roster(corrupted_roster, 1972)
        roster, phase = _roster(lines, 1972)
        corrupted_games = [line.replace("1-1  América-GB", "1-1  América-MG", 1) for line in lines]
        with self.assertRaisesRegex(ValueError, "desconhecida ou repetida"):
            _opening_games(corrupted_games, 1972, phase, roster)
