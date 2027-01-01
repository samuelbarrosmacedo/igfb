import copy,json,unittest
from dataclasses import replace
from igfb_agent.serie_b_descent_2004_acceptance import ROOT,AID,DEST_AID,IDS,RECEIPT,reconcile,load_accepted_b_c_2004
from igfb_agent.serie_b_2004_archive import replay_origin,replay_destination
from igfb_agent.m07_accepted_results_audit import audit_batch
from igfb_agent.public_export import build_public_data

class Descents2004Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=ROOT/'docs/evidence';cls.receipt=json.loads((p/RECEIPT).read_text())
  cls.raw=(p/f'{AID}.bin').read_bytes();cls.dest=(p/f'{DEST_AID}.bin').read_bytes()
  cfg=json.loads((ROOT/'config/observatory.json').read_text());cls.cat={c['id']:c for c in cfg['clubs']}
 def test_exact_six_and_exceptions(self):
  rs=load_accepted_b_c_2004()
  self.assertEqual({r.club for r in rs},IDS);self.assertEqual(len(rs),6)
  self.assertEqual(audit_batch([],rs,set(self.cat))['internal_approved'],6)
  for invalid in (rs[:5],rs[:5]+(replace(rs[5],club='ceara'),),tuple(replace(r,year=2003) for r in rs)):
   with self.assertRaises(ValueError):audit_batch([],invalid,set(self.cat))
 def test_origin_cut_and_sanction(self):
  order,stats=replay_origin(self.raw)
  self.assertEqual(len(order),24);self.assertEqual(stats['Santo André'][0],29)
  self.assertEqual((stats['Vila Nova'][0],stats['América-RN'][0]),(27,26))
  with self.assertRaises(ValueError):replay_origin(self.raw+b' ')
 def test_destination_scope(self):
  d=replay_destination(self.dest);self.assertEqual(set(d),{3,6,10,11,14,15})
  self.assertEqual(d[6]['Nacional-PB (Patos)'][0],6)
  self.assertEqual(d[6]['América-RN'][:2],[9,6])
  with self.assertRaises(ValueError):replay_destination(self.dest+b' ')
 def test_receipt_and_legal_identity(self):
  for field,value in [('same_legal_entity_claim',True),('sporting_only',False)]:
   r=copy.deepcopy(self.receipt);r['londrina_continuity'][field]=value
   with self.assertRaises(ValueError):reconcile(r,self.cat,self.raw,self.dest)
  cat=copy.deepcopy(self.cat);cat['america_rn']['state']='MG'
  with self.assertRaises(ValueError):reconcile(self.receipt,cat,self.raw,self.dest)
 def test_no_public_ranking(self):
  p=build_public_data(current_year=2026)
  self.assertEqual(len(p['clubs.json']['clubs']),123)
  self.assertEqual(p['manifest.json']['approved_results'],54)
  self.assertFalse(p['ranking.json']['publication_authorized']);self.assertEqual(p['ranking.json']['ranking'],[])
