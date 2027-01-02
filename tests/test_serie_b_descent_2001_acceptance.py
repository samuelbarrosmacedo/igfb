import copy,json,unittest
from dataclasses import replace
from igfb_agent.serie_b_descent_2001_acceptance import ROOT,AID,DEST_AID,IDS,RECEIPT,reconcile,load_accepted_b_c_2001
from igfb_agent.serie_b_2001_archive import replay_origin,replay_destination
from igfb_agent.m07_accepted_results_audit import audit_batch
from igfb_agent.public_export import build_public_data

class Descents2001Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=ROOT/'docs/evidence';cls.receipt=json.loads((p/RECEIPT).read_text())
  cls.raw=(p/f'{AID}.bin').read_bytes();cls.dest=(p/f'{DEST_AID}.bin').read_bytes()
  cfg=json.loads((ROOT/'config/observatory.json').read_text());cls.cat={c['id']:c for c in cfg['clubs']};cls.sources={s['id']:s['url'] for s in cfg['sources']}
 def test_exact_six(self):
  rs=load_accepted_b_c_2001()
  self.assertEqual({r.club for r in rs},IDS);self.assertEqual(len(rs),6)
  self.assertEqual(audit_batch([],rs,set(self.cat))['internal_approved'],6)
  for invalid in (rs[:5],rs[:5]+(replace(rs[5],club='criciuma'),),tuple(replace(r,year=2000) for r in rs)):
   with self.assertRaises(ValueError):audit_batch([],invalid,set(self.cat))
 def test_origin_regional_and_playoffs(self):
  s,p=replay_origin(self.raw);self.assertEqual({g:len(v) for g,v in s.items()},{1:14,2:14})
  self.assertEqual(s[2]['XV de Novembro (Pirac.)'][0],33)
  self.assertEqual(p['Tuna Luso']['aggregate'],[1,2]);self.assertEqual(p['Sergipe']['aggregate'],[1,3])
  with self.assertRaises(ValueError):replay_origin(self.raw+b' ')
 def test_destination_absences(self):
  d,diff=replay_destination(self.dest);self.assertEqual(set(d),{1,2,5,6,8})
  self.assertEqual(len(diff),2);self.assertIn('Tuna Luso',d[2])
  for n in ('Desportiva','Serra'):self.assertTrue(all(n not in v for v in d.values()))
  self.assertEqual(self.receipt['destination']['withdrawal'],{'desportiva_es':'listed_withdrew','serra_es':'absent_no_games_reason_not_asserted'})
  with self.assertRaises(ValueError):replay_destination(self.dest+b' ')
 def test_receipt_and_identity(self):
  r=copy.deepcopy(self.receipt);r['sources']['desportiva_continuity']['same_legal_entity_claim']=True
  with self.assertRaises(ValueError):reconcile(r,self.cat,self.sources,self.raw,self.dest)
  c=copy.deepcopy(self.cat);c['nacional_am']['city']='Belém'
  with self.assertRaises(ValueError):reconcile(self.receipt,c,self.sources,self.raw,self.dest)
 def test_new_cards_no_score(self):
  p=build_public_data(current_year=2026);cards={c['id']:c for c in p['clubs.json']['clubs']}
  self.assertEqual(len(cards),138)
  for cid in ('nacional_am','tuna_luso','sergipe','serra_es'):
   self.assertIsNone(cards[cid]['score']);self.assertIsNone(cards[cid]['crest'])
  self.assertEqual(p['manifest.json']['approved_results'],54)
  self.assertFalse(p['ranking.json']['publication_authorized']);self.assertEqual(p['ranking.json']['ranking'],[])
