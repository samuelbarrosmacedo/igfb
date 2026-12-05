import copy
import json
import unittest

from igfb_agent.libertadores_final_review import PATH, ROOT, build_review, validate_ledger
from igfb_agent.public_export import build_public_data


class LibertadoresFinalReviewTest(unittest.TestCase):
    def test_five_finals_nine_claims_and_explicit_extra_time(self):
        report = build_review()
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)
        self.assertEqual(len(report["candidates"]), 9)
        self.assertEqual(sum(c["outcome_claim"] == "champion" for c in report["candidates"]), 5)
        self.assertEqual(sum(c["outcome_claim"] == "runner_up" for c in report["candidates"]), 4)
        expected = [
            (2021, ["palmeiras", "flamengo"], [1, 1], [2, 1], True),
            (2022, ["flamengo", "athletico_pr"], [1, 0], [1, 0], False),
            (2023, ["fluminense"], [1, 1], [2, 1], True),
            (2024, ["botafogo", "atletico_mg"], [3, 1], [3, 1], False),
            (2025, ["flamengo", "palmeiras"], [1, 0], [1, 0], False),
        ]
        self.assertEqual([(row["year"], [c["club_id"] for c in row["claims"]],
                           row["final"]["score_90"], row["final"]["score_final"], row["final"]["extra_time"])
                          for row in report["editions"]], expected)
        self.assertEqual(report["editions"][2]["final"]["external_runner_up"],
                         {"name": "Boca Juniors", "country": "AR"})
        self.assertTrue(all(c["approved"] is False and c["source_archived"] is False
                            for c in report["candidates"]))

    def test_rejects_contradictions_and_external_claim(self):
        ledger = json.loads(PATH.read_text(encoding="utf-8"))
        catalog = json.loads((ROOT / "config/observatory.json").read_text(encoding="utf-8"))
        club_ids = {row["id"] for row in catalog["clubs"]}
        wrong = copy.deepcopy(ledger)
        wrong["editions"][1]["evidence"]["url"] = wrong["editions"][1]["evidence"]["conflicting_reference"]["url"]
        with self.assertRaisesRegex(ValueError, "conflitante"):
            validate_ledger(wrong, club_ids)
        wrong = copy.deepcopy(ledger)
        wrong["editions"][0]["final"]["score_90"] = [2, 1]
        with self.assertRaisesRegex(ValueError, "empate aos 90"):
            validate_ledger(wrong, club_ids)
        wrong = copy.deepcopy(ledger)
        brazilian_claim = wrong["editions"][2]["claims"][0]
        wrong["editions"][2]["claims"].append({**brazilian_claim, "club_id": "boca_juniors",
                                               "outcome_claim": "runner_up"})
        with self.assertRaisesRegex(ValueError, "Papéis"):
            validate_ledger(wrong, club_ids | {"boca_juniors"})
        wrong = copy.deepcopy(ledger)
        wrong["editions"].insert(1, copy.deepcopy(wrong["editions"][1]))
        with self.assertRaisesRegex(ValueError, "edições"):
            validate_ledger(wrong, club_ids)

    def test_public_export_invariant(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        build_review()
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertIs(before["ranking.json"]["publication_authorized"], False)
        self.assertFalse(any(row["id"].startswith(("libertadores:", "copa_do_brasil:"))
                             for row in before["observatory.json"]["editions"]))
