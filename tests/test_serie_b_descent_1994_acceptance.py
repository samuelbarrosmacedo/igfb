import copy,json,unittest
from dataclasses import replace
from igfb_agent.serie_b_descent_1994_acceptance import ROOT,AID,DEST_AID,IDS,RECEIPT,reconcile,load_accepted_b_c_1994
from igfb_agent.serie_b_1994_archive import replay_origin,replay_destination
from igfb_agent.m07_accepted_results_audit import audit_batch
from igfb_agent.public_export import build_public_data
class Descents1994Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=ROOT/'docs/evidence';cls.receipt=json.loads((p/RECEIPT).read_text())
  cls.b,cls.c=((p/f'{aid}.bin').read_bytes() for aid in (AID,DEST_AID))
  cfg=json.loads((ROOT/'config/observatory.json').read_text());cls.cat={c['id']:c for c in cfg['clubs']};cls.src={s['id']:s['url'] for s in cfg['sources']}
 def test_origin(self):
  s=replay_origin(self.b);self.assertEqual((s['matches'],s['points_per_win'],s['duplicate_context']),(120,2,[['C','Desportiva',0,1,'Americano']]))
  self.assertEqual(s['cut'][:2],[[5,2,-14,'Tiradentes-DF'],[6,1,-10,'Fortaleza']])
  with self.assertRaises(ValueError):replay_origin(self.b+b' ')
 def test_destination(self):
  s=replay_destination(self.c);self.assertEqual((s['matches'],s['points_per_win']),(24,3))
  self.assertEqual(s['campaigns']['9']['Tiradentes'],[1,6,0,1,5,3,14]);self.assertEqual(s['campaigns']['11']['Fortaleza'],[14,6,4,2,0,11,3])
  with self.assertRaises(ValueError):replay_destination(self.c+b' ')
 def test_exact_ids(self):
  r=load_accepted_b_c_1994();self.assertEqual({x.club for x in r},IDS);self.assertEqual(audit_batch([],r,set(self.cat))['internal_approved'],2)
  with self.assertRaises(ValueError):audit_batch([],r[:1],set(self.cat))
  with self.assertRaises(ValueError):audit_batch([],tuple(replace(x,club='flamengo') if x.club=='tiradentes_df' else x for x in r),set(self.cat))
 def test_reconcile(self):
  r=copy.deepcopy(self.receipt);r['origin']['points_per_win']=3
  with self.assertRaises(ValueError):reconcile(r,self.cat,self.src,self.b,self.c)
  cat=copy.deepcopy(self.cat);cat['tiradentes_df']['city']='Ceilândia'
  with self.assertRaises(ValueError):reconcile(self.receipt,cat,self.src,self.b,self.c)
 def test_catalogue(self):
  p=build_public_data(current_year=2026);cards={x['id']:x for x in p['clubs.json']['clubs']};self.assertEqual(len(cards),168)
  self.assertIsNone(cards['tiradentes_df']['score']);self.assertIsNone(cards['tiradentes_df']['crest']);self.assertEqual(p['manifest.json']['approved_results'],54);self.assertEqual(p['ranking.json']['ranking'],[]);self.assertFalse(p['ranking.json']['publication_authorized'])
