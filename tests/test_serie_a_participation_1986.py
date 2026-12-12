import json
import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_1986 import ARCHIVE, ROOT, _archive_lines, build_review, review_lines


class Participation1986Test(unittest.TestCase):
    def test_only_four_parallel_teams_have_main_participation(self):
        report = build_review()
        rows = {r["match_name"]: r for r in report["participants"]}
        self.assertEqual((report["main_starting_count"], report["parallel_starting_count"],
                          report["crossover_count"], report["main_second_phase_count"],
                          report["main_final_table_count_checked"], report["mapped_count"]),
                         (44, 36, 4, 36, 48, 22))
        self.assertEqual(len(rows), 48)
        self.assertEqual(len(report["parallel_roster_context"]), 36)
        self.assertEqual(report["main_roster_routes"], {"defending_champion": 1, "previous_runner_up": 1,
                         "state_roster": 22, "source_historical_ranking": 19, "prior_taca_de_prata": 1})
        self.assertEqual({r["match_name"]: (r["source_parallel_group"], r["derived_main_group"]) for r in rows.values()
                          if r["main_entry_phase"] == 2},
                         {"Treze": ("E", "I"), "Central": ("F", "J"),
                          "Internacional-SP": ("G", "K"), "Criciúma": ("H", "L")})
        self.assertNotIn("Fluminense-BA", rows)
        self.assertNotIn("Remo", {r["match_name"] for r in report["parallel_roster_context"]})
        self.assertEqual(rows["Internacional-RS"]["club_id"], "internacional")
        self.assertIsNone(rows["Internacional-SP"]["club_id"])
        self.assertIsNone(rows["Treze"]["source_main_group"])
        bangu = rows["Bangu"]
        self.assertEqual((bangu["club_id"], bangu["entry_route"], bangu["source_initial_group"]),
                         ("bangu", "previous_runner_up", "A"))
        self.assertIsNone(bangu["entry_roster_literal"]["source_uf"])
        self.assertIsNone(bangu["entry_roster_literal"]["club_id"])
        self.assertTrue(bangu["identity_evidence_url"].endswith("coritiba-celebra-115-anos"))
        self.assertIs(bangu["approved"], False)
        groups = report["group_evidence"]
        self.assertIsNone(groups["I"]["source_group"])
        self.assertIn("1986_11_17", groups["I"]["derived_group_source_url"])
        self.assertEqual(groups["J"]["duplicate_source_group_before_table"], "J")
        self.assertEqual([sum(groups[k]["numeric_score_fixtures"] for k in keys)
                          for keys in ("ABCD", "EFGH", "IJKL")], [219, 142, 288])
        self.assertEqual(sum(len(groups[k]["alternate_score_notes"]) for k in "EFGH"), 6)
        self.assertEqual(len(groups["B"]["special_fixture_records"]), 1)
        self.assertEqual(len(groups["G"]["special_fixture_records"]), 2)
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)

    def test_no_inferred_heading_or_crossover_from_roster_only(self):
        with ZipFile(ROOT / ARCHIVE) as bundle:
            lines = _archive_lines(bundle.read("br1986.bin"))
        clubs = {r["id"] for r in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        phase2 = lines.index("Second Phase")
        with self.assertRaisesRegex(ValueError, "sem cabeçalho"):
            review_lines(lines[:phase2 + 1] + ["Group I"] + lines[phase2 + 1:], clubs)
        duplicate = next(i for i in range(phase2, len(lines)) if lines[i:i + 2] == ["Group J", "Table"])
        with self.assertRaisesRegex(ValueError, "Cabeçalhos"):
            review_lines(lines[:duplicate] + lines[duplicate + 1:], clubs)
        for original, changed in (("Santos            0-1  Treze", "Santos            0-1  River"),
                                  ("Goytacaz         2-1  Fluminense", "Goytacaz         2-1  Fluminense-RJ")):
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
