import copy,json,unittest
from dataclasses import replace
from itertools import combinations
from igfb_agent.serie_b_descent_2003_acceptance import ROOT,AID,DEST_AID,IDS,RECEIPT,reconcile,load_accepted_b_c_2003
from igfb_agent.serie_b_2003_archive import replay_origin,replay_destination,ADJUSTMENTS
from igfb_agent.m07_accepted_results_audit import audit_batch
from igfb_agent.public_export import build_public_data

class Descents2003Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=ROOT/'docs/evidence';cls.receipt=json.loads((p/RECEIPT).read_text())
  cls.raw=(p/f'{AID}.bin').read_bytes();cls.dest=(p/f'{DEST_AID}.bin').read_bytes()
  cfg=json.loads((ROOT/'config/observatory.json').read_text());cls.cat={c['id']:c for c in cfg['clubs']}
 def test_exact_two(self):
  rs=load_accepted_b_c_2003()
  self.assertEqual({r.club for r in rs},IDS);self.assertEqual(len(rs),2)
  self.assertEqual(audit_batch([],rs,set(self.cat))['internal_approved'],2)
  for invalid in (rs[:1],rs[:1]+(replace(rs[1],club='ceara'),),tuple(replace(r,year=2002) for r in rs)):
   with self.assertRaises(ValueError):audit_batch([],invalid,set(self.cat))
 def test_cut_invariant_under_each_sanction(self):
  order,s,o=replay_origin(self.raw)
  self.assertEqual(len(order),24)
  self.assertEqual([s[n][0] for n in order[-3:]],[24,19,16])
  for selected in ((),('Náutico','Joinville'),('Anapolina','América-RN'),tuple(ADJUSTMENTS)):
   p={n:v[0]+(ADJUSTMENTS[n] if n in selected else 0) for n,v in o.items()}
   self.assertEqual(sorted(p,key=lambda n:-p[n])[-2:],['Gama','União São João'])
  with self.assertRaises(ValueError):replay_origin(self.raw+b' ')
 def test_destination_and_homonyms(self):
  d=replay_destination(self.dest);self.assertEqual(set(d),{4,14})
  self.assertEqual(d[14]['União São João'][:2],[4,6])
  self.assertEqual(d[14]['União Agrícola Barbarense'][:2],[14,6])
  with self.assertRaises(ValueError):replay_destination(self.dest+b' ')
 def test_receipt_and_identity(self):
  r=copy.deepcopy(self.receipt);r['origin']['cut_invariant']=False
  with self.assertRaises(ValueError):reconcile(r,self.cat,self.raw,self.dest)
  cat=copy.deepcopy(self.cat);cat['uniao_sao_joao_araras']['city']='Santa Bárbara dOeste'
  with self.assertRaises(ValueError):reconcile(self.receipt,cat,self.raw,self.dest)
 def test_public_gate(self):
  p=build_public_data(current_year=2026);self.assertEqual(len(p['clubs.json']['clubs']),123)
  self.assertEqual(p['manifest.json']['approved_results'],54)
  self.assertFalse(p['ranking.json']['publication_authorized']);self.assertEqual(p['ranking.json']['ranking'],[])
