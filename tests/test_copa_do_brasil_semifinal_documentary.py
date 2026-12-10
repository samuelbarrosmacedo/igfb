from copy import deepcopy
import json
from unittest import TestCase

from igfb_agent.candidates import ROOT
from igfb_agent.copa_do_brasil_final_acceptance import load_documentary_accepted_copa_do_brasil_2021_2025
from igfb_agent.copa_do_brasil_semifinal_documentary import PATH, build_semifinal_review, validate_semifinals


class SemifinalDocumentaryTest(TestCase):
    def test_closes_four_chaves_without_authorizing_scores(self):
        data = build_semifinal_review()
        self.assertEqual((data["ties_documented"], data["eliminations_documented"]), (4, 4))
        self.assertEqual(data["approved_results"], 0)
        self.assertIs(data["ranking_authorized"], False)
        self.assertEqual(
            [(t["eliminated"], t["aggregate"], t["penalties"])
             for e in data["editions"] for t in e["ties"]],
            [("vasco", [3, 2], None), ("corinthians", [1, 0], None),
             ("cruzeiro", [2, 2], [5, 4]), ("fluminense", [2, 2], [4, 3])],
        )

    def test_rejects_false_advance_and_duplicate_club(self):
        ledger = json.loads((ROOT / PATH).read_text())
        catalog = json.loads((ROOT / "config/observatory.json").read_text())
        clubs = {c["id"] for c in catalog["clubs"]}
        finals = load_documentary_accepted_copa_do_brasil_2021_2025()
        for replace, match in (
            ({"winner": "fluminense"}, "divergem"),
            ({"eliminated": "flamengo"}, "duplicado"),
            ({"penalties": [4, 5]}, "pênaltis"),
            ({"return_leg": [0, 9]}, "pênaltis"),
        ):
            invalid = deepcopy(ledger)
            tie = invalid["editions"][1 if match == "pênaltis" else 0]["ties"][0]
            tie.update(replace)
            with self.subTest(replace=replace), self.assertRaisesRegex(ValueError, match):
                validate_semifinals(invalid, finals, clubs)
