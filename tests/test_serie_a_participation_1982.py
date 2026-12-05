import json
import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_1982 import ARCHIVE, ROOT, _archive_lines, build_review, review_lines


class Participation1982Test(unittest.TestCase):
    def test_entry_routes_stay_distinct_and_repescagem_does_not_duplicate(self):
        report = build_review()
        rows = {r["group_match_label"]: r for r in report["participants"]}
        self.assertEqual((report["state_roster_entries"], report["defending_champion_entries"],
                          report["prior_prata_entries"], report["current_prata_to_ouro_entries"],
                          report["mapped_count"]), (38, 1, 1, 4, 17))
        self.assertEqual(len(rows), 44)
        self.assertEqual(rows["Grêmio"]["entry_route"], "defending_champion")
        self.assertIsNone(rows["Grêmio"]["source_uf"])
        self.assertEqual(rows["Guarani"]["entry_route"], "prior_year_taca_de_prata")
        self.assertEqual({r["group_match_label"]: r["entry_group"] for r in rows.values() if r["entry_phase"] == 2},
                         {"América-RJ": "I", "Corinthians": "K", "São Paulo-RS": "M", "Atlético-PR": "O"})
        self.assertEqual({r["winner_in_source"] for r in report["playoff_fixtures"]},
                         {"Paysandu", "Náutico", "Londrina", "Cruzeiro"})
        self.assertTrue(all(rows[r["winner_in_source"]]["entry_phase"] == 1 for r in report["playoff_fixtures"]))
        self.assertEqual(rows["Internacional-RS"]["club_id"], "internacional")
        self.assertIsNone(rows["Internacional-SP"]["club_id"])
        self.assertIsNone(rows["Internacional/SM"]["club_id"])
        self.assertIsNone(rows["São Paulo-RS"]["club_id"])
        self.assertEqual(rows["São Paulo-SP"]["club_id"], "sao_paulo")
        self.assertEqual(rows["XV de Novembro"]["source_table_name"], "XV/Novembro (Jaú)")
        self.assertEqual([sum(report["group_evidence"][k]["score_fixtures"] for k in keys)
                          for keys in ("ABCDEFGH", "IJKLMNOP")], [160, 96])
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)
        self.assertTrue(all(row["approved"] is False for row in rows.values()))

    def test_rejects_undocumented_substitutions(self):
        with ZipFile(ROOT / ARCHIVE) as bundle:
            lines = _archive_lines(bundle.read("br1982.bin"))
        clubs = {r["id"] for r in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        for original, changed in (("Defending Champions", "Participants by state"),
                                  ("Londrina qualified due to better first phase record", "Goiás qualified"),
                                  ("Sport Club SÃO PAULO (Rio Grande-RS)", "SÃO PAULO Futebol Clube (São Paulo-SP)"),
                                  ("XV/Novembro (Jaú)", "XV/Novembro (Piracicaba)")):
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
