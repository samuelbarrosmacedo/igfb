import json
import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_1983 import ARCHIVE, ROOT, _archive_lines, build_review, review_lines


class Participation1983Test(unittest.TestCase):
    def test_entry_routes_separate_and_corroborated_by_play(self):
        report = build_review()
        rows = {r["group_match_label"]: r for r in report["participants"]}
        self.assertEqual((report["state_roster_entries"], report["historical_ranking_source_entries"],
                          report["prior_prata_entries"], report["current_prata_to_ouro_entries"],
                          report["mapped_count"]), (38, 1, 1, 4, 17))
        self.assertEqual(len(rows), 44)
        self.assertEqual(rows["Santos"]["entry_route"], "source_historical_ranking_route")
        self.assertIn("1981", rows["Campo Grande"]["source_qualification_heading"])
        self.assertIsNone(rows["Campo Grande"]["verified_qualification_year"])
        self.assertEqual({r["group_match_label"]: r["entry_group"] for r in rows.values() if r["entry_phase"] == 2},
                         {"Guarani": "I", "Uberaba": "K", "Americano": "M", "Botafogo-SP": "O"})
        self.assertEqual({r["winner_from_archive"] for r in report["playoff_fixtures"]},
                         {"Campo Grande", "Sport", "Goiás", "Botafogo-RJ"})
        self.assertTrue(all(rows[r["winner_from_archive"]]["entry_phase"] == 1 for r in report["playoff_fixtures"]))
        extra = next(r for r in report["playoff_fixtures"] if r["extra_time_source_note"])
        self.assertEqual(extra["extra_time_source_note"], "aet 1-0")
        self.assertEqual(rows["Botafogo-RJ"]["club_id"], "botafogo")
        self.assertIsNone(rows["Botafogo-SP"]["club_id"])
        self.assertEqual(rows["Comercial"]["source_uf"], "MS")
        self.assertIsNone(rows["Campo Grande"]["club_id"])
        self.assertEqual([sum(report["group_evidence"][k]["score_fixtures"] for k in keys)
                          for keys in ("ABCDEFGH", "IJKLMNOP")], [160, 96])
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)
        self.assertTrue(all(row["approved"] is False for row in rows.values()))

    def test_rejects_undocumented_literal_drift(self):
        with ZipFile(ROOT / ARCHIVE) as bundle:
            lines = _archive_lines(bundle.read("br1983.bin"))
        clubs = {r["id"] for r in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        for original, changed in (("Team qualified due to record on 1981 Taça de Prata",
                                   "Team qualified due to record on 1982 Taça de Prata"),
                                  ("[aet 1-0]", "[aet 0-1]"),
                                  ("Ribeirão Preto-SP", "João Pessoa-PB"),
                                  ("Esporte Clube COMERCIAL (Campo Grande)", "CAMPO GRANDE Atlético Clube (Rio de Janeiro)")):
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
