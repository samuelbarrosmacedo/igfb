from copy import deepcopy
import json
import unittest

from igfb_agent.serie_a_descent_2014_2017_acceptance import (
    CLUBS, RECEIPT, ROOT, YEARS, build_descent_pilot, build_review,
    load_accepted_a_b_2014_2017, reconcile,
)


class SerieADescent2014To2017Tests(unittest.TestCase):
    def test_exactly_four_per_year_not_public(self):
        accepted=load_accepted_a_b_2014_2017()
        self.assertEqual(len(accepted),16)
        self.assertEqual({(r.year,r.club) for r in accepted},{(y,cid) for y,clubs in CLUBS.items() for cid in clubs})
        self.assertTrue(all(r.outcome=="relegated" and r.edition_id==f"relegation_a_b:{r.year}" for r in accepted))

    def test_declines_ambiguous_registry_or_inferred_position(self):
        rec=json.loads((ROOT/RECEIPT).read_bytes())
        t={r["year"]:r for r in build_review()["tables"] if r["year"] in YEARS}
        p={r["year"]:r for r in build_descent_pilot()["editions"] if r["year"] in YEARS}
        catalogue={cid:v[1] for clubs in CLUBS.values() for cid,v in clubs.items()}
        stage=deepcopy(rec)
        stage["editions"][-1]["clubs"][-1]["cbf_id"]="20007"
        with self.assertRaisesRegex(ValueError,"identidade"):
            tuple(reconcile(stage,t,p,catalogue))
        wrong=deepcopy(rec)
        wrong["editions"][0]["clubs"][0]["position_confirmed"]=9
        with self.assertRaisesRegex(ValueError,"escopo"):
            tuple(reconcile(wrong,t,p,catalogue))
        wrong=deepcopy(rec)
        wrong["editions"][1]["corroboration"]["clubs"].pop()
        with self.assertRaisesRegex(ValueError,"fontes institucionais"):
            tuple(reconcile(wrong,t,p,catalogue))
