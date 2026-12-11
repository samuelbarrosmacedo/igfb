import unittest
from unittest.mock import patch

from igfb_agent.conmebol_mercosul_documentary import (
    CONMEBOL, MERCOSUL, FINALS, build_conmebol_mercosul,
)


class ConmebolMercosulDocumentaryTests(unittest.TestCase):
    def test_coverage_and_overlapping_editions(self):
        x = build_conmebol_mercosul()
        self.assertFalse(x["ranking_authorized"])
        self.assertEqual(x["approved_results"], 0)
        self.assertEqual(len(x["editions"]), 12)
        for cup in (CONMEBOL, MERCOSUL):
            self.assertEqual(sum(e["brazilian_results"] for e in x["editions"] if e["cup"] == cup), 7)
            self.assertEqual(len([e for e in x["editions"] if e["cup"] == cup and e["year"] == 1998]), 1)

    def test_third_game_and_late_decision(self):
        rows = {(r["cup"], r["year"]): r for r in build_conmebol_mercosul()["editions"]}
        for y in (1998, 2000):
            self.assertTrue(rows[MERCOSUL, y]["third_game"])
        self.assertEqual(rows[MERCOSUL, 2001]["decided_year"], 2002)
        self.assertEqual(rows[MERCOSUL, 2001]["penalties"], (4, 3))
        self.assertEqual(rows[CONMEBOL, 1995]["penalties"], (4, 3))

    def test_reject_invalid_scope_and_shootout(self):
        for altered in (FINALS[:-1] + (FINALS[-2],),
                        FINALS[:-1] + ((*FINALS[-1][:6], (3, 4), FINALS[-1][7]),)):
            with patch("igfb_agent.conmebol_mercosul_documentary.FINALS", altered):
                with self.assertRaises(ValueError):
                    build_conmebol_mercosul()
