import copy,json,unittest
from dataclasses import replace
from igfb_agent.serie_b_descent_2005_acceptance import ROOT,AID,DEST_AID,IDS,RECEIPT,reconcile,load_accepted_b_c_2005
from igfb_agent.serie_b_2005_archive import replay_origin,replay_destination
from igfb_agent.m07_accepted_results_audit import audit_batch
from igfb_agent.public_export import build_public_data

class Descents2005Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=ROOT/'docs/evidence';cls.receipt=json.loads((p/RECEIPT).read_text())
  cls.raw=(p/f'{AID}.bin').read_bytes();cls.dest=(p/f'{DEST_AID}.bin').read_bytes()
  cfg=json.loads((ROOT/'config/observatory.json').read_text())
  cls.cat={c['id']:c for c in cfg['clubs']};cls.sources={s['id']:s['url'] for s in cfg['sources']}
 def test_exact_six_and_exceptions(self):
  rs=load_accepted_b_c_2005()
  self.assertEqual({r.club for r in rs},IDS);self.assertEqual(len(rs),6)
  self.assertEqual(audit_batch([],rs,set(self.cat))['internal_approved'],6)
  with self.assertRaises(ValueError):audit_batch([],rs[:4],set(self.cat))
  with self.assertRaises(ValueError):audit_batch([],rs[:5]+(replace(rs[5],club='ceara'),),set(self.cat))
 def test_first_phase_cut(self):
  order,s,d=replay_origin(self.raw);self.assertEqual(len(order),22);self.assertEqual(d,[])
  self.assertEqual(s['Sport Recife'][:3],[27,21,8]);self.assertEqual(s['Vitória'][:3],[27,21,7])
  with self.assertRaises(ValueError):replay_origin(self.raw+b' ')
 def test_destination_scope(self):
  d=replay_destination(self.dest);self.assertEqual(set(d),{7,8,9,13,15,16})
  self.assertEqual(d[9]['Anapolina'],[10,6,2,4,0,13,6])
  with self.assertRaises(ValueError):replay_destination(self.dest+b' ')
 def test_no_saf_equivalence(self):
  r=copy.deepcopy(self.receipt);r['sources']['anapolina']['historical_inactive_association_not_saf']=False
  with self.assertRaises(ValueError):reconcile(r,self.cat,self.sources,self.raw,self.dest)
  cat=copy.deepcopy(self.cat);cat['uniao_barbarense']['city']='Araras'
  with self.assertRaises(ValueError):reconcile(self.receipt,cat,self.sources,self.raw,self.dest)
 def test_new_cards_no_score(self):
  p=build_public_data(current_year=2026);cards={c['id']:c for c in p['clubs.json']['clubs']}
  self.assertEqual(len(cards),148)
  for cid in ('anapolina_go_historico','uniao_barbarense'):
   self.assertIsNone(cards[cid]['score']);self.assertIsNone(cards[cid]['crest'])
  self.assertEqual(p['manifest.json']['approved_results'],54)
  self.assertFalse(p['ranking.json']['publication_authorized']);self.assertEqual(p['ranking.json']['ranking'],[])
