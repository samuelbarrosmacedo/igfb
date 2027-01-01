import json
import unittest
from zipfile import ZipFile
from igfb_agent.serie_a_placement_1975_replay import ARCHIVE, ROOT, RECEIPT, run, replay

class Placement1975ReplayTest(unittest.TestCase):
    def test_exact_receipt(self):
        r=run()
        self.assertEqual(r,json.loads((ROOT/RECEIPT).read_text()))
        self.assertEqual((r['scope'],r['terminal_heading'],r['organizer_placement_rule']),('candidate_only','Table','not_located'))

    def test_campaigns(self):
        f,s=run()['records']
        self.assertEqual((f['club'],f['archive_position'],f['before_semifinal'],f['statistics']),('fluminense',3,[27,12,4,4,7,51,24,48],[28,12,4,4,8,51,26,48]))
        self.assertEqual((s['club'],s['archive_position'],s['before_semifinal'],s['statistics']),('santa_cruz',4,[28,6,7,10,5,40,24,42],[29,6,7,10,6,42,27,42]))
        self.assertEqual(f['semifinal'],['Internacional',0,2])
        self.assertEqual(s['semifinal'],['Cruzeiro',2,3])
        self.assertIsNone(s['phases'][0]['archive_position'])

    def test_reject_modified_archive(self):
        with ZipFile(ROOT/ARCHIVE) as z:
            raw=z.read('br1975.bin')
        with self.assertRaises(ValueError): replay(raw+b' ')
