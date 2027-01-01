import copy,json,unittest
from pathlib import Path
from igfb_agent.serie_c_descent_2011_acceptance import IDS,load_accepted_c_d_2011,reconcile,AID,ARCHIVES
from igfb_agent.public_export import build_public_data
ROOT=Path(__file__).resolve().parents[1]
class C2011Acceptance(unittest.TestCase):
 def setUp(self):
  d=ROOT/'docs/evidence';self.rec=json.loads((d/f'{AID}.bin').read_bytes());self.dest=json.loads((d/'cbf-descenso-c2012-recibo.bin').read_bytes());c=json.loads((ROOT/'config/observatory.json').read_text());self.cat={x['id']:x for x in c['clubs']};self.sources={x['id']:x['url'] for x in c['sources']};self.raw=[(d/f'{n}.bin').read_bytes() for n in ARCHIVES]
 def check(self,r=None,c=None,d=None):return reconcile(r or self.rec,c or self.cat,self.sources,*self.raw,d or self.dest)
 def test_exact(self):
  rows=load_accepted_c_d_2011();self.assertEqual({x.club for x in rows},IDS);self.assertEqual(len(rows),4)
 def test_penalty_required(self):
  r=copy.deepcopy(self.rec);r['official_disciplinary']['points']=0
  with self.assertRaises(ValueError):self.check(r)
 def test_rio_branco_not_a_descent(self):
  r=copy.deepcopy(self.rec);r['rio_branco_context']['not_counted_as_sporting_descent']=False
  with self.assertRaises(ValueError):self.check(r)
 def test_source_fixture_missing(self):
  r=copy.deepcopy(self.rec);r['origin_matches'].pop()
  with self.assertRaises(ValueError):self.check(r)
 def test_destination_fixture_missing(self):
  r=copy.deepcopy(self.rec);r['destination_matches'].pop()
  with self.assertRaises(ValueError):self.check(r)
 def test_no_score_change(self):
  r=copy.deepcopy(self.rec);r['origin_matches'][0]['mandante'][2]+=1
  with self.assertRaises(ValueError):self.check(r)
 def test_discrepancy_retained(self):
  r=copy.deepcopy(self.rec);r['origin_table_discrepancy']['chapecoense_cbf_ga']=6
  with self.assertRaises(ValueError):self.check(r)
 def test_identity_not_homonymous(self):
  c=copy.deepcopy(self.cat);c['marilia_sp']['state']='MG'
  with self.assertRaises(ValueError):self.check(c=c)
 def test_annex_no_fake_hash(self):
  r=copy.deepcopy(self.rec);r['destination_annex_cached']['raw_status']='downloaded'
  with self.assertRaises(ValueError):self.check(r)
 def test_public_stays_unranked(self):
  p=build_public_data(current_year=2026);self.assertEqual(p['manifest.json']['approved_results'],54);self.assertEqual(p['ranking.json']['ranking'],[]);self.assertFalse(p['ranking.json']['publication_authorized'])
  cards={x['id']:x for x in p['clubs.json']['clubs']};self.assertEqual(len(cards),107)
  for cid in ('araguaina_to','marilia_sp'):self.assertIsNone(cards[cid]['score']);self.assertIsNone(cards[cid]['crest'])
