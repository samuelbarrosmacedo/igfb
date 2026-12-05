"""Standalone documentary candidate checks."""
from copy import deepcopy
import json
import unittest
from igfb_agent.libertadores_1971_1980_final_review import PATH, build_review, validate_ledger


class Libertadores19711980Test(unittest.TestCase):
    def setUp(self):
        self.ledger = json.loads(PATH.read_text(encoding="utf-8"))
        self.catalog = {"sao_paulo", "cruzeiro", "internacional"}

    def test_scope_and_claims(self):
        review = build_review()
        self.assertEqual(len(review["editions"]), 10)
        self.assertEqual(sum(len(e["final"]["matches"]) for e in review["editions"]), 26)
        self.assertEqual([(c["year"], c["club_id"], c["outcome_claim"]) for c in review["candidates"]],
                         [(1974, "sao_paulo", "runner_up"), (1976, "cruzeiro", "champion"),
                          (1977, "cruzeiro", "runner_up"), (1980, "internacional", "runner_up")])
        self.assertEqual(review["approved_results"], 0)
        self.assertIs(review["ranking_authorized"], False)

    def test_playoffs_are_positive_separate_matches(self):
        finals = {e["year"]: e["final"] for e in self.ledger["editions"]}
        self.assertEqual({year for year, f in finals.items() if f["format"] == "playoff"},
                         {1971, 1973, 1974, 1975, 1976, 1977})
        game = finals[1973]["matches"][2]
        self.assertEqual((game["score_90"], game["extra_time_goals"], game["score_final"], game["penalties"]),
                         ([1, 1], [1, 0], [2, 1], None))
        game = finals[1977]["matches"][2]
        self.assertEqual((game["score_90"], game["extra_time_goals"], game["score_final"], game["penalties"]),
                         ([0, 0], [0, 0], [0, 0], [5, 4]))

    def test_cannot_flatten_or_rewrite_decider(self):
        for index, patch in ((2, {"score_90": [2, 1]}), (6, {"penalties": None}),
                             (6, {"extra_time": False}), (5, {"stage": "second_leg"})):
            with self.subTest(index=index, patch=patch):
                bad = deepcopy(self.ledger)
                bad["editions"][index]["final"]["matches"][-1].update(patch)
                with self.assertRaisesRegex(ValueError, "Partida"):
                    validate_ledger(bad, self.catalog)

    def test_no_approval_or_foreign_claim(self):
        for index in (0, 3):
            bad = deepcopy(self.ledger)
            bad["editions"][index]["claims"] = [dict(bad["editions"][3]["claims"][0], approved=True)]
            with self.assertRaises(ValueError):
                validate_ledger(bad, self.catalog)
        with self.assertRaisesRegex(ValueError, "referência canônica"):
            validate_ledger(self.ledger, self.catalog - {"cruzeiro"})

    def test_nonprimary_source_cannot_replace_institution(self):
        bad = deepcopy(self.ledger)
        bad["editions"][5]["evidence"]["sources"].pop(0)
        with self.assertRaisesRegex(ValueError, "Evidência primária"):
            validate_ledger(bad, self.catalog)
