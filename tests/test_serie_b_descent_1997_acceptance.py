import copy,json,unittest
from dataclasses import replace
from igfb_agent.serie_b_descent_1997_acceptance import ROOT,AID,DEST_AID,CTX_AID,IDS,RECEIPT,reconcile,load_accepted_b_c_1997
from igfb_agent.serie_b_1997_archive import replay_origin,replay_destination,replay_1996_context
from igfb_agent.m07_accepted_results_audit import audit_batch
from igfb_agent.public_export import build_public_data

class Descents1997Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  p=ROOT/'docs/evidence';cls.receipt=json.loads((p/RECEIPT).read_text())
  cls.raw,cls.dest,cls.ctx=((p/f'{aid}.bin').read_bytes() for aid in (AID,DEST_AID,CTX_AID))
  cfg=json.loads((ROOT/'config/observatory.json').read_text());cls.cat={c['id']:c for c in cfg['clubs']};cls.sources={s['id']:s['url'] for s in cfg['sources']}
 def test_exact_five(self):
  rs=load_accepted_b_c_1997();self.assertEqual({r.club for r in rs},IDS);self.assertEqual(len(rs),5)
  self.assertEqual(audit_batch([],rs,set(self.cat))['internal_approved'],5)
  for invalid in (rs[:4],rs[:4]+(replace(rs[4],club='criciuma'),),tuple(replace(r,year=1996) for r in rs)):
   with self.assertRaises(ValueError):audit_batch([],invalid,set(self.cat))
 def test_origin(self):
  s=replay_origin(self.raw);self.assertEqual(sum(v[1] for g in s.values() for v in g.values())//2,100)
  self.assertEqual([s[g][n][0] for g,n in zip('ABCDE',['Moto Club','Central','Sergipe','Goiatuba','Mogi Mirim'])],[6,5,6,2,6])
  with self.assertRaises(ValueError):replay_origin(self.raw+b' ')
 def test_destination_and_absences(self):
  s=replay_destination(self.dest);self.assertEqual(set(s),{2,8});self.assertEqual(sum(v[1] for g in s.values() for v in g.values())//2,60)
  self.assertEqual([s[2]['Moto Club'][0],s[8]['Mogi Mirim'][0]],[18,20])
  self.assertEqual({r['club_id'] for r in self.receipt['accepted'] if r['destination_campaign'] is None},{'central_pe','sergipe','goiatuba_go'})
  with self.assertRaises(ValueError):replay_destination(self.dest+b' ')
 def test_cancellation(self):
  c=replay_1996_context(self.ctx,replay_origin(self.raw));self.assertEqual(c['effective_descents'],0)
  self.assertEqual(set(c['retained_b1997']),{'Central','Sergipe','Goiatuba'})
  with self.assertRaises(ValueError):replay_1996_context(self.ctx+b' ',replay_origin(self.raw))
 def test_changed_receipt_identity(self):
  r=copy.deepcopy(self.receipt);r['context_1996']['effective_descents']=3
  with self.assertRaises(ValueError):reconcile(r,self.cat,self.sources,self.raw,self.dest,self.ctx)
  c=copy.deepcopy(self.cat);c['central_pe']['city']='Recife'
  with self.assertRaises(ValueError):reconcile(self.receipt,c,self.sources,self.raw,self.dest,self.ctx)
 def test_catalogue_only(self):
  p=build_public_data(current_year=2026);cards={c['id']:c for c in p['clubs.json']['clubs']}
  self.assertEqual(len(cards),176)
  for cid in ('central_pe','goiatuba_go'):self.assertIsNone(cards[cid]['score']);self.assertIsNone(cards[cid]['crest'])
  self.assertEqual(p['manifest.json']['approved_results'],54);self.assertFalse(p['ranking.json']['publication_authorized']);self.assertEqual(p['ranking.json']['ranking'],[])
