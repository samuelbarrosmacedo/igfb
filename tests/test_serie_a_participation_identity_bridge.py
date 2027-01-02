import unittest
from copy import deepcopy
from dataclasses import replace

from igfb_agent.serie_a_identity_review import build_identity_review
from igfb_agent.serie_a_standings_review import ROOT, build_review
from igfb_agent.serie_a_participation_identity_bridge import EXPECTED, LOADERS, reconcile_identity_bridge


class IdentityBridgeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.candidates = build_identity_review()["rows"]
        cls.tables = {x["year"]: x for x in build_review()["tables"]}
        cls.accepted = [r for load in LOADERS for r in load(ROOT)]

    def test_exact_scoped_matches_preserve_proposals(self):
        before = deepcopy(self.candidates)
        proof = reconcile_identity_bridge(self.candidates, self.tables, self.accepted)
        self.assertEqual(set(proof), set(EXPECTED))
        self.assertEqual(len(proof),13)
        self.assertEqual(self.candidates,before)
        self.assertNotIn((2009,"gremio_barueri"),proof)
        self.assertNotIn((2007,"figueirense"),proof)
        self.assertNotIn((2013,"nautico"),proof)
        self.assertEqual(proof[2010,"gremio_barueri"]["source_club"],"Grêmio Prudente")

    def test_rejects_changed_name_year_and_wrong_outcome(self):
        altered=deepcopy(self.candidates)
        next(r for r in altered if r["year"]==2010 and r["club_id_candidate"]=="gremio_barueri")["source_club"]="Grêmio"
        with self.assertRaisesRegex(ValueError,"Origem ou identidade"):
            reconcile_identity_bridge(altered,self.tables,self.accepted)
        data=list(self.accepted)
        i=next(i for i,r in enumerate(data) if (r.year,r.club)==(2008,"ipatinga"))
        data[i]=replace(data[i],year=2009,edition_id="relegation_a_b:2009",evidence_id="serie-a-descenso-original-2009")
        with self.assertRaisesRegex(ValueError,"Interseção"):
            reconcile_identity_bridge(self.candidates,self.tables,data)
        data[i]=replace(self.accepted[i],approved=False)
        with self.assertRaisesRegex(ValueError,"Aceite"):
            reconcile_identity_bridge(self.candidates,self.tables,data)
