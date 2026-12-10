from copy import deepcopy
import json
from unittest import TestCase

from igfb_agent.candidates import ROOT
from igfb_agent.libertadores_final_acceptance import load_documentary_accepted_libertadores_finals
from igfb_agent.libertadores_final_review import build_review
from igfb_agent.libertadores_semifinal_documentary import PATH, build_semifinal_review, validate_semifinals


class LibertadoresSemifinalDocumentaryTest(TestCase):
    def test_context_separates_foreign_clubs_without_promotion(self):
        data = build_semifinal_review()
        self.assertEqual((data["ties_documented"], data["external_context_ties"],
                          data["brazilian_eliminations_documented"]), (6, 5, 2))
        self.assertEqual(data["approved_results"], 0)
        self.assertIs(data["ranking_authorized"], False)
        self.assertEqual(
            [(e["year"], [t["eliminated"] for t in e["ties"] if isinstance(t["eliminated"], str)])
             for e in data["editions"]],
            [(2023, ["internacional", "palmeiras"]), (2024, []), (2025, [])])
        self.assertEqual(data["editions"][0]["ties"][1]["penalties"], [4, 2])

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
