import copy,json,unittest
from pathlib import Path
from igfb_agent.serie_c_descent_2010_acceptance import IDS,load_accepted_c_d_2010,reconcile,AID,ARCHIVES
from igfb_agent.public_export import build_public_data
ROOT=Path(__file__).resolve().parents[1]
class C2010Acceptance(unittest.TestCase):
 def setUp(self):
  d=ROOT/'docs/evidence';self.rec=json.loads((d/f'{AID}.bin').read_bytes());c=json.loads((ROOT/'config/observatory.json').read_text());self.cat={x['id']:x for x in c['clubs']};self.sources={x['id']:x['url'] for x in c['sources']};self.raw=[(d/f'{n}.bin').read_bytes() for n in ARCHIVES]
 def check(self,r=None,c=None):return reconcile(r or self.rec,c or self.cat,self.sources,*self.raw)
 def test_exact(self):
  self.assertEqual({x.club for x in load_accepted_c_d_2010()},IDS)
 def test_annulled_fixture_retained(self):
  r=copy.deepcopy(self.rec);r['destination_collected_records']=[x for x in r['destination_collected_records'] if x['number']!=99]
  with self.assertRaises(ValueError):self.check(r)
 def test_replay_not_original(self):
  r=copy.deepcopy(self.rec);r['destination_replacement']['mandante'][2]=4
  with self.assertRaises(ValueError):self.check(r)
 def test_group_number_offset(self):
  r=copy.deepcopy(self.rec);r['destination_group_corrections']['number_160_group']='A8'
  with self.assertRaises(ValueError):self.check(r)
 def test_wrong_identity(self):
  c=copy.deepcopy(self.cat);c['sao_raimundo_pa']['state']='AM'
  with self.assertRaises(ValueError):self.check(c=c)
 def test_crb_discrepancy(self):
  r=copy.deepcopy(self.rec);r['origin_table_discrepancy']['cbf_goals_for']=9
  with self.assertRaises(ValueError):self.check(r)
 def test_no_global_alias(self):
  r=copy.deepcopy(self.rec);r['scoped_name']['no_global_alias']=False
  with self.assertRaises(ValueError):self.check(r)
 def test_origin_missing(self):
  r=copy.deepcopy(self.rec);r['origin_matches'].pop()
  with self.assertRaises(ValueError):self.check(r)
 def test_destination_missing(self):
  r=copy.deepcopy(self.rec);r['destination_collected_records'].pop()
  with self.assertRaises(ValueError):self.check(r)
 def test_public_stays_unranked(self):
  p=build_public_data(current_year=2026);self.assertEqual(p['manifest.json']['approved_results'],54);self.assertEqual(p['ranking.json']['ranking'],[]);self.assertFalse(p['ranking.json']['publication_authorized'])
  cards={x['id']:x for x in p['clubs.json']['clubs']};self.assertEqual(len(cards),113)
  for cid in ('alecrim','sao_raimundo_pa'):self.assertIsNone(cards[cid]['score']);self.assertIsNone(cards[cid]['crest'])
