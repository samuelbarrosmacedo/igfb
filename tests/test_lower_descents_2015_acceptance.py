"""Independent RSSSF archive + official CBF original + identity gates."""
import copy
from dataclasses import replace
import json
from pathlib import Path
import unittest
from igfb_agent.lower_descents_2015_acceptance import (
    AID_B,AID_C,RECEIPTS,ROOT,load_accepted_lower_2015,reconcile
)
from igfb_agent.m07_accepted_results_audit import _recognized_outcome,audit_batch
from igfb_agent.public_export import build_public_data

class Descent2015Tests(unittest.TestCase):
    def setUp(self):
        docs=ROOT/'docs/evidence'
        self.receipts=[json.loads((docs/f).read_text()) for f in RECEIPTS]
        catalog=json.loads((ROOT/'config/observatory.json').read_text())
        self.clubs={c['id']:c for c in catalog['clubs']};self.sources={s['id']:s['url'] for s in catalog['sources']}
        self.raw_b=(docs/f'{AID_B}.bin').read_bytes();self.raw_c=(docs/f'{AID_C}.bin').read_bytes()
    def check(self):
        return reconcile(*self.receipts,self.clubs,self.sources,self.raw_b,self.raw_c)
    def test_exact_complete_batches(self):
        rows=load_accepted_lower_2015()
        self.assertEqual([x.club for x in rows],['macae_efc','abc_rn','boa_esporte','mogi_mirim','aguia_de_maraba','icasa','madureira','caxias'])
        self.assertTrue(all(x.approved and x.year==2015 and _recognized_outcome(x) for x in rows))
        self.assertEqual(audit_batch([],rows,set(self.clubs))['internal_approved'],8)
    def test_no_inference_2014_or_2016(self):
        row=load_accepted_lower_2015()[0]
        self.assertFalse(_recognized_outcome(replace(row,year=2014,edition_id='relegation_b_c:2014')))
        self.assertFalse(_recognized_outcome(replace(row,year=2016,edition_id='relegation_b_c:2016')))
        self.assertFalse(_recognized_outcome(replace(row,evidence_id=AID_C)))
        self.assertFalse(_recognized_outcome(replace(row,club="flamengo")))
    def test_no_missing_identity(self):
        del self.clubs['icasa']
        with self.assertRaisesRegex(ValueError,'Clube canônico'):self.check()
    def test_identity_wrong_federation(self):
        self.receipts[3]['rows'][0]['cbf_registry_id_candidate']=1
        with self.assertRaisesRegex(ValueError,'Identidade federativa'):self.check()
    def test_identity_wrong_state(self):
        self.clubs['caxias']['state']='RJ'
        with self.assertRaisesRegex(ValueError,'Clube canônico'):self.check()
    def test_wrong_origin_metrics(self):
        self.receipts[0]['standings']['c2015'][8]['values'][0]+=1
        with self.assertRaisesRegex(ValueError,'Sete métricas'):self.check()
    def test_missing_destination(self):
        self.receipts[0]['d2016_destination_matches'].pop()
        with self.assertRaisesRegex(ValueError,'Presença D2016'):self.check()
    def test_no_tampered_archive(self):
        self.raw_b+=b'X'
        with self.assertRaisesRegex(ValueError,'Hash RSSSF'):self.check()
    def test_no_ranking_or_public_acceptance(self):
        d=build_public_data(current_year=2026)
        self.assertEqual(d['manifest.json']['approved_results'],54)
        self.assertFalse(d['ranking.json']['publication_authorized']);self.assertEqual(d['ranking.json']['ranking'],[])
        # Five identities are editorial only; no crest or points added.
        clubs={c['id']:c for c in d['clubs.json']['clubs']}
        for key in ('macae_efc','mogi_mirim','aguia_de_maraba','icasa','caxias'):
            self.assertIn(key,clubs);self.assertIsNone(clubs[key].get('crest'))
