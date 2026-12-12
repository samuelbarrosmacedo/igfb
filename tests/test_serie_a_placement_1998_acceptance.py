from dataclasses import replace
from zipfile import ZipFile
import json
import unittest

from igfb_agent.m07_accepted_results_audit import _recognized_outcome
from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_placement_1998_acceptance import (
    ARCHIVE, RECEIPT, ROOT, load_accepted_1998_placements, reconcile_1998,
)

class SerieA1998PlacementAcceptanceTests(unittest.TestCase):
    def test_exact_pair_from_art10(self):
        pair=load_accepted_1998_placements()
        self.assertEqual([(r.edition_id,r.club,r.outcome) for r in pair],[
            ("brasileirao:1998","santos","third"),
            ("brasileirao:1998","portuguesa","fourth"),
        ])
        self.assertTrue(all(r.approved and _recognized_outcome(r) for r in pair))

    def test_guard_does_not_authorize_another_edition_or_evidence(self):
        r=load_accepted_1998_placements()[0]
        self.assertFalse(_recognized_outcome(replace(r,evidence_id="guessed-rule")))
        self.assertFalse(_recognized_outcome(replace(r,year=1997,edition_id="brasileirao:1997")))
        self.assertFalse(_recognized_outcome(replace(r,year=1999,edition_id="brasileirao:1999")))

    def test_wrong_stage_order_is_rejected(self):
        d=json.loads((ROOT/RECEIPT).read_text())
        d["regular_stage"].reverse()
        with ZipFile(ROOT/ARCHIVE) as z:
            with self.assertRaisesRegex(ValueError,"ordem inicial"):
                reconcile_1998(d,z.read("br1998.bin"))

    def test_no_public_ranking_or_new_approvals(self):
        data=build_public_data(current_year=2026)
        self.assertEqual(data["manifest.json"]["approved_results"],54)
        self.assertFalse(data["ranking.json"]["publication_authorized"])
        self.assertEqual(data["ranking.json"]["ranking"],[])
