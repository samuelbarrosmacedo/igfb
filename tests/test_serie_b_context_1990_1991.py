import unittest
from copy import deepcopy
from igfb_agent.serie_b_context_1990_1991 import replay,build_context,build_1991,ROOT
from igfb_agent.m07_accepted_results_audit import _recognized_outcome
from igfb_agent.scoring import Result
class Context1990Tests(unittest.TestCase):
 def test_nominal_not_effective(self):
  r=build_context()
  self.assertEqual(r['first_phase_matches'],120)
  self.assertEqual(sum(len(v) for v in r['groups'].values()),24)
  self.assertEqual(r['differences'],[])
  self.assertEqual(r['ignored_offgroup_record'],[['C','Guarani',6,1,'Moto Clube']])
  self.assertEqual(r['relegation_table_differences'],[['Treze',[6,10,1,4,5,4,12],[5,10,1,3,6,4,14]]])
  self.assertEqual(r['nominally_marked'],['Anapolina','Coritiba','Americano','Treze'])
  self.assertEqual(set(r['retained_b1991']),set(r['nominally_marked']))
  self.assertEqual(r['effective_b_c_for_marked'],0)
  self.assertEqual(r['canonical_results'],[])
  self.assertFalse(_recognized_outcome(Result('treze',1990,'relegation_b_c','relegated','serie-b-contexto-1990-1991',True,'relegation_b_c:1990')))
 def test_reject_changed_origin_and_missing_destination(self):
  b=(ROOT/'docs/evidence/rsssf-serie-b-1990-original.bin').read_bytes()
  d=build_1991(ROOT)
  with self.assertRaisesRegex(ValueError,'Original RSSSF alterado'):replay(b+b' ',d)
  changed=deepcopy(d)
  for g in changed['groups'].values():g['campaigns'].pop('Treze',None)
  with self.assertRaisesRegex(ValueError,'Permanência'):replay(b,changed)
