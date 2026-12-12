import unittest
from unittest.mock import patch

from igfb_agent.conmebol_mercosul_final_acceptance import load_accepted_conmebol_mercosul_finals
from igfb_agent.conmebol_mercosul_documentary import build_conmebol_mercosul


class CopaAcceptanceTests(unittest.TestCase):
    def test_canonical_split_with_exception(self):
        records = load_accepted_conmebol_mercosul_finals()
        keys = {(r.edition_id, r.club, r.outcome) for r in records}
        self.assertEqual(len(records), len(keys))
        self.assertEqual(len(keys), 14)
        self.assertEqual(sum(r.edition_id.startswith("copa_conmebol:") for r in records), 7)
        self.assertEqual(sum(r.edition_id.startswith("copa_mercosul:") for r in records), 7)
        self.assertIn(("copa_conmebol:1999", "csa", "runner_up"), keys)
        self.assertIn(("copa_mercosul:2001", "flamengo", "runner_up"), keys)
        self.assertFalse(any(r.year in {1996, 2002} for r in records))

    def test_rejects_relabeling_the_year_of_play(self):
        report = build_conmebol_mercosul()
        report["editions"][-1]["decided_year"] = 2001
        with patch("igfb_agent.conmebol_mercosul_final_acceptance.build_conmebol_mercosul", return_value=report):
            with self.assertRaisesRegex(ValueError, "ano da decisão"):
                load_accepted_conmebol_mercosul_finals()

    def test_rejects_disagreement_with_original_final(self):
        report = build_conmebol_mercosul()
        report["editions"][0]["legs"] = ((7, 0), (0, 1))
        with patch("igfb_agent.conmebol_mercosul_final_acceptance.build_conmebol_mercosul", return_value=report):
            with self.assertRaisesRegex(ValueError, "divergem"):
                load_accepted_conmebol_mercosul_finals()
