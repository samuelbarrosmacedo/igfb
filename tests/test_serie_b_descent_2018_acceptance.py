import copy
import json
import unittest

from igfb_agent.serie_b_descent_2018_acceptance import AID, CLUBS, EID, ROOT, load_accepted_b_c_2018, reconcile


class SerieBDescent2018Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (ROOT / f"docs/evidence/{AID}.bin").read_bytes()
        cls.receipt = json.loads((ROOT / "docs/evidence/serie-b-descensos-2018-recibo.json").read_bytes())
        cls.catalogue = {club: uf for _, _, club, uf, _ in CLUBS}

    def test_four_internal_results_keep_the_existing_club_identity(self):
        results = load_accepted_b_c_2018()
        self.assertEqual([r.club for r in results], ["paysandu", "sampaio_correa_ma", "juventude", "boa_esporte"])
        self.assertTrue(all((r.edition_id, r.competition, r.outcome, r.evidence_id, r.approved) ==
                            (EID, "relegation_b_c", "relegated", AID, True) for r in results))

    def test_reject_wrong_club_missing_presence_or_different_year(self):
        for key, value in [("uf", "RJ"), ("destination_games", 0), ("destination_registry", 20027)]:
            receipt = copy.deepcopy(self.receipt)
            receipt["rows"][1][key] = value
            with self.assertRaisesRegex(ValueError, "Identidade ou presença"):
                reconcile(receipt, self.raw, self.catalogue)
        receipt = copy.deepcopy(self.receipt)
        receipt["destination_year"] = 2020
        with self.assertRaisesRegex(ValueError, "Escopo"):
            reconcile(receipt, self.raw, self.catalogue)

    def test_reject_unpinned_bytes_and_changed_verified_points(self):
        with self.assertRaisesRegex(ValueError, "hash"):
            reconcile(self.receipt, self.raw + b"\n", self.catalogue)
        receipt = copy.deepcopy(self.receipt)
        receipt["rows"][0]["origin_values"][-1] += 1
        with self.assertRaisesRegex(ValueError, "sete campos"):
            reconcile(receipt, self.raw, self.catalogue)
