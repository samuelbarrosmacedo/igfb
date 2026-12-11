from collections import Counter
from pathlib import Path
import unittest
from unittest.mock import patch

from igfb_agent.lower_division_descent_pilot import ROWS, build_pilot, render_pilot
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
                         ["4 de 4 na Série B de 2025", "4 de 4 na Série C de 2025"])
