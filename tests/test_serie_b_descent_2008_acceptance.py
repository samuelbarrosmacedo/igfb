import json,unittest
from pathlib import Path
from igfb_agent.serie_b_descent_2008_acceptance import AID,IDS,reconcile,reconstruct,load_accepted_b_c_2008
from igfb_agent.public_export import build_public_data
ROOT=Path(__file__).resolve().parents[1]
class B2008Acceptance(unittest.TestCase):
 def setUp(self):
  d=ROOT/'docs/evidence';self.r=json.loads((d/'descenso-b2008-recibo.bin').read_bytes());self.dst=json.loads((d/'cbf-descenso-c2009-recibo.bin').read_bytes());self.cat={x['id']:x for x in json.loads((ROOT/'config/observatory.json').read_text())['clubs']};self.raw=(d/f'{AID}.bin').read_bytes();self.dr=(d/'rsssf-serie-c-2009-original.bin').read_bytes()
 def check(self):return reconcile(self.r,self.dst,self.cat,self.raw,self.dr)
 def test_exact(self):self.assertEqual({x.club for x in load_accepted_b_c_2008()},IDS)
 def test_original_not_recovered(self):
  self.r['origin_rec_original_recovered']=True
  with self.assertRaises(ValueError):self.check()
 def test_missing_collection_not_hidden(self):
  self.r['origin_missing_numbers'].pop()
  with self.assertRaises(ValueError):self.check()
 def test_game_256_correction(self):
  next(x for x in self.r['origin_cbf_partial'] if x['number']==256)['visitante'][2]=0
  with self.assertRaises(ValueError):self.check()
 def test_last_round_required(self):
  self.r['origin_cbf_partial'].pop()
  with self.assertRaises(ValueError):self.check()
 def test_tie_wins_not_guessed(self):
  self.r['secondary_table'][16]['values'][2]=12
  with self.assertRaises(ValueError):self.check()
 def test_primary_destination(self):
  self.dst['origin_matches'].pop()
  with self.assertRaises(ValueError):self.check()
 def test_nondecisive_discrepancy_preserved(self):
  self.r['discrepancy_resolution']['rsssf_table_printed_issues']['America_reconstructed_goals']=[47,52]
  with self.assertRaises(ValueError):self.check()
 def test_no_inference_from_classification_only(self):
  self.r['corroboration']['contemporary_press']['clubs'].pop()
  with self.assertRaises(ValueError):self.check()
 def test_actual_scores(self):
  order,s=reconstruct(self.raw,self.r)
  self.assertEqual(order[-5:],['Fortaleza','Marília','Criciúma','Gama','CRB'])
  self.assertEqual(s['Fortaleza'],[45,38,12,9,17,56,56]);self.assertEqual(s['Criciúma'],[41,38,11,8,19,40,54])
 def test_wrong_uf(self):
  self.cat['marilia_sp']['state']='SC'
  with self.assertRaises(ValueError):self.check()
 def test_public_unchanged(self):
  d=build_public_data(current_year=2026);self.assertEqual(len(d['clubs.json']['clubs']),182);self.assertEqual(d['manifest.json']['approved_results'],54);self.assertEqual(d['ranking.json']['ranking'],[]);self.assertFalse(d['ranking.json']['publication_authorized'])
