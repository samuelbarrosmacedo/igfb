import unittest
from igfb_agent.serie_b_context_1988_1989 import ROOT,AID,build_context,expected_receipt
class B1988ContextTests(unittest.TestCase):
 def test_group_replay_and_retention(self):
  r=build_context();g=r['groups']
  self.assertEqual(sum(len(x['games']) for x in g.values()),198)
  self.assertEqual(sum(len(x['printed']) for x in g.values()),51)
  self.assertEqual(sum(len(x['differences']) for x in g.values()),1)
  self.assertEqual(g['F']['missing_pairs'],[['Avaí','Juventude']])
  self.assertEqual(g['F']['repeated_pairs'],[['Juventude','Avaí',2]])
  self.assertEqual({x['origin_name'] for x in r['retained'] if x['nominal_archive']},{'Treze','Rio Branco-ES','Uberlândia','Pelotas'})
  self.assertEqual({x['origin_name'] for x in r['retained'] if x['nominal_press']},{'Treze','Rio Branco-ES','Uberlândia','Central'})
  self.assertEqual(len(r['retained']),5)
  self.assertEqual((r['effective_descents'],r['canonical_results']),(0,[]))
 def test_original_integrity(self):
  e=ROOT/'docs/evidence';a=(e/f'{AID}.bin').read_bytes();b=(e/'rsssf-serie-b-1989-original.bin').read_bytes()
  with self.assertRaises(ValueError):expected_receipt(a+b' ',b)
  with self.assertRaises(ValueError):expected_receipt(a,b+b' ')
