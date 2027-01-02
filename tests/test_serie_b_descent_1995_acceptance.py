import copy,json,unittest
from dataclasses import replace
from igfb_agent.serie_b_descent_1995_acceptance import ROOT,AID,DEST_AID,CTX_AID,IDS,RECEIPT,reconcile,load_accepted_b_c_1995
from igfb_agent.serie_b_1995_archive import replay_origin,replay_context
from igfb_agent.m07_accepted_results_audit import audit_batch
from igfb_agent.public_export import build_public_data
class Descents1995Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=ROOT/'docs/evidence';cls.receipt=json.loads((p/RECEIPT).read_text())
  cls.raw,cls.dest,cls.ctx=((p/f'{aid}.bin').read_bytes() for aid in (AID,DEST_AID,CTX_AID))
  cfg=json.loads((ROOT/'config/observatory.json').read_text());cls.cat={c['id']:c for c in cfg['clubs']};cls.sources={s['id']:s['url'] for s in cfg['sources']}
 def test_exact_one(self):
  rs=load_accepted_b_c_1995();self.assertEqual({r.club for r in rs},IDS);self.assertEqual(audit_batch([],rs,set(self.cat))['internal_approved'],1)
  for cid in ('ponte_preta','central_pe','goiatuba_go'):
   with self.assertRaises(ValueError):audit_batch([],tuple(replace(r,club=cid) for r in rs),set(self.cat))
 def test_origin(self):
  s=replay_origin(self.raw);self.assertEqual(sum(v[1] for g in s.values() for v in g.values())//2,120)
  self.assertEqual(s['B']['Democrata (G.Val.)'],[5,10,1,2,7,7,17])
  self.assertEqual(s['D']['Ponte Preta'],[5,10,1,2,7,6,15])
  with self.assertRaises(ValueError):replay_origin(self.raw+b' ')
 def test_context(self):
  c=replay_context(self.dest,self.ctx);self.assertTrue(c['ponte_retained_b1996']);self.assertEqual(c['effective_sporting_descents'],1);self.assertEqual(len(c['withdrawals']),4)
  for x,y in ((self.dest+b' ',self.ctx),(self.dest,self.ctx+b' ')):
   with self.assertRaises(ValueError):replay_context(x,y)
 def test_changed_receipt_identity(self):
  r=copy.deepcopy(self.receipt);r['context_1996']['effective_sporting_descents']=2
  with self.assertRaises(ValueError):reconcile(r,self.cat,self.sources,self.raw,self.dest,self.ctx)
  cat=copy.deepcopy(self.cat);cat['democrata_gv']['city']='Sete Lagoas'
  with self.assertRaises(ValueError):reconcile(self.receipt,cat,self.sources,self.raw,self.dest,self.ctx)
 def test_catalogue_only(self):
  p=build_public_data(current_year=2026);cards={x['id']:x for x in p['clubs.json']['clubs']};self.assertEqual(len(cards),156)
  self.assertIsNone(cards['democrata_gv']['score']);self.assertIsNone(cards['democrata_gv']['crest'])
  self.assertEqual(p['manifest.json']['approved_results'],54);self.assertEqual(p['ranking.json']['ranking'],[]);self.assertFalse(p['ranking.json']['publication_authorized'])
