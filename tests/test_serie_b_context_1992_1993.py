import unittest
from igfb_agent.serie_b_context_1992_1993 import build_context,replay,ROOT
from igfb_agent.m07_accepted_results_audit import _recognized_outcome
from igfb_agent.scoring import Result

class Context1992Tests(unittest.TestCase):
    def test_context_only(self):
        d=build_context()
        self.assertEqual((d['first_phase_matches'],len(d['differences']),d['promotions_to_a1993']), (224,1,12))
        self.assertEqual([r[1] for r in d['final_bottom']],['Taguatinga','Operário-MT'])
        self.assertEqual(d['effective_b1992_to_c1993_descents'],0)
        self.assertEqual(d['canonical_results'],[])
        self.assertTrue(d['b_c1993_not_held'])
        self.assertEqual(d['qualifiers_for_b1994'],8)
        self.assertFalse(_recognized_outcome(Result('fortaleza',1992,'relegation_b_c','relegated','serie-b-contexto-1992-1993',True,'relegation_b_c:1992')))
    def test_corrupted_source_rejected(self):
        f=ROOT/'docs/evidence'
        raw=[(f/n).read_bytes() for n in ('rsssf-serie-b-1992-original.bin','rsssf-serie-c-1992-original.bin','rsssf-seletiva-1993-original.bin')]
        for i in range(3):
            modified=raw.copy();modified[i]+=b' '
            with self.assertRaisesRegex(ValueError,'Original RSSSF alterado'):
                replay(*modified)
