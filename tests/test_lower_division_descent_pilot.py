from collections import Counter
from pathlib import Path
import unittest
from unittest.mock import patch

from igfb_agent.lower_division_descent_pilot import ROWS, ROWS_2020, ROWS_2021, build_pilot, render_pilot
from igfb_agent.m07_closure_matrix import build_matrix


class LowerDivisionDescentPilotTest(unittest.TestCase):
    def test_rules_phase_ties_and_destination_year(self):
        rows = build_pilot()
        self.assertEqual(Counter((r["origin"], r["destination"]) for r in rows),
                         {("B", "C"): 4, ("C", "D"): 4})
        self.assertEqual({(r["event_year"], r["destination_year"]) for r in rows}, {(2025, 2026)})
        self.assertEqual([(r["phase"], r["article"]) for r in (rows[0], rows[4])],
                         [("classificação final", 5), ("primeira fase", 6)])
        self.assertEqual([(r["position"], r["club"], r["points"]) for r in rows[1:3]],
                         [(18, "Amazonas SAF", 36), (19, "Volta Redonda", 36)])
        self.assertEqual([(r["position"], r["club"], r["points"]) for r in rows[-2:]],
                         [(19, "Retrô", 14), (20, "Tombense", 14)])

    def test_duplicate_position_and_identity_rejected(self):
        a, b, *rest = ROWS["B"]
        with patch.dict(ROWS, {"B": [a, a, *rest]}):
            with self.assertRaises(ValueError):
                build_pilot()
        with patch.dict(ROWS, {"B": [a, (b[0], *a[1:]), *rest]}):
            with self.assertRaises(ValueError):
                build_pilot()

    def test_report_and_matrix_scope(self):
        expected = Path(__file__).resolve().parents[1] / "docs/evidence/PILOTO_DESCENSOS_B_C_D_2025.md"
        self.assertEqual(render_pilot(build_pilot()), expected.read_text(encoding="utf-8"))
        matrix = build_matrix()
        self.assertFalse(matrix["ranking_authorized"])
        self.assertEqual([r["coverage"] for r in matrix["families"] if r["id"] in
                          {"relegation_b_c", "relegation_c_d"}],
                         ["106 de 106 na Série B de 2001–2025; 11 de 11 em 1997–1998 e 3 em 1994–1995; 11 nominais confirmados em 1989 (lote parcial)", "69 de 69 na Série C de 2009–2025"])

    def test_2024_rules_and_results_are_bound_to_the_correct_year(self):
        rows = build_pilot(2024)
        self.assertEqual(len(rows), 8)
        self.assertEqual({(r["event_year"], r["destination_year"]) for r in rows}, {(2024, 2025)})
        self.assertEqual([(r["position"], r["club"], r["points"]) for r in rows],
                         [(17, "Ponte Preta", 38), (18, "Ituano", 37), (19, "Brusque", 36), (20, "Guarani", 33),
                          (17, "Sampaio Corrêa", 19), (18, "Aparecidense", 16), (19, "Ferroviário", 15), (20, "São José", 11)])
        self.assertEqual(rows[-1]["uf"], "RS")
        self.assertTrue(rows[0]["regulation"].endswith("1497#page=6"))
        self.assertTrue(rows[-1]["regulation"].endswith("1498#page=5"))
        report = render_pilot(rows)
        expected = Path(__file__).resolve().parents[1] / "docs/evidence/PILOTO_DESCENSOS_B_C_D_2024.md"
        self.assertEqual(report, expected.read_text(encoding="utf-8"))
        self.assertIn("não se afirma identidade entre versões", report)
        with self.assertRaises(ValueError):
            build_pilot(2018)
        with self.assertRaises(ValueError):
            render_pilot(rows + build_pilot(2025))

    def test_2023_results_and_separate_saf_registrations(self):
        rows = build_pilot(2023)
        self.assertEqual({(r["event_year"], r["destination_year"]) for r in rows}, {(2023, 2024)})
        self.assertEqual([(r["club"], r["uf"], r["position"], r["points"]) for r in rows],
                         [("Sampaio Corrêa", "MA", 17, 39), ("Tombense", "MG", 18, 37),
                          ("Londrina", "PR", 19, 31), ("ABC", "RN", 20, 28),
                          ("Manaus", "AM", 17, 20), ("América", "RN", 18, 19),
                          ("Altos", "PI", 19, 13), ("Pouso Alegre", "MG", 20, 12)])
        self.assertEqual([(r["source_registration"], r["destination_registration"])
                          for r in rows if r["sporting_continuity"]],
                         [("20069", "62726"), ("20030", "62025")])
        self.assertEqual([(r["article"], r["page"]) for r in (rows[0], rows[4])], [(5, 5), (6, 5)])
        self.assertTrue(all(len(r["regulation_sha256"]) == 64 for r in rows))
        expected = Path(__file__).resolve().parents[1] / "docs/evidence/PILOTO_DESCENSOS_B_C_D_2023.md"
        self.assertEqual(render_pilot(rows), expected.read_text(encoding="utf-8"))

    def test_2022_source_registrations_and_tie_order(self):
        rows = build_pilot(2022)
        self.assertEqual({(r["event_year"], r["destination_year"]) for r in rows}, {(2022, 2023)})
        self.assertEqual([(r["position"], r["club"], r["uf"], r["points"], r["source_registration"]) for r in rows],
                         [(17, "CSA", "AL", 42, "20045"), (18, "Brusque", "SC", 34, "20233"),
                          (19, "Operário Ferroviário", "PR", 34, "20106"), (20, "Náutico", "PE", 30, "20023"),
                          (17, "Atlético Cearense", "CE", 19, "35316"), (18, "Brasil de Pelotas", "RS", 17, "20090"),
                          (19, "Ferroviário", "CE", 16, "20091"), (20, "Campinense", "PB", 16, "20060")])
        self.assertTrue(all(r["source_registration"] == r["destination_registration"]
                            and r["sporting_continuity"] is None for r in rows))
        self.assertEqual([(r["article"], r["page"]) for r in (rows[0], rows[4])], [(5, 5), (6, 5)])
        expected = Path(__file__).resolve().parents[1] / "docs/evidence/PILOTO_DESCENSOS_B_C_D_2022.md"
        self.assertEqual(render_pilot(rows), expected.read_text(encoding="utf-8"))

    def test_2021_first_phase_is_grouped_and_not_a_general_table(self):
        rows = build_pilot(2021)
        self.assertEqual({(r["event_year"], r["destination_year"]) for r in rows}, {(2021, 2022)})
        self.assertEqual([(r.get("group"), r["position"], r["club"], r["points"]) for r in rows],
                         [(None, 17, "Remo", 43), (None, 18, "Vitória", 40),
                          (None, 19, "Confiança", 37), (None, 20, "Brasil de Pelotas", 23),
                          ("A", 9, "Jacuipense", 18), ("A", 10, "Santa Cruz", 12),
                          ("B", 9, "Paraná", 16), ("B", 10, "Oeste", 7)])
        self.assertTrue(all(len(r["regulation_sha256"]) == 64 and "source_registration" not in r for r in rows))
        expected = Path(__file__).resolve().parents[1] / "docs/evidence/PILOTO_DESCENSOS_B_C_D_2021.md"
        self.assertEqual(render_pilot(rows), expected.read_text(encoding="utf-8"))
        wrong = [(i, *row[1:]) for i, row in enumerate(ROWS_2021["C"], 17)]
        with patch.dict(ROWS_2021, {"C": wrong}), self.assertRaisesRegex(ValueError, "regulamentares"):
            build_pilot(2021)


    def test_2020_uses_group_positions_and_splits_homonyms(self):
        rows = build_pilot(2020)
        self.assertEqual({(r["event_year"], r["destination_year"]) for r in rows}, {(2020, 2021)})
        self.assertEqual([(r.get("group"), r["position"], r["club"], r["uf"], r["points"]) for r in rows],
                         [(None, 17, "Figueirense", "SC", 39), (None, 18, "Paraná", "PR", 37),
                          (None, 19, "Botafogo", "SP", 34), (None, 20, "Oeste", "SP", 29),
                          ("A", 9, "Treze", "PB", 19), ("A", 10, "Imperatriz", "MA", 1),
                          ("B", 9, "São Bento", "SP", 17), ("B", 10, "Boa Esporte", "MG", 15)])
        self.assertEqual([r["page"] for r in rows], [6] * 4 + [5] * 4)
        expected = Path(__file__).resolve().parents[1] / "docs/evidence/PILOTO_DESCENSOS_B_C_D_2020.md"
        self.assertEqual(render_pilot(rows), expected.read_text(encoding="utf-8"))
        wrong = [(i, *row[1:]) for i, row in enumerate(ROWS_2020["C"], 17)]
        with patch.dict(ROWS_2020, {"C": wrong}), self.assertRaisesRegex(ValueError, "regulamentares"):
            build_pilot(2020)


    def test_2019_preserves_four_way_tie_and_separates_withdrawal(self):
        rows = build_pilot(2019)
        self.assertEqual({(r["origin"], r["event_year"], r["destination_year"]) for r in rows},
                         {("B", 2019, 2020), ("C", 2019, 2020)})
        self.assertEqual([(r["position"], r["club"], r["uf"], r["points"]) for r in rows if r["origin"] == "B"],
                         [(17, "Londrina", "PR", 39), (18, "São Bento", "SP", 39),
                          (19, "Criciúma", "SC", 39), (20, "Vila Nova", "GO", 39)])
        c = [r for r in rows if r["origin"] == "C"]
        self.assertEqual([(r["group"], r["position"], r["club"], r["points"]) for r in c],
                         [("A", 9, "ABC", 18), ("A", 10, "Globo", 16),
                          ("B", 9, "Luverdense", 13), ("B", 10, "Atlético Acreano", 11)])
        self.assertEqual(sum(r["presence"] is not None for r in c), 3)
        self.assertEqual((c[2]["presence"], c[2]["destination_status"], c[2]["replacement_club"]),
                         (None, "withdrawn_before_play", "Sinop"))
        self.assertNotIn("Sinop", {r["club"] for r in rows})
        self.assertTrue(c[2]["withdrawal_source"].startswith("https://ge.globo.com/"))
        expected = Path(__file__).resolve().parents[1] / "docs/evidence/PILOTO_DESCENSOS_B_C_D_2019.md"
        self.assertEqual(render_pilot(rows), expected.read_text(encoding="utf-8"))
