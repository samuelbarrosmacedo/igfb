import copy,json,unittest
from dataclasses import replace
from igfb_agent.serie_b_descent_2006_acceptance import ROOT,AID,DEST_AID,IDS,RECEIPT,reconcile,load_accepted_b_c_2006
from igfb_agent.serie_b_2006_archive import replay_origin,replay_destination
from igfb_agent.m07_accepted_results_audit import audit_batch
from igfb_agent.public_export import build_public_data

class Descents2006Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=ROOT/'docs/evidence';cls.receipt=json.loads((p/RECEIPT).read_text())
  cls.raw=(p/f'{AID}.bin').read_bytes();cls.dest=(p/f'{DEST_AID}.bin').read_bytes()
  cfg=json.loads((ROOT/'config/observatory.json').read_text())
  cls.cat={c['id']:c for c in cfg['clubs']};cls.sources={s['id']:s['url'] for s in cfg['sources']}
 def test_exact_four(self):
  rs=load_accepted_b_c_2006()
  self.assertEqual({r.club for r in rs},IDS);self.assertEqual(len(rs),4)
  self.assertEqual(audit_batch([],rs,set(self.cat))['internal_approved'],4)
  with self.assertRaises(ValueError):audit_batch([],rs[:3],set(self.cat))
  with self.assertRaises(ValueError):audit_batch([],rs[:3]+(replace(rs[3],club='crb'),),set(self.cat))
 def test_cut_and_guarani_sanction(self):
  order,stats=replay_origin(self.raw);self.assertEqual(order[-5:],['CRB','Paysandu','Guarani','São Raimundo-AM','Vila Nova'])
  self.assertEqual(stats['Guarani'][:3],[44,38,11]);self.assertEqual(stats['Ituano'],[50,38,12,14,12,49,48])
  self.assertEqual(stats['Vila Nova'],[42,38,11,9,18,45,68])
  with self.assertRaises(ValueError):replay_origin(self.raw+b' ')
 def test_destination_four_groups_and_discrepancy(self):
  d=replay_destination(self.dest);self.assertEqual(set(d),{2,3,10,11})
  self.assertEqual(d[2]['São Raimundo-AM'],[5,6,1,2,3,5,7])
  self.assertEqual(d[3]['Ananindeua'][-1],6)
  with self.assertRaises(ValueError):replay_destination(self.dest+b' ')
 def test_sanction_date_and_territorial_identity_required(self):
  r=copy.deepcopy(self.receipt);r['sources']['notice']['fifa_letter']['date_as_printed']='02/08/2006'
  with self.assertRaises(ValueError):reconcile(r,self.cat,self.sources,self.raw,self.dest)
  cat=copy.deepcopy(self.cat);cat['sao_raimundo_am']['city']='Santarém'
  with self.assertRaises(ValueError):reconcile(self.receipt,cat,self.sources,self.raw,self.dest)
 def test_reject_invented_official_scope(self):
  r=copy.deepcopy(self.receipt);r['origin_rec_original_recovered']=True
  with self.assertRaises(ValueError):reconcile(r,self.cat,self.sources,self.raw,self.dest)
 def test_114_identity_cards_preserve_publication_gate(self):
  p=build_public_data(current_year=2026);cards={c['id']:c for c in p['clubs.json']['clubs']}
  self.assertEqual(len(cards),164)
  self.assertEqual(cards['sao_raimundo_am']['state'],'AM')
  self.assertEqual(cards['sao_raimundo_pa']['state'],'PA')
  self.assertIsNone(cards['sao_raimundo_am']['score']);self.assertIsNone(cards['sao_raimundo_am']['crest'])
  self.assertEqual(p['manifest.json']['approved_results'],54)
  self.assertFalse(p['ranking.json']['publication_authorized']);self.assertEqual(p['ranking.json']['ranking'],[])
