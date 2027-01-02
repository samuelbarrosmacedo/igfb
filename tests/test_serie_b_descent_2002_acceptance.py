import copy,json,unittest
from dataclasses import replace
from igfb_agent.serie_b_descent_2002_acceptance import ROOT,AID,DEST_AID,IDS,RECEIPT,reconcile,load_accepted_b_c_2002
from igfb_agent.serie_b_2002_archive import replay_origin,replay_destination
from igfb_agent.m07_accepted_results_audit import audit_batch
from igfb_agent.public_export import build_public_data

class Descents2002Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=ROOT/'docs/evidence';cls.receipt=json.loads((p/RECEIPT).read_text())
  cls.raw=(p/f'{AID}.bin').read_bytes();cls.dest=(p/f'{DEST_AID}.bin').read_bytes()
  cfg=json.loads((ROOT/'config/observatory.json').read_text());cls.cat={c['id']:c for c in cfg['clubs']};cls.sources={s['id']:s['url'] for s in cfg['sources']}
 def test_exact_six(self):
  rs=load_accepted_b_c_2002()
  self.assertEqual({r.club for r in rs},IDS);self.assertEqual(len(rs),6)
  self.assertEqual(audit_batch([],rs,set(self.cat))['internal_approved'],6)
  for invalid in (rs[:5],rs[:5]+(replace(rs[5],club='ceara'),),tuple(replace(r,year=2001) for r in rs)):
   with self.assertRaises(ValueError):audit_batch([],invalid,set(self.cat))
 def test_origin_cut(self):
  order,s=replay_origin(self.raw);self.assertEqual(len(order),26)
  self.assertEqual([s[n][0] for n in order[19:21]],[32,32])
  self.assertEqual([s[n][5]-s[n][6] for n in order[19:21]],[3,-2])
  with self.assertRaises(ValueError):replay_origin(self.raw+b' ')
 def test_destination_and_discrepancy(self):
  d,diff=replay_destination(self.dest);self.assertEqual(set(d),{4,6,17,20,23,25})
  self.assertEqual(diff,[(17,'Uberaba',[4,4,1,1,2,3,5],[4,4,1,1,2,2,4])])
  self.assertEqual(d[20]['Americano'][:2],[16,6])
  with self.assertRaises(ValueError):replay_destination(self.dest+b' ')
 def test_receipt_and_identity(self):
  r=copy.deepcopy(self.receipt);r['sources']['withdrawal']['no_admin_outcome_accepted']=False
  with self.assertRaises(ValueError):reconcile(r,self.cat,self.sources,self.raw,self.dest)
  cat=copy.deepcopy(self.cat);cat['xv_piracicaba']['city']='Jaú'
  with self.assertRaises(ValueError):reconcile(self.receipt,cat,self.sources,self.raw,self.dest)
 def test_new_cards_no_score(self):
  p=build_public_data(current_year=2026);cards={c['id']:c for c in p['clubs.json']['clubs']}
  self.assertEqual(len(cards),156)
  for cid in ('americano_campos','xv_piracicaba'):
   self.assertIsNone(cards[cid]['score']);self.assertIsNone(cards[cid]['crest'])
  self.assertEqual(p['manifest.json']['approved_results'],54)
  self.assertFalse(p['ranking.json']['publication_authorized']);self.assertEqual(p['ranking.json']['ranking'],[])
