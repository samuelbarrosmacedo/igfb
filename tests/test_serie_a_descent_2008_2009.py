from copy import deepcopy
import json
import unittest

from igfb_agent.serie_a_descent_2008_2009_acceptance import (
    CLUBS, RECEIPT, ROOT, YEARS, build_descent_pilot, build_review,
    load_accepted_a_b_2008_2009, reconcile,
)


class SerieADescent2008To2009Tests(unittest.TestCase):
    def test_exact_club_events(self):
        rows=load_accepted_a_b_2008_2009()
        self.assertEqual(len(rows),8)
        self.assertEqual({(r.year,r.club) for r in rows},{(y,cid) for y,clubs in CLUBS.items() for cid in clubs})
        self.assertTrue(all(r.outcome=="relegated" and r.edition_id==f"relegation_a_b:{r.year}" for r in rows))

    def test_requires_tournament_and_code_instead_of_guessing_from_slug(self):
        raw=json.loads((ROOT/RECEIPT).read_bytes())
        t={r["year"]:r for r in build_review()["tables"] if r["year"] in YEARS}
        p={r["year"]:r for r in build_descent_pilot()["editions"] if r["year"] in YEARS}
        ids={cid:v[1] for clubs in CLUBS.values() for cid,v in clubs.items()}
        wrong=deepcopy(raw)
        wrong["editions"][1]["clubs"][-1]["page_title"]="Série A ㆍ 2010"
        with self.assertRaisesRegex(ValueError,"presença na Série B"):
            tuple(reconcile(wrong,t,p,ids))
        wrong=deepcopy(raw)
        wrong["editions"][0]["clubs"][-1]["cbf_id"]="20121"
        with self.assertRaisesRegex(ValueError,"identidade"):
            tuple(reconcile(wrong,t,p,ids))
