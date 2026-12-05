"""Guardas de escopo, fonte e placares da revisão Libertadores 2001–2005."""
import json
import unittest
from copy import deepcopy

from igfb_agent.libertadores_2001_2005_final_review import PATH, ROOT, build_review, validate_ledger


class Libertadores20012005Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger = json.loads(PATH.read_text(encoding="utf-8"))
        catalog = json.loads((ROOT / "config/observatory.json").read_text(encoding="utf-8"))
        cls.club_ids = {c["id"] for c in catalog["clubs"]}

    def test_only_four_brazilian_finalist_candidates(self):
        result = build_review()
        self.assertEqual(result, validate_ledger(self.ledger, self.club_ids))
        self.assertEqual([(c["year"], c["club_id"], c["outcome_claim"]) for c in result["candidates"]],
                         [(2002, "sao_caetano", "runner_up"), (2003, "santos", "runner_up"),
                          (2005, "sao_paulo", "champion"), (2005, "athletico_pr", "runner_up")])
        self.assertEqual([result["editions"][i]["claims"] for i in (0, 3)], [[], []])
        self.assertEqual(result["approved_results"], 0)
        self.assertIs(result["ranking_authorized"], False)
        self.assertTrue(all(c["approved"] is False for c in result["candidates"]))

    def test_five_documented_final_scores(self):
        self.assertEqual([e["final"]["aggregate"] for e in self.ledger["editions"]],
                         [[1, 1], [2, 2], [5, 1], [1, 1], [5, 1]])
        self.assertEqual([[m["score_90"] for m in e["final"]["matches"]] for e in self.ledger["editions"]],
                         [[[1, 0], [0, 1]], [[0, 1], [2, 1]], [[2, 0], [3, 1]],
                          [[0, 0], [1, 1]], [[1, 1], [4, 0]]])

    def test_three_shootouts_without_extra_time(self):
        for i, normal, penalties in ((0, [0, 1], [3, 1]), (1, [2, 1], [4, 2]), (3, [1, 1], [2, 0])):
            with self.subTest(edition=self.ledger["editions"][i]["year"]):
                row = self.ledger["editions"][i]
                leg = row["final"]["matches"][1]
                self.assertEqual(leg["score_90"], normal)
                self.assertIs(leg["extra_time"], False)
                self.assertIsNone(leg["extra_time_goals"])
                self.assertEqual(leg["score_final"], normal)
                self.assertEqual(leg["penalties"], penalties)
                for changes in ({"penalties": penalties[::-1]}, {"extra_time": True},
                                {"score_final": [6, 3]}, {"extra_time_goals": [0, 0]}):
                    bad = deepcopy(self.ledger)
                    bad["editions"][i]["final"]["matches"][1].update(changes)
                    with self.assertRaisesRegex(ValueError, "prorrogação ou pênaltis"):
                        validate_ledger(bad, self.club_ids)
                bad = deepcopy(self.ledger)
                bad["editions"][i]["evidence"]["time_format_support"] = None
                with self.assertRaisesRegex(ValueError, "Evidência de formato"):
                    validate_ledger(bad, self.club_ids)

    def test_penalties_cannot_enter_aggregate(self):
        bad = deepcopy(self.ledger)
        bad["editions"][1]["final"]["aggregate"] = [6, 4]
        with self.assertRaisesRegex(ValueError, "Agregado"):
            validate_ledger(bad, self.club_ids)

    def test_requires_primary_evidence_for_both_legs(self):
        bad = deepcopy(self.ledger)
        bad["editions"][0]["evidence"]["sources"] = [bad["editions"][0]["evidence"]["sources"][0]]
        bad["editions"][0]["evidence"]["sources"][0]["legs"] = [1]
        with self.assertRaisesRegex(ValueError, "Evidência primária"):
            validate_ledger(bad, self.club_ids)
        bad = deepcopy(self.ledger)
        bad["editions"][1]["evidence"]["sources"][0]["url"] = "https://example.org/2007"
        with self.assertRaisesRegex(ValueError, "Evidência primária"):
            validate_ledger(bad, self.club_ids)

    def test_external_finalist_never_generates_a_claim(self):
        bad = deepcopy(self.ledger)
        bad["editions"][0]["claims"].append(deepcopy(bad["editions"][1]["claims"][0]))
        with self.assertRaisesRegex(ValueError, "Somente os finalistas brasileiros"):
            validate_ledger(bad, self.club_ids)

    def test_approval_is_rejected(self):
        bad = deepcopy(self.ledger)
        bad["editions"][1]["claims"][0]["approved"] = True
        with self.assertRaisesRegex(ValueError, "Alegação aprovada"):
            validate_ledger(bad, self.club_ids)
