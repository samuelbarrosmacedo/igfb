"""Historical sidecar must remain distinct from the 31-case production-ID candidate queue."""
import json
from copy import deepcopy
import unittest

from igfb_agent.copa_do_brasil_final_review import YEARS as EXISTING_YEARS
from igfb_agent.copa_do_brasil_historical_final_review import PATH, ROOT, build_review, validate_ledger


class CopaDoBrasilHistoricalFinalTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger = json.loads(PATH.read_text(encoding="utf-8"))
        cls.ids = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]}

    def test_distinct_cases_no_production_proposals(self):
        result = build_review()
        self.assertEqual(len(EXISTING_YEARS), 31)
        self.assertFalse(set(EXISTING_YEARS) & {e["year"] for e in result["editions"]})
        self.assertEqual(len(result["editions"]), 6)
        self.assertEqual(sum(len(e["final"]["legs"]) for e in result["editions"]), 12)
        self.assertEqual([(p["outcome_claim"], p["historical_ref"].split(":")[-1]) for p in result["proposals"]],
                         [("runner_up", "goias_go"), ("champion", "criciuma_sc"), ("runner_up", "brasiliense_df"),
                          ("champion", "santo_andre_sp"), ("champion", "paulista_jundiai_sp"),
                          ("runner_up", "figueirense_sc")])
        self.assertTrue(all(p["club_id"] is None and p["approved"] is False for p in result["proposals"]))
        self.assertEqual(result["approved_results"], 0)
        self.assertIs(result["ranking_authorized"], False)

    def test_aggregate_and_only_executed_tiebreak(self):
        items = build_review()["proposals"]
        self.assertEqual([p["aggregate"] for p in items], [[1, 0], [1, 1], [3, 2], [4, 2], [2, 0], [2, 1]])
        self.assertEqual([p["away_goals_if_decisive"] for p in items], [None, [1, 0], None, None, None, None])
        bad = deepcopy(self.ledger)
        bad["editions"][1]["final"]["decided_by"] = "aggregate_goals"
        with self.assertRaisesRegex(ValueError, "Desempate"):
            validate_ledger(bad, self.ids)

    def test_grounds_and_home_order(self):
        for i, j, change in ((0, 0, {"home": "runner_up"}), (3, 0, {"venue": "Pacaembu"}),
                             (4, 1, {"venue": "Maracanã"}), (5, 1, {"score_home_away": [1, 0]})):
            bad = deepcopy(self.ledger)
            bad["editions"][i]["final"]["legs"][j].update(change)
            with self.assertRaisesRegex(ValueError, "Mando"):
                validate_ledger(bad, self.ids)

    def test_identity_and_approval_guards(self):
        bad = deepcopy(self.ledger)
        bad["editions"][4]["final"]["champion"]["club_id"] = "fluminense"
        with self.assertRaisesRegex(ValueError, "produção"):
            validate_ledger(bad, self.ids)
        bad = deepcopy(self.ledger)
        bad["editions"][0]["proposal"]["approved"] = True
        with self.assertRaisesRegex(ValueError, "aprovada"):
            validate_ledger(bad, self.ids)

    def test_source_coverage_cannot_be_promoted(self):
        bad = deepcopy(self.ledger)
        bad["editions"][3]["evidence"]["cbf_coverage"] = "both_legs_and_title"
        with self.assertRaisesRegex(ValueError, "proveniência"):
            validate_ledger(bad, self.ids)
