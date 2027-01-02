import copy,json,unittest
from pathlib import Path
from igfb_agent.serie_c_descent_2009_acceptance import IDS,ARCHIVES,AID,reconcile,load_accepted_c_d_2009
from igfb_agent.public_export import build_public_data
ROOT=Path(__file__).resolve().parents[1]
class C2009Acceptance(unittest.TestCase):
 def setUp(self):
  d=ROOT/'docs/evidence';self.r=json.loads((d/f'{AID}.bin').read_bytes());c=json.loads((ROOT/'config/observatory.json').read_text());self.cat={x['id']:x for x in c['clubs']};self.src={x['id']:x['url'] for x in c['sources']};self.raw=[(d/f'{x}.bin').read_bytes() for x in ARCHIVES]
 def check(self):return reconcile(self.r,self.cat,self.src,*self.raw)
 def test_exact(self):
  self.assertEqual({x.club for x in load_accepted_c_d_2009()},IDS)
 def test_origin_rec_not_recovered(self):
  self.r['origin_rec_recovered']=True
  with self.assertRaises(ValueError):self.check()
 def test_nominal_descents_required(self):
  self.r['destination_rule']['rows'].pop()
  with self.assertRaises(ValueError):self.check()
 def test_group_corrections(self):
  self.r['origin_group_corrections']={}
  with self.assertRaises(ValueError):self.check()
 def test_round_corrections(self):
  self.r['origin_matches'][5]['round']=3
  with self.assertRaises(ValueError):self.check()
 def test_wo_preserved(self):
  next(x for x in self.r['destination_matches'] if x['number']==23)['mandante'][2]=0
  with self.assertRaises(ValueError):self.check()
 def test_goal_difference_tie(self):
  self.r['secondary_origin']['confianca'][7]=12
  with self.assertRaises(ValueError):self.check()
 def test_flapoints_discrepancy(self):
  self.r['destination_exceptions']['flamengo_a3']['rsssf_printed_points']=3
  with self.assertRaises(ValueError):self.check()
 def test_missing_destination(self):
  self.r['destination_matches'].pop()
  with self.assertRaises(ValueError):self.check()
 def test_wrong_identity(self):
  self.cat['mixto']['state']='MS'
  with self.assertRaises(ValueError):self.check()
 def test_public_unchanged(self):
  p=build_public_data(current_year=2026);self.assertEqual(p['manifest.json']['approved_results'],54);self.assertEqual(p['ranking.json']['ranking'],[]);self.assertFalse(p['ranking.json']['publication_authorized'])
  c={x['id']:x for x in p['clubs.json']['clubs']};self.assertEqual(len(c),172)
  for cid in ('mixto','marcilio_dias_sc'):
   self.assertIsNone(c[cid]['score']);self.assertIsNone(c[cid]['crest'])
