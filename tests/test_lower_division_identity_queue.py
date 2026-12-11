from collections import Counter
from pathlib import Path
import unittest

from igfb_agent.lower_division_identity_queue import build_queue, render_queue


class LowerDivisionIdentityQueueTest(unittest.TestCase):
    def test_evidence_buckets_and_conflicts(self):
        rows = build_queue()
        self.assertEqual(Counter(r["status"] for r in rows),
                         {"ID no catálogo": 1, "proposta interna": 7, "colisão interna": 1,
                          "sem vínculo localizado": 7})
        by_name = {r["club"]: r for r in rows}
        self.assertEqual(by_name["Guarani"]["options"], ("guarani",))
        self.assertEqual(by_name["Sampaio Corrêa"]["options"], ("sampaio_correa", "sampaio_correa_ma"))
        self.assertEqual(by_name["São José"]["uf"], "RS")
        self.assertEqual(by_name["São José"]["options"], ())
        self.assertIn("não vincular", by_name["São José"]["note"])
        self.assertNotEqual(by_name["Ferroviária"]["options"], by_name["Ferroviário"]["options"])
        self.assertTrue(all(r["sources"] for r in rows))
        self.assertTrue(all(r["cbf_id"] for r in rows if r["status"] == "sem vínculo localizado"))
        self.assertEqual(by_name["Sampaio Corrêa"]["documented_aliases"],
                         ("sampaio_correa", "sampaio_correa_ma"))
        self.assertNotEqual(by_name["Sampaio Corrêa"]["cbf_id"], by_name["São José"]["cbf_id"])
        self.assertFalse(any(r["documented_aliases"] for r in rows if r["club"] != "Sampaio Corrêa"))
        self.assertEqual(len({(r["year"], r["club"], r["uf"]) for r in rows}), 16)

    def test_versioned_queue(self):
        root = Path(__file__).resolve().parents[1]
        report = root / "docs/evidence/IDENTIDADES_DESCENSOS_B_C_D_2024_2025.md"
        self.assertEqual(render_queue(build_queue()), report.read_text(encoding="utf-8"))
