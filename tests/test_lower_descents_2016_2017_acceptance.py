from dataclasses import replace
import copy
import json
import unittest
from igfb_agent.lower_descents_2016_2017_acceptance import (
    ARCHIVE,RECEIPTS,ROOT,load_accepted_lower_2016_2017,reconcile
)
from igfb_agent.m07_accepted_results_audit import _recognized_outcome,audit_batch
from igfb_agent.public_export import build_public_data

class LowerDescents1617Test(unittest.TestCase):
    def setUp(self):
        docs=ROOT/'docs/evidence'
        self.receipts=[json.loads((docs/f).read_text()) for f in RECEIPTS]
        cat=json.loads((ROOT/'config/observatory.json').read_text())
        self.clubs={c['id']:c for c in cat['clubs']}
        self.sources={s['id']:s['url'] for s in cat['sources']}
        self.raw={k:(docs/(v[0]+'.bin')).read_bytes() for k,v in ARCHIVE.items()}
    def check(self):
        return reconcile(*self.receipts,self.clubs,self.sources,self.raw)
    def test_complete_four_lots(self):
        rows=load_accepted_lower_2016_2017()
        self.assertEqual(len(rows),16)
        self.assertTrue(all(r.approved and _recognized_outcome(r) for r in rows))
        self.assertEqual(audit_batch([],rows,set(self.clubs))['internal_approved'],16)
        self.assertEqual([r.club for r in rows],['joinville','tupi_mg','bragantino','sampaio_correa_ma','america_rn','river_pi','portuguesa','guaratingueta','luverdense','santa_cruz','abc_rn','nautico','moto_club','asa','macae_efc','mogi_mirim'])
        self.assertNotIn('ituano',{r.club for r in rows})
    def test_origin_rule_not_wrong_edition(self):
        self.receipts[2]['rules']['b2017']['article']=10
        with self.assertRaisesRegex(ValueError,'Regra'):self.check()
    def test_source_group_mutation(self):
        self.receipts[0]['standings']['c2016'][8]['group']='B'
        with self.assertRaisesRegex(ValueError,'originária'):self.check()
    def test_original_vs_independent_metrics(self):
        self.receipts[0]['standings']['b2016'][18]['values'][-1]=52
        with self.assertRaisesRegex(ValueError,'Sete métricas'):self.check()
    def test_origin_ids_not_interchangeable(self):
        self.receipts[4]['candidate_cbf_ids']['River/PI']=20030
        with self.assertRaisesRegex(ValueError,'Identidade CBF'):self.check()
    def test_withdrawal_requires_original_rule(self):
        self.receipts[2]['withdrawal']['rule_note']['anchor']='No proof'
        with self.assertRaisesRegex(ValueError,'Exceção oficial'):self.check()
    def test_no_invented_guaratingueta_participation(self):
        self.receipts[1]['d2017']['games']['guaratingueta']=self.receipts[1]['d2017']['games']['ituano']
        with self.assertRaisesRegex(ValueError,'Exceção de desistência'):self.check()
    def test_missing_destination_2018(self):
        self.receipts[1]['d2018'].pop()
        with self.assertRaisesRegex(ValueError,'Lotes de destino'):self.check()
    def test_wrong_destination_registry(self):
        self.receipts[1]['c2018']['rows'][0]['links']=['/futebol-brasileiro/times/campeonato-brasileiro/serie-c/2018/1222/999']
        with self.assertRaisesRegex(ValueError,'Presença C2018'):self.check()
    def test_wrong_canonical_identity(self):
        self.clubs['river_pi']['state']='RN'
        with self.assertRaisesRegex(ValueError,'Clube canônico'):self.check()
    def test_moto_historical_keys_preserved(self):
        self.receipts[2]['identities'][2]['prior_scoped_keys']=['moto_club']
        with self.assertRaisesRegex(ValueError,'Escopos históricos'):self.check()
    def test_no_forged_or_tampered_approval(self):
        row=load_accepted_lower_2016_2017()[0]
        self.assertFalse(_recognized_outcome(replace(row,club='flamengo')))
        self.assertFalse(_recognized_outcome(replace(row,year=2017,edition_id='relegation_b_c:2017')))
        self.raw['b2016']+=b'X'
        with self.assertRaisesRegex(ValueError,'Hash RSSSF'):self.check()
    def test_public_scope_unchanged(self):
        p=build_public_data(current_year=2026)
        self.assertEqual(p['manifest.json']['approved_results'],54)
        self.assertFalse(p['ranking.json']['publication_authorized'])
        self.assertEqual(p['ranking.json']['ranking'],[])
        clubs={c['id']:c for c in p['clubs.json']['clubs']}
        self.assertEqual(len(clubs),104)
        for key in ('river_pi','guaratingueta','moto_club','asa'):
            self.assertIsNone(clubs[key].get('crest'));self.assertIsNone(clubs[key].get('score'))
        self.assertNotIn('moto_club_ma',clubs)
