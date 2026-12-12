from copy import deepcopy
import json
import unittest

from igfb_agent.serie_a_descent_2010_2012_acceptance import (
    CLUBS, RECEIPT, ROOT, YEARS, build_descent_pilot, build_review,
    load_accepted_a_b_2010_2012, reconcile,
)


class SerieADescent2010To2012Tests(unittest.TestCase):
    def test_exact_fact_set_no_2013(self):
        rows=load_accepted_a_b_2010_2012()
        self.assertEqual(len(rows),12)
        self.assertEqual({(r.year,r.club) for r in rows},{(y,cid) for y,clubs in CLUBS.items() for cid in clubs})
        self.assertTrue(all(r.outcome=="relegated" and r.edition_id==f"relegation_a_b:{r.year}" for r in rows))

    def test_fails_on_ambiguous_identity_or_wrong_competition(self):
        rec=json.loads((ROOT/RECEIPT).read_bytes())
        t={r["year"]:r for r in build_review()["tables"] if r["year"] in YEARS}
        p={r["year"]:r for r in build_descent_pilot()["editions"] if r["year"] in YEARS}
        ids={cid:v[1] for clubs in CLUBS.values() for cid,v in clubs.items()}
        wrong=deepcopy(rec)
        wrong["editions"][0]["identity_note"]["distinct_from_current_desportivo_prudente"]=False
        with self.assertRaisesRegex(ValueError,"Barueri/Prudente"):
            tuple(reconcile(wrong,t,p,ids))
        wrong=deepcopy(rec)
        wrong["editions"][2]["clubs"][-1]["page_title"]="Gol"
        with self.assertRaisesRegex(ValueError,"presença na Série B"):
            tuple(reconcile(wrong,t,p,ids))
        wrong=deepcopy(rec)
        mineiro=next(c for c in wrong["editions"][1]["clubs"] if c["id"]=="america_mg")
        mineiro["cbf_id"]="20030"
        with self.assertRaisesRegex(ValueError,"identidade"):
            tuple(reconcile(wrong,t,p,ids))
