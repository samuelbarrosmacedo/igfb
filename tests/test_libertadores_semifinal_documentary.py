from copy import deepcopy
import json
from unittest import TestCase

from igfb_agent.candidates import ROOT
from igfb_agent.libertadores_final_acceptance import load_documentary_accepted_libertadores_finals
from igfb_agent.libertadores_final_review import build_review
from igfb_agent.libertadores_semifinal_documentary import (EARLIER_PATH, EARLIER_YEARS, PATH,
                                                           build_semifinal_review, validate_semifinals)


class LibertadoresSemifinalDocumentaryTest(TestCase):
    def test_context_separates_foreign_clubs_without_promotion(self):
        data = build_semifinal_review()
        self.assertEqual((data["ties_documented"], data["external_context_ties"],
                          data["brazilian_eliminations_documented"]), (10, 7, 4))
        self.assertEqual(data["approved_results"], 0)
        self.assertIs(data["ranking_authorized"], False)
        self.assertEqual(
            [(e["year"], [t["eliminated"] for t in e["ties"] if isinstance(t["eliminated"], str)])
             for e in data["editions"]],
            [(2021, ["atletico_mg"]), (2022, ["palmeiras"]),
             (2023, ["internacional", "palmeiras"]), (2024, []), (2025, [])])
        self.assertEqual(data["editions"][2]["ties"][1]["penalties"], [4, 2])

    def test_rejects_fake_identity_advance_duplicates_and_wrong_penalty(self):
        ledger = json.loads((ROOT / PATH).read_text())
        finals = load_documentary_accepted_libertadores_finals()
        review = {e["edition_id"]: e["final"] for e in build_review()["editions"]}
        catalog = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        for replacement, reason in (
            ({"winner": {"name": "Boca Juniors", "country": "BR"}}, "contexto"),
            ({"winner": "vasco"}, "divergem"),
            ({"winner": "fluminense"}, "repetido"),
            ({"penalties": [2, 4]}, "pênaltis"),
            ({"source_urls": ["https://example.com/libertadores/2023"]}, "Fonte"),
        ):
            edited = deepcopy(ledger)
            edited["editions"][0]["ties"][1].update(replacement)
            with self.subTest(replacement=replacement), self.assertRaisesRegex(ValueError, reason):
                validate_semifinals(edited, finals, review, catalog)


    def test_away_goals_require_the_correct_edition_and_home_leg(self):
        ledger = json.loads((ROOT / EARLIER_PATH).read_text())
        finals = load_documentary_accepted_libertadores_finals()
        review = {e["edition_id"]: e["final"] for e in build_review()["editions"]}
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        for change in ("reverse_home", "unpin_rule", "apply_2022"):
            edited = deepcopy(ledger)
            tie = edited["editions"][0]["ties"][0]
            rule = tie["away_goals_tiebreak"]
            if change == "reverse_home":
                rule["winner_home_leg"] = 2
            elif change == "unpin_rule":
                rule["rule_url"] = "https://example.org/manual"
            else:
                edited["editions"][1]["ties"][0]["away_goals_tiebreak"] = rule
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "Gols fora"):
                validate_semifinals(edited, finals, review, clubs, years=EARLIER_YEARS)
