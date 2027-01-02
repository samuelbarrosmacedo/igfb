import unittest
from igfb_agent.serie_b_context_1989_1990 import ROOT,AID,DEST_AID,IDS,BASE_IDS,ADDITIONAL,OCT28,OCT28_NEW,expected_oct28,expected_addendum,build_context,build_1990,expected_receipt,load_accepted_b_c_1989
from igfb_agent.m07_accepted_results_audit import audit_batch,_recognized_outcome
from igfb_agent.scoring import Result
class B1989ContextTests(unittest.TestCase):
 def test_replay_scope_and_discrepancies(self):
  r=build_context();b=r['origin'];c=r['destination']
  self.assertEqual(sum(g['games'] for g in b['first_phase'].values()),480)
  self.assertEqual(2*sum(len(x) for x in b['knockout_pairs'].values()),62)
  self.assertEqual(len(b['first_phase_differences']),1)
  self.assertEqual(len(b['top32_differences']),3)
  self.assertEqual(b['missing'],['Rio Negro'])
  self.assertEqual(len(b['c1990_matches']['matched']),23)
  self.assertEqual(len(b['c1990_matches']['unmatched']),7)
  self.assertEqual(sum(g['count'] for g in c['groups'].values()),60)
  self.assertEqual(c['differences'],[])
  self.assertEqual({x['club_id'] for x in r['explicit_named_candidates']},BASE_IDS)
 def test_only_named_clubs(self):
  r=load_accepted_b_c_1989();self.assertEqual({x.club for x in r},IDS)
  self.assertEqual(audit_batch([],r,set(IDS))['internal_approved'],11)
  self.assertFalse(_recognized_outcome(Result('fortaleza',1989,'relegation_b_c','relegated',AID,True,'relegation_b_c:1989')))
  self.assertFalse(_recognized_outcome(Result('tuna_luso',1989,'relegation_b_c','relegated',AID,True,'relegation_b_c:1989')))
  with self.assertRaises(ValueError):audit_batch([],r[:1],set(IDS))
 def test_changed_sources_rejected(self):
  e=ROOT/'docs/evidence';b=(e/f'{AID}.bin').read_bytes();c=(e/f'{DEST_AID}.bin').read_bytes();r=build_1990(ROOT)
  with self.assertRaises(ValueError):expected_receipt(b+b' ',c,r)
  with self.assertRaises(ValueError):expected_receipt(b,c+b' ',r)

 def test_adendo_identidades_sem_pontos(self):
  import json
  from igfb_agent.public_export import build_public_data
  cfg=json.loads((ROOT/'config/observatory.json').read_text())
  cat={x['id']:x for x in cfg['clubs']};sources={x['id']:x for x in cfg['sources']}
  receipt=expected_addendum(build_context(),cat,sources)
  self.assertEqual({x['club_id'] for x in receipt['additional_named_candidates']},set(ADDITIONAL))
  cat['esportivo_passos']={**cat['esportivo_passos'],'city':'Bento Gonçalves'}
  with self.assertRaises(ValueError):expected_addendum(build_context(),cat,sources)
  d=build_public_data(current_year=2026)
  cards={x['id']:x for x in d['clubs.json']['clubs']}
  self.assertEqual(len(cards),168)
  for cid in set(ADDITIONAL)|OCT28_NEW:
   self.assertIsNone(cards[cid]['score']);self.assertIsNone(cards[cid]['crest'])
  self.assertEqual(d['manifest.json']['approved_results'],54)
  self.assertFalse(d['ranking.json']['publication_authorized'])

 def test_adendo_28out_identidades_exatas(self):
  import json
  cfg=json.loads((ROOT/'config/observatory.json').read_text())
  cat={x['id']:x for x in cfg['clubs']};sources={x['id']:x for x in cfg['sources']}
  receipt=expected_oct28(build_context(),cat,sources)
  self.assertEqual({x['club_id'] for x in receipt['additional_named_candidates']},set(OCT28))
  cat['colatina_aa']={**cat['colatina_aa'],'official_name':'Colatina Sociedade Esportiva'}
  with self.assertRaises(ValueError):expected_oct28(build_context(),cat,sources)
