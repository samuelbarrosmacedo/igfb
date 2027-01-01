import copy,json,unittest
from pathlib import Path
from igfb_agent.serie_b_descent_2010_acceptance import IDS,load_accepted_b_c_2010,reconcile,AID
ROOT=Path(__file__).resolve().parents[1]
class B2010Acceptance(unittest.TestCase):
 def setUp(self):
  d=ROOT/'docs/evidence';self.rec=json.loads((d/'descenso-b2010-recibo.json').read_bytes());self.dest=json.loads((d/'cbf-descenso-c2011-recibo.bin').read_bytes());c=json.loads((ROOT/'config/observatory.json').read_text());self.cat={x['id']:x for x in c['clubs']};self.raw=(d/f'{AID}.bin').read_bytes();self.origin=(d/'rsssf-serie-c-2011-original.bin').read_bytes()
 def check(self,r=None,d=None,c=None,raw=None):return reconcile(r or self.rec,d or self.dest,c or self.cat,raw or self.raw,self.origin)
 def test_exact(self):
  rows=load_accepted_b_c_2010();self.assertEqual({x.club for x in rows},IDS);self.assertEqual(len(rows),4)
 def test_cut(self):
  r=copy.deepcopy(self.rec);r['official_federation_classification'][15],r['official_federation_classification'][16]=r['official_federation_classification'][16],r['official_federation_classification'][15]
  with self.assertRaises(ValueError):self.check(r)
 def test_america_not_mg(self):
  c=copy.deepcopy(self.cat);c['america_rn']['state']='MG'
  with self.assertRaises(ValueError):self.check(c=c)
 def test_nominal_origin(self):
  r=copy.deepcopy(self.rec);r['destination_rec']['rows'][0][1]='MG'
  with self.assertRaises(ValueError):self.check(r)
 def test_fixture_missing(self):
  d=copy.deepcopy(self.dest);d['origin_matches'].pop()
  with self.assertRaises(ValueError):self.check(d=d)
 def test_independent_mismatch(self):
  r=copy.deepcopy(self.rec);r['secondary'][0]['values'][0]=47
  with self.assertRaises(ValueError):self.check(r)
 def test_raw_hash(self):
  with self.assertRaises(ValueError):self.check(raw=self.raw+b'x')
