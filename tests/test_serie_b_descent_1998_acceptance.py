import copy,json,unittest
from dataclasses import replace
from igfb_agent.serie_b_descent_1998_acceptance import ROOT,AID,DEST_AID,IDS,RECEIPT,reconcile,load_accepted_b_c_1998
from igfb_agent.serie_b_1998_archive import replay_origin,replay_destination
from igfb_agent.m07_accepted_results_audit import audit_batch
from igfb_agent.public_export import build_public_data

class Descents1998Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=ROOT/'docs/evidence';cls.receipt=json.loads((p/RECEIPT).read_text())
  cls.raw=(p/f'{AID}.bin').read_bytes();cls.dest=(p/f'{DEST_AID}.bin').read_bytes()
  cfg=json.loads((ROOT/'config/observatory.json').read_text());cls.cat={c['id']:c for c in cfg['clubs']};cls.sources={s['id']:s['url'] for s in cfg['sources']}
 def test_exact_six(self):
  rs=load_accepted_b_c_1998();self.assertEqual({r.club for r in rs},IDS);self.assertEqual(len(rs),6)
  self.assertEqual(audit_batch([],rs,set(self.cat))['internal_approved'],6)
  for invalid in (rs[:5],rs[:5]+(replace(rs[5],club='criciuma'),),tuple(replace(r,year=2000) for r in rs)):
   with self.assertRaises(ValueError):audit_batch([],invalid,set(self.cat))
 def test_cut(self):
  s,d=replay_origin(self.raw);self.assertEqual(d,[])
  self.assertEqual(sum(v[1] for g in s.values() for v in g.values())//2,120)
  self.assertEqual([s['A']['Atlético-GO'][0],s['D']['Fluminense'][0],s['C']['Bahia'][0],s['B']['Sampaio Corrêa'][0]],[10,11,13,14])
  with self.assertRaises(ValueError):replay_origin(self.raw+b' ')
 def test_destination(self):
  s,d=replay_destination(self.dest);self.assertEqual(len(d),4);self.assertEqual(sum(v[1] for g in s.values() for v in g.values())//2,120)
  self.assertTrue(all(r['destination_campaign_replayed'][1]==10 for r in self.receipt['accepted']))
  self.assertEqual(self.receipt['destination']['printed_discrepancies'],json.loads(json.dumps(d)))
  with self.assertRaises(ValueError):replay_destination(self.dest+b' ')
 def test_identity_and_receipt(self):
  r=copy.deepcopy(self.receipt);r['original_administrative_decisions_recovered']=True
  with self.assertRaises(ValueError):reconcile(r,self.cat,self.sources,self.raw,self.dest)
  c=copy.deepcopy(self.cat);c['juventus_sp']['state']='SC'
  with self.assertRaises(ValueError):reconcile(self.receipt,c,self.sources,self.raw,self.dest)
 def test_catalogue_only(self):
  p=build_public_data(current_year=2026);cards={c['id']:c for c in p['clubs.json']['clubs']}
  self.assertEqual(len(cards),172);self.assertIsNone(cards['juventus_sp']['score']);self.assertIsNone(cards['juventus_sp']['crest'])
  self.assertEqual(p['manifest.json']['approved_results'],54);self.assertFalse(p['ranking.json']['publication_authorized']);self.assertEqual(p['ranking.json']['ranking'],[])
