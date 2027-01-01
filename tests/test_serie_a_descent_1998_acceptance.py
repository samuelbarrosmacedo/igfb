from dataclasses import replace
from zipfile import ZipFile
import json
import unittest

from igfb_agent.m07_accepted_results_audit import _recognized_outcome
from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_descent_1998_acceptance import (
    ARCHIVE, RECEIPT, ROOT, load_accepted_a_b_1998, reconcile,
)

class HistoricalDescent1998Tests(unittest.TestCase):
    def test_exact_four_and_art9_is_edition_specific(self):
        rows=load_accepted_a_b_1998()
        self.assertEqual([r.club for r in rows],["america_mg","goias","bragantino","america_rn"])
        self.assertTrue(all(r.edition_id=="relegation_a_b:1998" and _recognized_outcome(r) for r in rows))
        self.assertFalse(_recognized_outcome(replace(rows[0],evidence_id="a_regra_de_outra_edicao")))
        self.assertFalse(_recognized_outcome(replace(rows[0],year=1999,edition_id="relegation_a_b:1999")))

    def test_changed_destination_membership_and_identity_rejected(self):
        with ZipFile(ROOT/ARCHIVE) as z: a=z.read("br1998.bin")
        b=(ROOT/"docs/evidence/rsssf-serie-b-1999-original.bin").read_bytes()
        catalog={c["id"]:c["state"] for c in json.loads((ROOT/"config/observatory.json").read_text())["clubs"]}
        d=json.loads((ROOT/RECEIPT).read_text())
        d["rows"][-1]["position_B"]=5
        with self.assertRaisesRegex(ValueError,"divergem"):
            reconcile(d,a,b,catalog)
        d=json.loads((ROOT/RECEIPT).read_text())
        d["crosscheck"]["same_legal_entity"]=True
        with self.assertRaisesRegex(ValueError,"identidade jurídica"):
            reconcile(d,a,b,catalog)

    def test_no_public_results_or_power_added(self):
        data=build_public_data(current_year=2026)
        self.assertEqual(data["manifest.json"]["approved_results"],54)
        self.assertEqual(len(data["clubs.json"]["clubs"]),105)
        self.assertFalse(data["ranking.json"]["publication_authorized"])
        self.assertEqual(data["ranking.json"]["ranking"],[])
