import unittest
from zipfile import ZipFile
from igfb_agent.serie_b_context_1999_2000 import build_context,replay,ROOT,ARCHIVE
from igfb_agent.m07_accepted_results_audit import _recognized_outcome
from igfb_agent.scoring import Result

class Context1999Tests(unittest.TestCase):
    def test_context_not_ordinary_descent(self):
        r=build_context()
        self.assertEqual((r['first_phase_matches'],r['campaign_differences'],r['alias_count']),(231,[],2))
        self.assertEqual(set(r['marked']),{'União São João','Criciúma','Paysandu','Tuna Luso','América-RN','Desportiva'})
        self.assertEqual([n for n,v in r['marked'].items() if v['module_2000']=='Green'],['Tuna Luso'])
        self.assertEqual(sum(v['module_2000']=='Yellow' for v in r['marked'].values()),5)
        self.assertFalse(r['ordinary_b_c_equivalence_inferred'])
        self.assertEqual(r['canonical_results'],[])
        self.assertFalse(_recognized_outcome(Result('paysandu',1999,'relegation_b_c','relegated','serie-b-contexto-1999-2000',True,'relegation_b_c:1999')))
    def test_source_hash_guards(self):
        b=(ROOT/'docs/evidence/rsssf-serie-b-1999-original.bin').read_bytes()
        with ZipFile(ROOT/ARCHIVE) as z:
            j=z.read('br2000.bin')
        for x,y in ((b+b' ',j),(b,j+b' ')):
            with self.assertRaisesRegex(ValueError,'Original RSSSF alterado'):
                replay(x,y)
