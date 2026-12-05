import unittest
from zipfile import ZipFile

from igfb_agent.serie_a_participation_1971_1972 import _archive_lines
from igfb_agent.serie_a_participation_1973_1974 import ARCHIVE, ROOT, build_review, review_edition


class HistoricalParticipation1973And1974Tests(unittest.TestCase):
    def test_counts_provenance_and_false_approval_guard(self):
        result = build_review()
        self.assertEqual(result["participation_candidates"], 80)
        self.assertEqual(result["approved_results"], 0)
        self.assertIs(result["ranking_authorized"], False)
        a, b = result["editions"]
        self.assertEqual((a["year"], a["roster_count"], a["participant_count"]), (1973, 40, 40))
        self.assertEqual((b["year"], b["roster_count"], b["participant_count"]), (1974, 39, 40))
        self.assertEqual(a["first_phase_counts"], {"first_phase": 40})
        self.assertEqual(b["first_phase_counts"], {"A": 20, "B": 20})
        self.assertIsNone(a["opening_games"])
        self.assertEqual({key: len(games) for key, games in b["opening_games"].items()}, {"A": 10, "B": 10})
        for edition in (a, b):
            self.assertEqual(edition["mapped_count"], 21)
            self.assertEqual(len(edition["archived_sha256"]), 64)
            self.assertTrue(all(row["approved"] is False and "position" not in row
                                for row in edition["participants"]))
            by_name = {row["source_table_name"]: row for row in edition["participants"]}
            for uf in ("MG", "GB", "RN"):
                self.assertEqual(by_name[f"América-{uf}"]["source_uf"], uf)
                self.assertIsNone(by_name[f"América-{uf}"]["club_id"])
            self.assertIsNone(by_name["CEUB"]["club_id"])

    def test_1974_goias_is_present_without_inventing_roster(self):
        edition = build_review()["editions"][1]
        candidates = {row["source_table_name"]: row for row in edition["participants"]}
        goias = candidates["Goiás"]
        self.assertIs(goias["roster_listed"], False)
        self.assertIsNone(goias["source_name"])
        self.assertIsNone(goias["source_uf"])
        self.assertIsNone(goias["club_id"])
        self.assertEqual(goias["source_group"], "B")
        self.assertIn({"date_label": "Mar 10", "home": "Goiás", "away": "Sport",
                       "home_goals": 1, "away_goals": 0}, edition["opening_games"]["B"])
        self.assertEqual(candidates["Operário/CG"]["source_uf"], "MT")
        self.assertIsNone(candidates["Operário/CG"]["club_id"])
        self.assertEqual(candidates["Sampaio Correa"]["source_name"], "SAMPAIO CORRÊA Futebol Clube")

    def test_unrecognized_roster_or_duplicate_opening_participant_is_rejected(self):
        with ZipFile(ROOT / ARCHIVE) as bundle:
            lines = _archive_lines(bundle.read("br1974.bin"))
        bad_roster = [line.replace("OPERÁRIO Futebol Clube (Campo Grande)", "OPERÁRIO Futebol Clube (Outro)") for line in lines]
        # Source identity is keyed by original UF and name, so a name change,
        # not a spelling variation in the locality, must fail closed.
        bad_roster = [line.replace("OPERÁRIO Futebol Clube (Outro)", "OPERÁRIO Ferroviário (Outro)") for line in bad_roster]
        with self.assertRaisesRegex(ValueError, "Sem alias explícito"):
            review_edition(bad_roster, 1974, set())
        bad_fixture = [line.replace("Goiás           1-0  Sport", "Palmeiras       1-0  Sport") for line in lines]
        self.assertNotEqual(lines, bad_fixture)
        with self.assertRaisesRegex(ValueError, "fora do grupo ou repetido"):
            review_edition(bad_fixture, 1974, set())
