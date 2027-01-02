from dataclasses import replace
import json
import unittest
from igfb_agent.serie_c_descent_2013_acceptance import ROOT,RECEIPTS,RSSSF_AID,IDS,load_accepted_c_d_2013,reconcile
from igfb_agent.lower_descents_2013_2014_acceptance import load_accepted_c_d_2014
from igfb_agent.serie_c_descent_2018_acceptance import load_accepted_c_d_2018
from igfb_agent.m07_accepted_results_audit import _recognized_outcome,audit_batch
from igfb_agent.public_export import build_public_data

class C2013Acceptance(unittest.TestCase):
 def setUp(self):
  docs=ROOT/'docs/evidence';self.r=[json.loads((docs/f).read_bytes()) for f in RECEIPTS]
  d=json.loads((ROOT/'config/observatory.json').read_text());self.c={c['id']:c for c in d['clubs']};self.s={s['id']:s['url'] for s in d['sources']};self.raw=(docs/f'{RSSSF_AID}.bin').read_bytes()
 def check(self):return reconcile(*self.r,self.c,self.s,self.raw)
 def test_exact_five(self):
  r=load_accepted_c_d_2013();self.assertEqual(len(r),5);self.assertEqual({x.club for x in r},IDS)
  self.assertEqual(audit_batch([],r,set(self.c))['internal_approved'],5)
  self.assertFalse(_recognized_outcome(replace(r[0],club='crac')))
 def test_normal_four_remain_required(self):
  self.assertEqual(len(load_accepted_c_d_2014()),4)
  r=load_accepted_c_d_2018()
  self.assertEqual(len(r),4)
  with self.assertRaisesRegex(ValueError,'quatro clubes'):audit_batch([],[*r,replace(r[0],club='flamengo')],set(self.c))
 def test_partial_exception_denied(self):
  with self.assertRaisesRegex(ValueError,'quatro clubes'):audit_batch([],load_accepted_c_d_2013()[:-1],set(self.c))
 def test_wrong_count(self):
  self.r[0]['exception']['effective_descents']=4
  with self.assertRaisesRegex(ValueError,'Exceção de cinco'):self.check()
 def test_wrong_annex(self):
  self.r[0]['exception']['annex'][0]['label']='CRAC'
  with self.assertRaisesRegex(ValueError,'Anexo A'):self.check()
 def test_wrong_admin_identity(self):
  self.r[0]['administrative']['cbf_registry_id']=999
  with self.assertRaisesRegex(ValueError,'administrativa'):self.check()
 def test_wrong_retention(self):
  self.r[1]['official']['c2014']['rows'][-1]['club_uf']='C.r.a.c. - GO *'
  with self.assertRaisesRegex(ValueError,'Retenção'):self.check()
 def test_crac_not_dest(self):
  self.r[0]['destination']['crac']=[self.r[0]['destination']['ipatinga'][0]]
  with self.assertRaisesRegex(ValueError,'CRAC indevidamente'):self.check()
 def test_rio_branco_extra_group(self):
  self.r[0]['destination']['rio_branco_ac'].pop()
  with self.assertRaisesRegex(ValueError,'Presença'):self.check()
 def test_cbf_match_inconsistent(self):
  game=next(g for g in self.r[0]['destination']['ipatinga'] if g['number']==127);game['score']=[5,2]
  with self.assertRaisesRegex(ValueError,'Vínculo do jogo'):self.check()
 def test_wrong_uf(self):
  self.c['rio_branco_ac']['state']='ES'
  with self.assertRaisesRegex(ValueError,'Identidade canônica'):self.check()
 def test_public_unchanged(self):
  p=build_public_data(current_year=2026);self.assertEqual(p['manifest.json']['approved_results'],54);self.assertFalse(p['ranking.json']['publication_authorized']);self.assertEqual(p['ranking.json']['ranking'],[])
  cards={c['id']:c for c in p['clubs.json']['clubs']};self.assertEqual(len(cards),168)
  for cid in ('baraunas_rn','rio_branco_ac'):
   self.assertIsNone(cards[cid]['score']);self.assertIsNone(cards[cid]['crest'])
