import unittest
from unittest.mock import patch

from igfb_agent.supercopa_brasil_documentary import FINALS, build_supercopa_brasil


class SupercopaBrasilDocumentaryTests(unittest.TestCase):
    def test_scope_and_coverage(self):
        batch = build_supercopa_brasil()
        self.assertFalse(batch["ranking_authorized"])
        self.assertEqual(batch["approved_results"], 0)
        self.assertEqual([e["year"] for e in batch["editions"]], [1990, 1991, *range(2020, 2027)])
        self.assertEqual(batch["editions"][-1]["aggregate"], (2, 0))

    def test_shared_fixtures_and_penalties(self):
        rows = {e["year"]: e for e in build_supercopa_brasil()["editions"]}
        self.assertEqual(rows[1990]["legs"], ((2, 0), (0, 0)))
        self.assertEqual(rows[1990]["shared_fixtures_with"], "libertadores_1990_group")
        self.assertEqual(rows[2021]["penalties"], (6, 5))
        self.assertEqual(rows[2022]["penalties"], (8, 7))
        self.assertEqual(rows[2024]["aggregate"], (0, 0))
        self.assertEqual(rows[2024]["penalties"], (4, 2))

    def test_rejects_duplicate_year_and_inverted_score(self):
        with patch("igfb_agent.supercopa_brasil_documentary.FINALS", FINALS[:-1] + (FINALS[-2],)):
            with self.assertRaises(ValueError):
                build_supercopa_brasil()
        bad = (*FINALS[-1][:3], ((0, 2),), *FINALS[-1][4:])
        with patch("igfb_agent.supercopa_brasil_documentary.FINALS", FINALS[:-1] + (bad,)):
            with self.assertRaises(ValueError):
                build_supercopa_brasil()
