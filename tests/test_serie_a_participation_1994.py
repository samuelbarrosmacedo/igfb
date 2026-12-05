"""Regressões de escopo, partidas e catálogo da Série A de 1994."""
import json
import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_1971_1972 import _archive_lines
from igfb_agent.serie_a_participation_1994 import ARCHIVE, ROOT, build_review, review_lines


class Participation1994Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = json.loads((ROOT / "config/observatory.json").read_text(encoding="utf-8"))
        cls.catalog = {c["id"] for c in data["clubs"]}
        with ZipFile(ROOT / ARCHIVE) as z:
            cls.lines = _archive_lines(z.read("br1994.bin"))

    def test_first_phase_games_and_clubs(self):
        report = build_review()
        self.assertEqual((report["candidate_count"], report["mapped_count"], report["numeric_fixtures"]),
                         (24, 18, 120))
        self.assertEqual(report["groups"], {g: {"participants": 6, "numeric_fixtures": 30, "rounds": 10}
                                            for g in "ABCD"})
        for row in report["participants"]:
            self.assertFalse(row["approved"])
            self.assertEqual(row["source_table_games"], 10)
            self.assertEqual(row["numeric_fixtures"], 10)
            self.assertIn(row["match_name"], (row["played_witness"]["home"], row["played_witness"]["away"]))
        self.assertEqual({r["match_name"] for r in report["participants"] if r["club_id"] is None},
                         {"Paysandu", "Remo", "Náutico", "Paraná", "Criciúma", "União São João"})

    def test_played_pairs_have_direction_and_round_membership(self):
        start = next(i for i, s in enumerate(self.lines) if s.startswith("Criciúma        1-1"))
        for replacement in ("Corinthians        1-1  Criciúma", "Criciúma        1-1  Flamengo",
                            "Criciúma        awd  Corinthians"):
            with self.subTest(replacement=replacement):
                lines = list(self.lines)
                lines[start] = replacement
                with self.assertRaises(ValueError):
                    review_lines(lines, self.catalog)

    def test_subsequent_phases_excluded_and_uf_only_preserved(self):
        report = review_lines(self.lines, self.catalog)
        boundary = self.lines.index("Second Phase")
        self.assertEqual(review_lines(self.lines[:boundary+1] + ["Time Falso 3-1 Outro time"], self.catalog),
                         report)
        row = next(r for r in report["participants"] if r["match_name"] == "Criciúma")
        self.assertEqual((row["source_roster"], row["source_uf"]), ("CRICIÚMA Esporte Clube (SC)", "SC"))
        lines = list(self.lines)
        index = lines.index(row["source_roster"])
        lines[index] = "CRICIÚMA Esporte Clube (Criciúma-SC)"
        with self.assertRaisesRegex(ValueError, "literal"):
            review_lines(lines, self.catalog)

    def test_public_export_stays_conservative(self):
        report = build_review()
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)
        data = build_public_data()
        self.assertEqual(data["manifest.json"]["approved_results"], 54)
        self.assertEqual(len(data["manifest.json"]["datasets"]), 10)
        self.assertIs(data["ranking.json"]["publication_authorized"], False)
        self.assertEqual(data["ranking.json"]["ranking"], [])
