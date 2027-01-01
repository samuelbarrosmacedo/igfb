from dataclasses import replace
import json
import unittest

from igfb_agent.m07_accepted_results_audit import _recognized_outcome
from igfb_agent.serie_a_placement_1989_acceptance import ROOT, RECEIPT, reconcile, load_accepted_1989_placements
from igfb_agent.serie_a_placement_1989_replay import verify_receipt

class Test1989Acceptance(unittest.TestCase):
    def test_pair(self):
        rows=load_accepted_1989_placements()
        self.assertEqual([(r.club,r.outcome) for r in rows],[("cruzeiro","third"),("botafogo","fourth")])
        self.assertTrue(all(r.approved and _recognized_outcome(r) for r in rows))
        self.assertFalse(_recognized_outcome(replace(rows[0],club="palmeiras")))
        self.assertFalse(_recognized_outcome(replace(rows[0],evidence_id="guessed")))
        self.assertFalse(_recognized_outcome(replace(rows[0],year=1990,edition_id="brasileirao:1990")))
    def test_votes_guard(self):
        r=json.loads((ROOT/RECEIPT).read_text())
        r["contemporary"]["votes"][1]=16
        with self.assertRaises(ValueError):
            reconcile(r,verify_receipt())
