import json
import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_1980 import ARCHIVE, ROOT, _archive_lines, build_review, review_lines


class Participation1980Test(unittest.TestCase):
    def test_state_entries_and_only_four_crossovers(self):
        report = build_review()
        rows = {r["group_match_label"]: r for r in report["participants"]}
        self.assertEqual((report["state_roster_entries"], report["prata_to_ouro_entries"], report["mapped_count"]),
                         (40, 4, 20))
        self.assertEqual(len(rows), 44)
        self.assertEqual({r["group_match_label"]: r["entry_group"] for r in rows.values() if r["entry_phase"] == 2},
                         {"América-SP": "L", "Americano": "F", "Bangu": "J", "Sport": "H"})
        self.assertIsNone(rows["Bangu"]["source_group"])
        self.assertEqual((rows["Bangu"]["source_name"], rows["Bangu"]["club_id"], rows["Bangu"]["entry_route"]),
                         ("BANGU Esporte Clube", "bangu", "taca_de_prata_to_second_phase"))
        self.assertTrue(rows["Bangu"]["identity_evidence_url"].startswith("https://www.fferj.com.br/"))
        self.assertEqual(rows["América-SP"]["source_location"], "São José do Rio Preto-SP")
        self.assertEqual(rows["América-SP"]["source_uf"], "SP")
        self.assertEqual(rows["América-RJ"]["source_uf"], "RJ")
        self.assertEqual(rows["América-RN"]["source_uf"], "RN")
        self.assertEqual(rows["Operário-MS"]["source_uf"], "MS")
        self.assertEqual(rows["São Paulo-SP"]["club_id"], "sao_paulo")
        self.assertIsNone(rows["São Paulo-RS"]["club_id"])
        self.assertIsNone(rows["Flamengo-PI"]["club_id"])
        self.assertEqual(rows["Flamengo-RJ"]["club_id"], "flamengo")
        self.assertTrue(all(r["approved"] is False for r in rows.values()))
        groups = report["group_evidence"]
        self.assertEqual(len(groups["J"]["derived_group_source_urls"]), 2)
        self.assertEqual(groups["F"]["heading_anomaly"], "duplicate_heading_before_table")
        self.assertEqual(groups["I"]["regular_score_fixtures"], 12)
        self.assertIn("Guarani", groups["I"]["tie_break_fixture"]["source_match"])
        self.assertEqual(groups["B"]["awarded_records"][0]["awarded_score_in_note"], [0, 1])
        self.assertEqual([sum(groups[k]["regular_score_fixtures"] for k in keys)
                          for keys in ("ABCD", "EFGHIJKL")], [179, 96])
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)

    def test_missing_and_duplicate_heading_guards(self):
        with ZipFile(ROOT / ARCHIVE) as bundle:
            lines = _archive_lines(bundle.read("br1980.bin"))
        clubs = {r["id"] for r in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        f2 = next(i for i, line in enumerate(lines) if line == "Group F" and lines[i + 1] == "Table")
        without = lines[:f2] + lines[f2 + 1:]
        with self.assertRaisesRegex(ValueError, "cabeçalho F"):
            review_lines(without, clubs)
        j = lines.index("Round 1", lines.index("Tiebreaking mathch for second place in Group I"))
        with self.assertRaisesRegex(ValueError, "sem cabeçalho"):
            review_lines(lines[:j] + ["Group J"] + lines[j:], clubs)
        wrong = [line.replace("São José do Rio Preto-SP", "Natal-RN") for line in lines]
        with self.assertRaisesRegex(ValueError, "Taça de Prata"):
            review_lines(wrong, clubs)

    def test_public_export_is_unchanged(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        build_review()
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertIs(before["ranking.json"]["publication_authorized"], False)
