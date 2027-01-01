from dataclasses import replace
import json,unittest
from igfb_agent.serie_b_descent_2012_acceptance import ROOT,RECEIPTS,AID,load_accepted_b_c_2012,reconcile
from igfb_agent.m07_accepted_results_audit import _recognized_outcome,audit_batch
from igfb_agent.public_export import build_public_data
class B2012Acceptance(unittest.TestCase):
 def setUp(self):
  docs=ROOT/'docs/evidence';self.r=[json.loads((docs/f).read_bytes()) for f in RECEIPTS]
  d=json.loads((ROOT/'config/observatory.json').read_text());self.c={c['id']:c for c in d['clubs']};self.s={s['id']:s['url'] for s in d['sources']};self.raw=(docs/f'{AID}.bin').read_bytes()
 def check(self):return reconcile(*self.r,self.c,self.s,self.raw)
 def test_four_only(self):
  r=load_accepted_b_c_2012();self.assertEqual([x.club for x in r],['crb','guarani','ipatinga','gremio_barueri'])
  self.assertEqual(audit_batch([],r,set(self.c))['internal_approved'],4)
  self.assertFalse(_recognized_outcome(replace(r[0],club='flamengo')))
  with self.assertRaisesRegex(ValueError,'quatro clubes'):audit_batch([],r[:3],set(self.c))
 def test_inline_rec(self):
  self.r[0]['rule']['inline']=False
  with self.assertRaisesRegex(ValueError,'REC de origem'):self.check()
 def test_annex(self):
  self.r[0]['destination_annex']['clubs'][0]['origin']='Série C'
  with self.assertRaisesRegex(ValueError,'Anexo de destino'):self.check()
 def test_ipatinga_id(self):
  self.r[0]['ipatinga_scope']['cbf_registry_id']=999
  with self.assertRaisesRegex(ValueError,'Identidade histórica'):self.check()
 def test_crb_identity(self):
  self.c['crb']['city']='Arapiraca'
  with self.assertRaisesRegex(ValueError,'Identidade CRB'):self.check()
 def test_wrong_scores(self):
  self.r[0]['origin'][16]['values'][6]+=1
  self.r[0]['origin'][17]['values'][5]+=1
  with self.assertRaisesRegex(ValueError,'Sete métricas'):self.check()
 def test_destination(self):
  t=next(x for x in self.r[1]['origin'] if x['label']=='Crb - AL');t['values'][1]=18
  with self.assertRaisesRegex(ValueError,'Presença C2013'):self.check()
 def test_public_unchanged(self):
  p=build_public_data(current_year=2026);self.assertEqual(p['manifest.json']['approved_results'],54);self.assertFalse(p['ranking.json']['publication_authorized']);self.assertEqual(p['ranking.json']['ranking'],[])
  c={x['id']:x for x in p['clubs.json']['clubs']};self.assertEqual(len(c),107);self.assertIsNone(c['crb']['score']);self.assertIsNone(c['crb']['crest'])
