import copy
import json
import unittest

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_c_descent_2018_acceptance import AID, CLUBS, EID, ROOT, load_accepted_c_d_2018, reconcile


class SerieCDescent2018Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (ROOT / f"docs/evidence/{AID}.bin").read_bytes()
        cls.receipt = json.loads((ROOT / "docs/evidence/serie-c-descensos-2018-recibo.json").read_bytes())
        cls.catalogue = {x[4]: x[3] for x in CLUBS}

    def test_same_year_group_coordinate_is_canonical(self):
        items = load_accepted_c_d_2018()
        self.assertEqual([x.club for x in items], ["juazeirense_ba", "salgueiro_pe", "tupi_mg", "joinville"])
        self.assertTrue(all((x.edition_id, x.competition, x.outcome, x.evidence_id, x.approved) ==
                            (EID, "relegation_c_d", "relegated", AID, True) for x in items))

    def test_group_and_fixture_coordinates_are_not_interchangeable(self):
        for i, key, bad in [(0, "group", "B"), (2, "destination_group", "A17"),
                            (1, "first_phase_match_ids", [813631]*6)]:
            receipt = copy.deepcopy(self.receipt)
            receipt["rows"][i][key] = bad
            with self.assertRaises(ValueError):
                reconcile(receipt, self.raw, self.catalogue)

    def test_four_rows_require_authentic_source_and_exact_bottom_two(self):
        with self.assertRaisesRegex(ValueError, "hash"):
            reconcile(self.receipt, self.raw+b"\n", self.catalogue)
        receipt = copy.deepcopy(self.receipt)
        receipt["rows"][2]["origin_values"][0] -= 1
        with self.assertRaisesRegex(ValueError, "Classificação"):
            reconcile(receipt, self.raw, self.catalogue)

    def test_three_new_public_cards_have_no_points_crest_or_relegation(self):
        data = build_public_data(current_year=2026)
        cards = {x["id"]: x for x in data["clubs.json"]["clubs"]}
        self.assertEqual(len(cards), 114)
        for club, uf, city in (("juazeirense_ba", "BA", "Juazeiro"),
                               ("salgueiro_pe", "PE", "Salgueiro"),
                               ("tupi_mg", "MG", "Juiz de Fora")):
            c = cards[club]
            self.assertEqual((c["state"], c["city"], c["score"], c["crest"], c["relegations"]),
                             (uf, city, None, None, None))
        authored = {"cbf-juazeirense-ba-serie-d-2019", "cbf-salgueiro-pe-serie-d-2019", "cbf-tupi-mg-serie-d-2019"}
        catalogue = json.loads((ROOT / "config/observatory.json").read_text())
        refs = {x["id"]: x["checked_on"] for x in catalogue["sources"] if x["id"] in authored}
        self.assertEqual(refs, dict.fromkeys(authored, "2026-12-12"))
        self.assertEqual(data["manifest.json"]["approved_results"], 54)
        self.assertFalse(data["ranking.json"]["publication_authorized"])
        self.assertEqual(data["ranking.json"]["ranking"], [])
