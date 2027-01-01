import copy,json,unittest
from dataclasses import replace
from igfb_agent.serie_b_descent_2007_acceptance import (
 ROOT,AID,DEST_AID,IDS,RECEIPT,reconcile,load_accepted_b_c_2007)
from igfb_agent.serie_b_2007_archive import replay_origin,replay_destination
from igfb_agent.m07_accepted_results_audit import audit_batch

class Descents2007Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=ROOT/'docs/evidence'
  cls.receipt=json.loads((p/RECEIPT).read_text())
  cls.raw=(p/f'{AID}.bin').read_bytes()
  cls.dest=(p/f'{DEST_AID}.bin').read_bytes()
  cls.cat={c['id']:c for c in json.loads((ROOT/'config/observatory.json').read_text())['clubs']}
 def test_exact_four(self):
  rs=load_accepted_b_c_2007()
  self.assertEqual({r.club for r in rs},IDS);self.assertEqual(len(rs),4)
  self.assertEqual(audit_batch([],rs,set(self.cat))['internal_approved'],4)
  with self.assertRaises(ValueError):audit_batch([],rs[:3],set(self.cat))
  with self.assertRaises(ValueError):audit_batch([],rs[:3]+(replace(rs[3],club='ceara'),),set(self.cat))
 def test_380_matches_and_printed_discrepancy(self):
  order,stats,diff=replay_origin(self.raw)
  self.assertEqual(order[-4:],['Paulista','Santa Cruz','Remo','Ituano'])
  self.assertEqual(stats['Marília'][0],53)
  self.assertEqual(stats['Ituano'],[33,38,8,9,21,41,74])
  self.assertEqual(diff[0][1][4],20)
  with self.assertRaises(ValueError):replay_origin(self.raw+b' ')
 def test_destination_four_full_groups(self):
  d=replay_destination(self.dest)
  self.assertEqual(set(d),{2,5,11,14})
  self.assertEqual(d[5]['Santa Cruz-PE'],[8,6,2,2,2,7,6])
  self.assertEqual(d[14]['Ituano'],[10,6,3,1,2,10,8])
  with self.assertRaises(ValueError):replay_destination(self.dest+b' ')
 def test_reject_false_official_scope_and_wrong_institutional_roster(self):
  for k,v in [('origin_rec_original_recovered',True),('destination_rec_original_recovered',True)]:
   with self.subTest(k=k),self.assertRaises(ValueError):
    reconcile({**self.receipt,k:v},self.cat,self.raw,self.dest)
  rec=copy.deepcopy(self.receipt);rec['source_evidence']['fgf']['confirmed_descents'][-1]='ceara'
  with self.assertRaises(ValueError):reconcile(rec,self.cat,self.raw,self.dest)
 def test_uf_and_destination_reconciliation(self):
  cat=copy.deepcopy(self.cat);cat['santa_cruz']['state']='RN'
  with self.assertRaises(ValueError):reconcile(self.receipt,cat,self.raw,self.dest)
  rec=copy.deepcopy(self.receipt);rec['destination']['groups']['5']['Santa Cruz-PE'][1]=5
  with self.assertRaises(ValueError):reconcile(rec,self.cat,self.raw,self.dest)
