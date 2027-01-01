import json
import unittest
from zipfile import ZipFile

from igfb_agent.serie_a_placement_1977_replay import ARCHIVE, ROOT, RECEIPT, replay, run, stats

class Placement1977ReplayTest(unittest.TestCase):
    def test_exact_receipt(self):
        receipt = json.loads((ROOT/RECEIPT).read_text())
        self.assertEqual(run(), receipt)
        self.assertEqual(receipt["scope"], "candidate_only")
        self.assertEqual(receipt["organizer_placement_rule"], "not_located")

    def test_campaigns(self):
        a,b = run()["records"]
        self.assertEqual((a["club"],a["archive_position"],a["statistics"]),("operario_campo_grande",3,[20,6,4,6,4,28,16,32]))
        self.assertEqual((b["club"],b["archive_position"],b["statistics"]),("londrina",4,[20,4,6,4,6,33,28,28]))
        self.assertEqual(a["semifinal"]["scores"], [[0,3],[1,0]])
        self.assertEqual(b["semifinal"]["scores"], [[2,4],[2,2]])

    def test_points_convention(self):
        self.assertEqual(stats([(2,0),(2,1),(1,1),(0,1)]), [4,1,1,1,1,5,3,6])

    def test_reject_modified_source(self):
        with ZipFile(ROOT/ARCHIVE) as z:
            raw = z.read("br1977.bin")
        with self.assertRaises(ValueError):
            replay(raw+b" ")
