import copy,json,unittest
from pathlib import Path
from igfb_agent.serie_b_descent_2011_acceptance import IDS,load_accepted_b_c_2011,reconcile,AID
ROOT=Path(__file__).resolve().parents[1]
class B2011Acceptance(unittest.TestCase):
 def setUp(self):
  d=ROOT/'docs/evidence'
  self.rec=json.loads((d/'descenso-b2011-recibo.json').read_bytes())
  self.dest=json.loads((d/'cbf-descenso-c2012-recibo.bin').read_bytes())
  c=json.loads((ROOT/'config/observatory.json').read_text())
  self.cat={x['id']:x for x in c['clubs']}
  self.raw=(d/f'{AID}.bin').read_bytes()
 def check(self,rec=None,dest=None,cat=None,raw=None):
  return reconcile(rec or self.rec,dest or self.dest,cat or self.cat,raw or self.raw)
 def test_exact_ids(self):
  rows=load_accepted_b_c_2011();self.assertEqual({r.club for r in rows},IDS);self.assertEqual(len(rows),4)
 def test_sanction_required(self):
  r=copy.deepcopy(self.rec);r['sanction']['points']=0
  with self.assertRaises(ValueError):self.check(rec=r)
 def test_no_raw_points_as_adjusted(self):
  r=copy.deepcopy(self.rec);r['official_federation_classification'][18]['values'][0]=29
  with self.assertRaises(ValueError):self.check(rec=r)
 def test_independent_disagreement_not_silenced(self):
  r=copy.deepcopy(self.rec);r['secondary_unadjusted'][2]['values'][0]=26
  with self.assertRaises(ValueError):self.check(rec=r)
 def test_destination_annex_scope(self):
  r=copy.deepcopy(self.rec);r['destination_annex'][0]['origin']='Série D'
  with self.assertRaises(ValueError):self.check(rec=r)
 def test_cbf_receipt_binding(self):
  r=copy.deepcopy(self.dest);r['sources']['origin_rec']['sha256']='0'*64
  with self.assertRaises(ValueError):self.check(dest=r)
 def test_missing_destination_fixture(self):
  r=copy.deepcopy(self.dest);r['missing_cbf']['number']=181
  with self.assertRaises(ValueError):self.check(dest=r)
 def test_uf(self):
  c=copy.deepcopy(self.cat);c['vila_nova_go']['state']='MG'
  with self.assertRaises(ValueError):self.check(cat=c)
 def test_raw_integrity(self):
  with self.assertRaises(ValueError):self.check(raw=self.raw+b'alterado')
