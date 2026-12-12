from copy import deepcopy
import json
import unittest

from igfb_agent.serie_a_descent_2018_acceptance import (
    CLUBS, RECEIPT, ROOT, build_descent_pilot, build_review, load_accepted_a_b_2018, reconcile,
)


class SerieADescent2018Tests(unittest.TestCase):
    def test_accepts_only_the_four_transitions(self):
        rows = load_accepted_a_b_2018()
        self.assertEqual({row.club for row in rows}, set(CLUBS))
        self.assertEqual({(row.edition_id,row.outcome) for row in rows}, {("relegation_a_b:2018","relegated")})

    def test_does_not_treat_match_presence_as_table_or_normalize_positions(self):
        raw = json.loads((ROOT/RECEIPT).read_bytes())
        source = next(t for t in build_review()["tables"] if t["year"] == 2018)
        pilot = next(t for t in build_descent_pilot()["editions"] if t["year"] == 2018)
        ids = {cid: c[2] for cid,c in CLUBS.items()}
        wrong = deepcopy(raw)
        wrong["destination_evidence"][0]["final_position"] = 2
        with self.assertRaisesRegex(ValueError, "não colocação"):
            reconcile(wrong, source, pilot, ids)
        wrong = deepcopy(raw)
        wrong["classification_cbf"][1][3] = 42
        with self.assertRaisesRegex(ValueError, "identidade"):
            reconcile(wrong, source, pilot, ids)
        wrong = deepcopy(raw)
        wrong["administrative_scope"] = "sanção causou descenso"
        with self.assertRaisesRegex(ValueError, "apenas a transição"):
            reconcile(wrong, source, pilot, ids)
