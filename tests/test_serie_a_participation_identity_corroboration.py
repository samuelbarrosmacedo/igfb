import unittest
import json
from copy import deepcopy

from igfb_agent.serie_a_identity_review import build_identity_review
from igfb_agent.serie_a_standings_review import ROOT, build_review
from igfb_agent.serie_a_participation_identity_bridge import build_identity_bridge
from igfb_agent.serie_a_participation_identity_corroboration import (
    RECEIPT, build_corroboration, reconcile_corroboration)


class AdditionalIdentityCorroborationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.candidates=build_identity_review()["rows"]
        cls.tables={t["year"]:t for t in build_review()["tables"]}
        cls.bridge=build_identity_bridge(ROOT,cls.candidates,cls.tables)
        cls.receipt=json.loads((ROOT/RECEIPT).read_bytes())

    def test_scoped_nonoverlapping_completion(self):
        before=deepcopy(self.candidates)
        extra=build_corroboration(ROOT,self.candidates,self.tables,self.bridge)
        self.assertEqual(len(extra),15)
        self.assertFalse(set(extra) & set(self.bridge))
        self.assertEqual(len(extra.keys() | self.bridge.keys()),28)
        self.assertTrue(all(r["participation_approved"] is False for r in extra.values()))
        self.assertEqual(self.candidates,before)

    def test_rejects_wrong_edition_id_or_ledger(self):
        bad=deepcopy(self.receipt)
        bad["sources"]["cbf_2015_figueirense"]["cbf_id"]="20040"
        with self.assertRaisesRegex(ValueError,"ID externo"):
            reconcile_corroboration(ROOT,self.candidates,self.tables,self.bridge,bad)
        bad=deepcopy(self.receipt)
        bad["rows"][0]["source_ids"]=["fpf_2009"]
        with self.assertRaisesRegex(ValueError,"Fonte de identidade"):
            reconcile_corroboration(ROOT,self.candidates,self.tables,self.bridge,bad)
        bad=deepcopy(self.receipt)
        bad["rows"][0]["ledger_sha256"]="0"*64
        with self.assertRaisesRegex(ValueError,"Recibo de presença alterado"):
            reconcile_corroboration(ROOT,self.candidates,self.tables,self.bridge,bad)
        bad=deepcopy(self.receipt)
        bad["rows"].pop()
        with self.assertRaisesRegex(ValueError,"incompleta"):
            reconcile_corroboration(ROOT,self.candidates,self.tables,self.bridge,bad)
