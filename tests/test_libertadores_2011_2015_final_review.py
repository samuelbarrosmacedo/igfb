"""Guardas de escopo, fonte e placares da revisão Libertadores 2011–2015."""
import json
import unittest
from copy import deepcopy

from igfb_agent.libertadores_2011_2015_final_review import PATH, ROOT, build_review, validate_ledger


class Libertadores20112015Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger = json.loads(PATH.read_text(encoding="utf-8"))
        catalog = json.loads((ROOT / "config/observatory.json").read_text(encoding="utf-8"))
        cls.club_ids = {c["id"] for c in catalog["clubs"]}

    def test_only_three_brazilian_titles_are_candidates(self):
        result = build_review()
        self.assertEqual(result, validate_ledger(self.ledger, self.club_ids))
        self.assertEqual([(c["year"], c["club_id"], c["outcome_claim"]) for c in result["candidates"]],
                         [(2011, "santos", "champion"), (2012, "corinthians", "champion"),
                          (2013, "atletico_mg", "champion")])
        self.assertEqual([e["claims"] for e in result["editions"][3:]], [[], []])
        self.assertEqual(result["approved_results"], 0)
        self.assertIs(result["ranking_authorized"], False)
        self.assertTrue(all(c["approved"] is False for c in result["candidates"]))

    def test_five_documented_final_scores(self):
        self.assertEqual([e["final"]["aggregate"] for e in self.ledger["editions"]],
                         [[2, 1], [3, 1], [2, 2], [2, 1], [3, 0]])
        self.assertEqual([[m["score_90"] for m in e["final"]["matches"]] for e in self.ledger["editions"]],
                         [[[0, 0], [2, 1]], [[1, 1], [2, 0]], [[0, 2], [2, 0]],
                          [[1, 1], [1, 0]], [[0, 0], [3, 0]]])

    def test_2013_preserves_three_score_components(self):
        final = self.ledger["editions"][2]["final"]
        leg = final["matches"][1]
        self.assertEqual(leg["score_90"], [2, 0])
        self.assertIs(leg["extra_time"], True)
        self.assertEqual(leg["extra_time_goals"], [0, 0])
        self.assertEqual(leg["score_final"], [2, 0])
        self.assertEqual(leg["penalties"], [4, 3])
        for changes in ({"penalties": [3, 4]}, {"extra_time": False},
                        {"score_final": [6, 3]}, {"extra_time_goals": [4, 3]}):
            with self.subTest(changes=changes):
                bad = deepcopy(self.ledger)
                bad["editions"][2]["final"]["matches"][1].update(changes)
                with self.assertRaisesRegex(ValueError, "prorrogação ou pênaltis"):
                    validate_ledger(bad, self.club_ids)

    def test_penalties_cannot_enter_aggregate(self):
        bad = deepcopy(self.ledger)
        bad["editions"][2]["final"]["aggregate"] = [6, 5]
        with self.assertRaisesRegex(ValueError, "Agregado"):
            validate_ledger(bad, self.club_ids)

    def test_requires_primary_evidence_for_both_legs(self):
        bad = deepcopy(self.ledger)
        bad["editions"][0]["evidence"]["sources"][0]["legs"] = [1]
        with self.assertRaisesRegex(ValueError, "Evidência primária"):
            validate_ledger(bad, self.club_ids)
        bad = deepcopy(self.ledger)
        bad["editions"][1]["evidence"]["sources"][0]["url"] = "https://example.org/2012"
        with self.assertRaisesRegex(ValueError, "Evidência primária"):
            validate_ledger(bad, self.club_ids)

    def test_external_finalist_never_generates_a_claim(self):
        bad = deepcopy(self.ledger)
        bad["editions"][4]["claims"] = [deepcopy(bad["editions"][0]["claims"][0])]
        with self.assertRaisesRegex(ValueError, "Somente os finalistas brasileiros"):
            validate_ledger(bad, self.club_ids)

    def test_approval_is_rejected(self):
        bad = deepcopy(self.ledger)
        bad["editions"][1]["claims"][0]["approved"] = True
        with self.assertRaisesRegex(ValueError, "Alegação aprovada"):
            validate_ledger(bad, self.club_ids)
