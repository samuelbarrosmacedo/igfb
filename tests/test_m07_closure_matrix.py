import unittest
from pathlib import Path

from igfb_agent.m07_closure_matrix import build_matrix, render_matrix
from igfb_agent.scoring import WEIGHTS


class M07ClosureMatrixTests(unittest.TestCase):
    def test_matches_current_weights_without_enabling_ranking(self):
        report = build_matrix()
        self.assertFalse(report["ranking_authorized"])
        self.assertEqual(report["scope"], "m07_readiness_only")
        rows = {r["id"]: r for r in report["families"]}
        self.assertEqual(len(rows), len(report["families"]))
        self.assertEqual({k: set(r["outcomes"]) for k,r in rows.items()},
                         {k: set(outcomes) for k,outcomes in WEIGHTS.items()})
        self.assertIn("54 vices, 46 terceiros/quartos recentes e 2 de 1989 e 2 de 1998 com aceite interno", rows["brasileirao"]["state"])
        self.assertIn("8 edições no recorte", rows["supercopa"]["coverage"])
        self.assertEqual("106 de 106 transições de 2001–2025 e 11 de 11 em 1997–1998 e 3 em 1994–1995 com aceite interno; mais 11 em 1989 (lote parcial)", rows["relegation_b_c"]["state"])

        self.assertEqual("69 de 69 transições de 2009–2025 com aceite interno", rows["relegation_c_d"]["state"])

    def test_current_historical_gates_are_linked_without_promotion(self):
        root = Path(__file__).resolve().parents[1] / "docs/evidence"
        row = next(r for r in build_matrix()["families"] if r["id"] == "brasileirao")
        self.assertNotIn("1975 sem tabela no acervo", row["next_check"])
        for filename in ("REPLAY_COLOCACOES_SERIE_A_1973_1974.md",
                         "REPLAY_SEMIFINALISTAS_SERIE_A_1975.md",
                         "REPLAY_SEMIFINALISTAS_SERIE_A_1977.md",
                         "REPLAY_SEMIFINALISTAS_SERIE_A_1982.md"):
            self.assertIn(filename, row["next_check"])
            self.assertTrue((root / filename).is_file())
        self.assertIn("Preservar candidatos sem promoção", row["next_check"])

    def test_versioned_matrix_and_sources(self):
        root = Path(__file__).resolve().parents[1] / "docs/evidence"
        report = build_matrix()
        expected = (root / "MATRIZ_FECHAMENTO_M07.md").read_text(encoding="utf-8")
        self.assertEqual(render_matrix(report), expected)
        for row in report["families"]:
            self.assertTrue((root / row["source"]).is_file())
