from dataclasses import replace
import json
import unittest

from igfb_agent.lower_descents_2013_2014_acceptance import ARCHIVE,RECEIPTS,ROOT,load_accepted_lower_2013_2014,reconcile
from igfb_agent.m07_accepted_results_audit import _recognized_outcome,audit_batch
from igfb_agent.public_export import build_public_data

class LowerDescents1314Test(unittest.TestCase):
 def setUp(self):
  docs=ROOT/'docs/evidence';self.rec=[json.loads((docs/f).read_text()) for f in RECEIPTS]
  cat=json.loads((ROOT/'config/observatory.json').read_text());self.clubs={c['id']:c for c in cat['clubs']};self.sources={s['id']:s['url'] for s in cat['sources']}
  self.raw={k:(docs/(v[0]+'.bin')).read_bytes() for k,v in ARCHIVE.items()}
 def check(self):return reconcile(*self.rec,self.clubs,self.sources,self.raw)
 def test_three_complete_lots(self):
  rows=load_accepted_lower_2013_2014()
  self.assertEqual(len(rows),12)
  self.assertEqual([r.club for r in rows],['guaratingueta','paysandu','sao_caetano','asa','america_rn','icasa','vila_nova_go','portuguesa','treze_pb','crac','sao_caetano','duque_de_caxias'])
  self.assertTrue(all(r.approved and _recognized_outcome(r) for r in rows))
  self.assertEqual(audit_batch([],rows,set(self.clubs))['internal_approved'],12)
  self.assertFalse(_recognized_outcome(replace(rows[8],year=2013,edition_id='relegation_c_d:2013')))
  self.assertFalse(_recognized_outcome(replace(rows[0],year=2012,edition_id='relegation_b_c:2012')))
 def test_no_forged_identity(self):
  self.clubs['crac']['official_name']='CRAC SAF'
  with self.assertRaisesRegex(ValueError,'Identidade federativa'):self.check()
 def test_origin_rule(self):
  self.rec[0]['rules']['c2014']['article']=10
  with self.assertRaisesRegex(ValueError,'Regra'):self.check()
 def test_penalty(self):
  self.rec[0]['crac_sanction']['points']=0
  with self.assertRaisesRegex(ValueError,'Sanção CRAC'):self.check()
 def test_interim_exclusion(self):
  self.rec[0]['icasa_interim_exclusion']['final']='exclusion'
  with self.assertRaisesRegex(ValueError,'Decisão final Icasa'):self.check()
 def test_orig_vs_independent(self):
  self.rec[0]['official']['b2013']['rows'][16]['values'][-1]+=1
  with self.assertRaisesRegex(ValueError,'Sete métricas'):self.check()
 def test_old_b2014_normalized_archive(self):
  self.raw['b2014']+=b'X'
  with self.assertRaisesRegex(ValueError,'Hash de fonte'):self.check()
 def test_c2014_missing_destination(self):
  self.rec[0]['d2015']['games']['crac'].pop()
  with self.assertRaisesRegex(ValueError,'Partidas D2015'):self.check()
 def test_wrong_c2015_team(self):
  t=next(r for r in self.rec[1]['standings']['c2015'] if r['club_uf']=='Icasa - CE');t['club_uf']='Other'
  with self.assertRaisesRegex(ValueError,'Participação Série C'):self.check()
 def test_no_incomplete_batch(self):
  rows=load_accepted_lower_2013_2014()
  with self.assertRaisesRegex(ValueError,'quatro clubes'):audit_batch([],rows[:-1],set(self.clubs))
 def test_public_scope_unchanged(self):
  p=build_public_data(current_year=2026);self.assertEqual(p['manifest.json']['approved_results'],54)
  self.assertFalse(p['ranking.json']['publication_authorized']);self.assertEqual(p['ranking.json']['ranking'],[])
  cards={c['id']:c for c in p['clubs.json']['clubs']};self.assertEqual(len(cards),111)
  for cid in ('crac','duque_de_caxias'):
   self.assertIsNone(cards[cid]['crest']);self.assertIsNone(cards[cid]['score'])
