"""Guardas de escopo, fonte e placares da revisão Libertadores 1996–2000."""
import json
import unittest
from copy import deepcopy

from igfb_agent.libertadores_1996_2000_final_review import PATH, ROOT, build_review, validate_ledger


class Libertadores19962000Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger = json.loads(PATH.read_text(encoding="utf-8"))
        catalog = json.loads((ROOT / "config/observatory.json").read_text(encoding="utf-8"))
        cls.club_ids = {c["id"] for c in catalog["clubs"]}

    def test_only_four_brazilian_finalist_candidates(self):
        result = build_review()
        self.assertEqual(result, validate_ledger(self.ledger, self.club_ids))
        self.assertEqual([(c["year"], c["club_id"], c["outcome_claim"]) for c in result["candidates"]],
                         [(1997, "cruzeiro", "champion"), (1998, "vasco", "champion"),
                          (1999, "palmeiras", "champion"), (2000, "palmeiras", "runner_up")])
        self.assertEqual(result["editions"][0]["claims"], [])
        self.assertEqual(result["approved_results"], 0)
        self.assertIs(result["ranking_authorized"], False)
        self.assertTrue(all(c["approved"] is False for c in result["candidates"]))

    def test_five_documented_final_scores(self):
        self.assertEqual([e["final"]["aggregate"] for e in self.ledger["editions"]],
                         [[2, 1], [1, 0], [4, 1], [2, 2], [2, 2]])
        self.assertEqual([[m["score_90"] for m in e["final"]["matches"]] for e in self.ledger["editions"]],
                         [[[0, 1], [2, 0]], [[0, 0], [1, 0]], [[2, 0], [2, 1]],
                          [[0, 1], [2, 1]], [[2, 2], [0, 0]]])

    def test_two_shootouts_without_extra_time(self):
        for i, normal, penalties in ((3, [2, 1], [4, 3]), (4, [0, 0], [4, 2])):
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
        bad["editions"][3]["final"]["aggregate"] = [6, 5]
        with self.assertRaisesRegex(ValueError, "Agregado"):
            validate_ledger(bad, self.club_ids)

    def test_requires_primary_evidence_for_both_legs(self):
        bad = deepcopy(self.ledger)
        bad["editions"][0]["evidence"]["sources"] = [bad["editions"][0]["evidence"]["sources"][0]]
        bad["editions"][0]["evidence"]["sources"][0]["legs"] = [1]
        with self.assertRaisesRegex(ValueError, "Evidência primária"):
            validate_ledger(bad, self.club_ids)
        bad = deepcopy(self.ledger)
        bad["editions"][1]["evidence"]["sources"][0]["url"] = "https://www.spfcpedia.com.br/not-conmebol.pdf"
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
