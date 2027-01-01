import unittest
from igfb_agent.serie_b_context_1991_1992 import replay,build_context,ROOT
from igfb_agent.m07_accepted_results_audit import _recognized_outcome
from igfb_agent.scoring import Result
class Context1991Tests(unittest.TestCase):
 def test_no_inference_from_presence(self):
  r=build_context()
  self.assertEqual((r['first_phase_matches'],r['differences'],len(r['groups'])),(448,[],8))
  self.assertEqual(sum(len(g['campaigns']) for g in r['groups'].values()),64)
  self.assertEqual(sum(len(g['qualified']) for g in r['groups'].values()),16)
  self.assertFalse(any(g['explicit_relegation_labels'] for g in r['groups'].values()))
  self.assertEqual(r['context']['announced_b1992_places'],{'from_a1991':2,'from_b1991':22,'federation_indications':8})
  self.assertTrue(r['context']['sampaio_corrêa']['b1992_withdrawal_reported'])
  self.assertFalse(r['context']['ordinary_descent_inferred'])
  self.assertEqual(r['canonical_results'],[])
  self.assertFalse(_recognized_outcome(Result('sampaio_correa',1991,'relegation_b_c','relegated','serie-b-contexto-1991-1992',True,'relegation_b_c:1991')))
 def test_changed_originals_rejected(self):
  e=ROOT/'docs/evidence'
  raw=[(e/f).read_bytes() for f in ('rsssf-serie-b-1991-original.bin','rsssf-serie-b-1992-original.bin','rsssf-serie-c-1992-original.bin')]
  for i in range(3):
   changed=raw.copy();changed[i]+=b' '
   with self.assertRaisesRegex(ValueError,'Original RSSSF alterado'):replay(*changed)
