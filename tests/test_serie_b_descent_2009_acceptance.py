import copy,json,unittest
from pathlib import Path
from igfb_agent.serie_b_descent_2009_acceptance import AID,IDS,reconcile,reconstruct,load_accepted_b_c_2009
from igfb_agent.public_export import build_public_data
ROOT=Path(__file__).resolve().parents[1]
class B2009Acceptance(unittest.TestCase):
 def setUp(self):
  d=ROOT/'docs/evidence';self.r=json.loads((d/'descenso-b2009-recibo.json').read_bytes());self.dst=json.loads((d/'cbf-descenso-c2010-recibo.bin').read_bytes());self.cat={x['id']:x for x in json.loads((ROOT/'config/observatory.json').read_text())['clubs']};self.raw=(d/f'{AID}.bin').read_bytes();self.dr=(d/'rsssf-serie-c-2010-original.bin').read_bytes()
 def check(self):return reconcile(self.r,self.dst,self.cat,self.raw,self.dr)
 def test_exact(self):
  self.assertEqual({x.club for x in load_accepted_b_c_2009()},IDS)
 def test_source_rule_not_original(self):
  self.r['origin_rec_recovered']=True
  with self.assertRaises(ValueError):self.check()
 def test_printed_typo_not_valid(self):
  self.r['secondary']['juventude'][1]=47
  with self.assertRaises(ValueError):self.check()
 def test_origin_final_round(self):
  self.r['origin_final_round'][0]['visitante'][2]=2
  with self.assertRaises(ValueError):self.check()
 def test_wrong_uf(self):
  self.cat['abc_rn']['state']='PB'
  with self.assertRaises(ValueError):self.check()
 def test_destination_rule_required(self):
  self.r['destination_rule']['rows'].pop()
  with self.assertRaises(ValueError):self.check()
 def test_source_hash_bound(self):
  self.raw+=b'x'
  with self.assertRaises(ValueError):self.check()
 def test_all_fixtures_and_limit(self):
  order,stats,last=reconstruct(self.raw)
  self.assertEqual(order[-5:],['América','Juventude','Fortaleza','Campinense','ABC'])
  self.assertEqual(stats['Duque de Caxias'][6],55)
  self.assertEqual(len(last),10)
 def test_public_unchanged(self):
  d=build_public_data(current_year=2026)
  self.assertEqual(len(d['clubs.json']['clubs']),182)
  self.assertEqual(d['manifest.json']['approved_results'],54)
  self.assertEqual(d['ranking.json']['ranking'],[])
  self.assertFalse(d['ranking.json']['publication_authorized'])
