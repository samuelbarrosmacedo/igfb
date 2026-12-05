"""Tests for original scores, extra periods and candidate-only isolation."""
from copy import deepcopy
import json
import unittest

from igfb_agent.libertadores_1981_1990_final_review import PATH, ROOT, build_review, validate_ledger


class Libertadores19811990Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger = json.loads(PATH.read_text(encoding="utf-8"))
        cls.club_ids = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}

    def test_candidates_and_scope(self):
        result = build_review()
        self.assertEqual(len(result["editions"]), 10)
        self.assertEqual(sum(len(e["final"]["matches"]) for e in result["editions"]), 23)
        self.assertEqual([(c["year"], c["club_id"], c["outcome_claim"]) for c in result["candidates"]],
                         [(1981, "flamengo", "champion"), (1983, "gremio", "champion"),
                          (1984, "gremio", "runner_up")])
        self.assertEqual(result["approved_results"], 0)
        self.assertIs(result["ranking_authorized"], False)

    def test_exact_three_playoffs(self):
        playoffs = {e["year"]: e["final"]["matches"][2] for e in self.ledger["editions"]
                    if e["final"]["format"] == "playoff"}
        self.assertEqual(set(playoffs), {1981, 1985, 1987})
        self.assertEqual(playoffs[1981]["score_90"], [2, 0])
        self.assertEqual(playoffs[1985]["score_90"], [1, 1])
        self.assertEqual(playoffs[1985]["extra_time_goals"], [0, 0])
        self.assertEqual(playoffs[1985]["score_final"], [1, 1])
        self.assertEqual(playoffs[1985]["penalties"], [5, 4])
        self.assertEqual(playoffs[1987]["score_90"], [0, 0])
        self.assertEqual(playoffs[1987]["extra_time_goals"], [1, 0])
        self.assertEqual(playoffs[1987]["score_final"], [1, 0])
        self.assertIsNone(playoffs[1987]["penalties"])

    def test_1988_extension_and_1989_direct_pens(self):
        leg88 = self.ledger["editions"][7]["final"]["matches"][1]
        leg89 = self.ledger["editions"][8]["final"]["matches"][1]
        self.assertEqual((leg88["score_90"], leg88["extra_time_goals"], leg88["penalties"]),
                         ([3, 0], [0, 0], None))
        self.assertEqual((leg89["score_90"], leg89["extra_time_goals"], leg89["penalties"]),
                         ([2, 0], None, [5, 4]))

    def test_source_claims_not_substitutable(self):
        for change in ({"kind": "supplementary_date"}, {"matches": [1]}, {"url": "https://example.org/"}):
            with self.subTest(change=change):
                bad = deepcopy(self.ledger)
                bad["editions"][0]["evidence"]["sources"][0].update(change)
                with self.assertRaisesRegex(ValueError, "Evidência primária"):
                    validate_ledger(bad, self.club_ids)

    def test_playoff_cannot_be_flattened_or_become_aggregate(self):
        for idx, change in ((0, {"stage": "second_leg"}), (4, {"score_final": [6, 5]}),
                            (6, {"score_90": [1, 0]}), (7, {"extra_time": False}),
                            (8, {"extra_time_goals": [0, 0]})):
            with self.subTest(idx=idx):
                bad = deepcopy(self.ledger)
                bad["editions"][idx]["final"]["matches"][-1].update(change)
                with self.assertRaisesRegex(ValueError, "prorrogação ou pênaltis"):
                    validate_ledger(bad, self.club_ids)
        bad = deepcopy(self.ledger)
        bad["editions"][6]["final"]["aggregate"] = [3, 3]
        with self.assertRaisesRegex(ValueError, "Formato"):
            validate_ledger(bad, self.club_ids)

    def test_reject_approval_and_foreign_claims(self):
        bad = deepcopy(self.ledger)
        bad["editions"][0]["claims"][0]["approved"] = True
        with self.assertRaisesRegex(ValueError, "Alegação"):
            validate_ledger(bad, self.club_ids)
        bad = deepcopy(self.ledger)
        bad["editions"][1]["claims"] = deepcopy(bad["editions"][0]["claims"])
        with self.assertRaisesRegex(ValueError, "Alegação"):
            validate_ledger(bad, self.club_ids)

    def test_resolve_known_publisher_date_conflicts(self):
        for idx, match, wrong in ((2, 1, "1983-07-26"), (6, 0, "1987-10-02")):
            bad = deepcopy(self.ledger)
            bad["editions"][idx]["final"]["matches"][match]["played_on"] = wrong
            with self.assertRaisesRegex(ValueError, "Partida"):
                validate_ledger(bad, self.club_ids)
