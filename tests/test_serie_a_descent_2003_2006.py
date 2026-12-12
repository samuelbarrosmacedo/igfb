from copy import deepcopy
import json
import unittest

from igfb_agent.serie_a_descent_2003_2006_acceptance import (
    CLUBS, RECEIPT, ROOT, YEARS, build_descent_pilot, build_review,
    load_accepted_a_b_2003_2006, reconcile,
)


class SerieADescent2003To2006Tests(unittest.TestCase):
    def test_exact_events_14_not_16(self):
        rows=load_accepted_a_b_2003_2006()
        self.assertEqual(len(rows),14)
        self.assertEqual({(r.year,r.club) for r in rows},{(y,cid) for y,clubs in CLUBS.items() for cid in clubs})
        self.assertEqual({r.club for r in rows if r.year==2003},{"fortaleza","bahia"})

    def test_rejects_four_in_2003_or_missing_destination_document(self):
        raw=json.loads((ROOT/RECEIPT).read_bytes())
        t={r["year"]:r for r in build_review()["tables"] if r["year"] in YEARS}
        p={r["year"]:r for r in build_descent_pilot()["editions"] if r["year"] in YEARS}
        ids={cid:v[1] for clubs in CLUBS.values() for cid,v in clubs.items()}
        wrong=deepcopy(raw)
        wrong["seasons"][0]["relegation_count"]=4
        with self.assertRaisesRegex(ValueError,"quantidade correta"):
            tuple(reconcile(wrong,t,p,ids))
        wrong=deepcopy(raw)
        wrong["seasons"][3]["presence"][0]["fixture"]["title"]="Série A ㆍ 2007"
        with self.assertRaisesRegex(ValueError,"ficha CBF"):
            tuple(reconcile(wrong,t,p,ids))
