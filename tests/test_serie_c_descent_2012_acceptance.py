from dataclasses import replace
import json,unittest
from igfb_agent.serie_c_descent_2012_acceptance import ROOT,AID,ARCHIVES,IDS,reconcile,load_accepted_c_d_2012
from igfb_agent.m07_accepted_results_audit import _recognized_outcome,audit_batch
from igfb_agent.public_export import build_public_data

class C2012Acceptance(unittest.TestCase):
 def setUp(self):
  docs=ROOT/'docs/evidence';self.r=json.loads((docs/f'{AID}.bin').read_bytes());self.raw=[(docs/f'{x}.bin').read_bytes() for x in ARCHIVES]
  d=json.loads((ROOT/'config/observatory.json').read_text());self.c={c['id']:c for c in d['clubs']};self.s={s['id']:s['url'] for s in d['sources']}
 def check(self):return reconcile(self.r,self.c,self.s,*self.raw)
 def test_exact_four(self):
  r=load_accepted_c_d_2012();self.assertEqual([x.club for x in r],['salgueiro_pe','guarany_sobral','santo_andre','tupi_mg'])
  self.assertEqual(audit_batch([],r,set(self.c))['internal_approved'],4)
  self.assertFalse(_recognized_outcome(replace(r[0],club='cuiaba')))
  self.assertFalse(_recognized_outcome(replace(r[1],club='guarani')))
 def test_no_partial(self):
  with self.assertRaisesRegex(ValueError,'quatro clubes'):audit_batch([],load_accepted_c_d_2012()[:-1],set(self.c))
 def test_original_count(self):
  self.r['original_match_records'].pop()
  with self.assertRaisesRegex(ValueError,'Cobertura CBF'):self.check()
 def test_placeholder_not_overwritten(self):
  x=next(x for x in self.r['original_match_records'] if x['number']==5);x['mandante']=[20071,'Treze',0]
  with self.assertRaisesRegex(ValueError,'Placeholder'):self.check()
 def test_replacement_required(self):
  self.r['replacement']['match_id']=768979
  with self.assertRaisesRegex(ValueError,'Jogo real'):self.check()
 def test_unavailable_not_silently_official(self):
  self.r['missing_cbf']['http_status']=200
  with self.assertRaisesRegex(ValueError,'Lacuna'):self.check()
 def test_missing_not_candidate(self):
  self.r['missing_cbf']['mandante']=[20121,'Santo André',2]
  with self.assertRaisesRegex(ValueError,'Lacuna'):self.check()
 def test_tiebreak_and_stale_body(self):
  self.r['origin_rule']['tiebreak']=['goals_for','goal_difference','wins']
  with self.assertRaisesRegex(ValueError,'Regulamento'):self.check()
 def test_annex_nominal_origin(self):
  self.r['destination_annex']['rows'][0]['origin']='Estadual'
  with self.assertRaisesRegex(ValueError,'Lista nominal'):self.check()
 def test_score_discrepancy(self):
  x=next(x for x in self.r['original_match_records'] if x['number']==1);x['mandante'][2]+=1
  with self.assertRaisesRegex(ValueError,'placares independentes'):self.check()
 def test_identity_no_homonym(self):
  self.c['guarany_sobral']['city']='Juazeiro do Norte'
  with self.assertRaisesRegex(ValueError,'Identidade Guarany'):self.check()
 def test_destination_independent_metrics(self):
  self.r['destination_secondary']['salgueiro_pe']['values'][1]=7
  with self.assertRaisesRegex(ValueError,'Campanha de destino'):self.check()
 def test_raw_source_hash(self):
  self.raw[1]+=b'X'
  with self.assertRaisesRegex(ValueError,'Hash RSSSF'):self.check()
 def test_public_unchanged(self):
  p=build_public_data(current_year=2026);self.assertEqual(p['manifest.json']['approved_results'],54);self.assertFalse(p['ranking.json']['publication_authorized']);self.assertEqual(p['ranking.json']['ranking'],[])
  c={x['id']:x for x in p['clubs.json']['clubs']};self.assertEqual(len(c),172);self.assertIsNone(c['guarany_sobral']['score']);self.assertIsNone(c['guarany_sobral']['crest'])
