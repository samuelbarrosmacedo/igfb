import copy
from pathlib import Path
import json
import unittest
from zipfile import ZipFile

from igfb_agent.serie_a_descent_1990_1991_acceptance import (
    ARCHIVE, RECEIPT, ROOT, load_accepted_a_b_1990_1991, reconcile,
)


class AtoB1990_1991Tests(unittest.TestCase):
    def test_effective_relegations_only(self):
        actual = load_accepted_a_b_1990_1991()
        self.assertEqual(
            {(r.year, r.club, r.outcome) for r in actual},
            {(1990, "sao_jose_sp", "relegated"), (1990, "inter_limeira", "relegated"),
             (1991, "gremio", "relegated"), (1991, "vitoria", "relegated")},
        )
        self.assertTrue(all(r.approved is True for r in actual))

    def test_same_name_wrong_identity_and_destination_are_rejected(self):
        with ZipFile(ROOT / ARCHIVE) as ar:
            origin = ar.read("br1990.bin")
        dest = Path(ROOT / "docs/evidence/rsssf-serie-b-1991-original.bin").read_bytes()
        receipt = json.loads((ROOT / RECEIPT).read_bytes())["seasons"][0]
        with self.assertRaisesRegex(ValueError, "identidade"):
            reconcile(receipt, origin, dest, {"sao_jose_sp": "RS", "inter_limeira": "SP"})
        with self.assertRaisesRegex(ValueError, "Acervos"):
            reconcile(receipt, origin, dest[:-1], {"sao_jose_sp": "SP", "inter_limeira": "SP"})
        altered = copy.deepcopy(receipt)
        altered["observed"][0]["next_group"] = "Group 6"
        with self.assertRaisesRegex(ValueError, "Recibo de presença"):
            reconcile(altered, origin, dest, {"sao_jose_sp": "SP", "inter_limeira": "SP"})

    def test_regulatory_followup_does_not_publish_1992(self):
        from igfb_agent.m07_accepted_results_audit import _recognized_outcome
        from igfb_agent.scoring import Result
        row = Result("paysandu", 1992, "relegation_a_b", "relegated",
                     "serie-a-descenso-1992-fato-documental", True, "relegation_a_b:1992")
        self.assertFalse(_recognized_outcome(row))

    def test_all_twenty_1992_clubs_played_in_1993(self):
        from igfb_agent.serie_a_participation_1991_1992 import build_review as review_1992
        from igfb_agent.serie_a_participation_1993 import build_review as review_1993

        def participants(review):
            return {(p["match_name"], p["source_uf"], p["source_city"]) for p in review["participants"]}

        old = participants(review_1992(1992))
        new = participants(review_1993())
        self.assertEqual((len(old), len(new), len(new - old)), (20, 32, 12))
        self.assertLessEqual(old, new)
        self.assertIn(("Náutico", "PE", "Recife"), old & new)
        self.assertIn(("Paysandu", "PA", "Belém"), old & new)

    def test_two_distinct_editorial_cards_without_new_public_results(self):
        from igfb_agent.public_export import build_public_data

        data = build_public_data(generated_at="2026-12-12T19:16:00Z")
        cards = {p["id"]: p for p in data["clubs.json"]["clubs"]}
        self.assertEqual(len(cards), 178)
        for club, city in (("sao_jose_sp", "São José dos Campos"), ("inter_limeira", "Limeira")):
            card = cards[club]
            self.assertEqual((card["state"], card["city"], card["crest"], card["score"]), ("SP", city, None, None))
        self.assertEqual(data["manifest.json"]["approved_results"], 54)
        self.assertEqual(data["ranking.json"]["ranking"], [])
        self.assertIs(data["ranking.json"]["publication_authorized"], False)
