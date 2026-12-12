from copy import deepcopy
import json
import unittest

from igfb_agent.serie_a_descent_2007_acceptance import (
    EVIDENCE_ID, NAMES, RECEIPT, ROOT, build_descent_pilot, build_review,
    load_accepted_a_b_2007, reconcile,
)


class SerieADescent2007Tests(unittest.TestCase):
    def test_destination_regulation_supports_exact_four(self):
        r=load_accepted_a_b_2007()
        self.assertEqual(len(r),4)
        self.assertEqual({x.club for x in r},set(NAMES))
        self.assertTrue(all(x.evidence_id==EVIDENCE_ID and x.edition_id=="relegation_a_b:2007" for x in r))

    def test_refuses_fabricated_origin_regulation_and_wrong_america(self):
        raw=json.loads((ROOT/RECEIPT).read_bytes())
        t=next(x for x in build_review()["tables"] if x["year"]==2007)
        p=next(x for x in build_descent_pilot()["editions"] if x["year"]==2007)
        c={cid:name[1] for cid,name in NAMES.items()}
        wrong=deepcopy(raw);wrong["original_serie_a_regulation_missing"]=False
        with self.assertRaisesRegex(ValueError,"REC original"):
            reconcile(wrong,t,p,c)
        wrong=deepcopy(raw);wrong["destination_fixtures"][0]["teams"]["20030"]="América-MG"
        with self.assertRaisesRegex(ValueError,"Identidade"):
            reconcile(wrong,t,p,c)
