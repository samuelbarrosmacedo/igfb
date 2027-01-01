import json
import unittest
from zipfile import ZipFile
from igfb_agent.serie_a_placement_1982_replay import ARCHIVE, ROOT, RECEIPT, run, replay

class Placement1982ReplayTest(unittest.TestCase):
    def test_exact_receipt(self):
        report = run()
        self.assertEqual(report, json.loads((ROOT/RECEIPT).read_text()))
        self.assertEqual(report["scope"], "candidate_only")
        self.assertEqual(report["organizer_placement_rule"], "not_located")
        self.assertEqual(report["club_petition"]["status"], "request_not_organizer_decision")

    def test_campaigns(self):
        g,c = run()["records"]
        self.assertEqual((g["club"],g["archive_position"],g["statistics"]),("guarani",3,[20,14,3,3,53,22,31]))
        self.assertEqual((c["club"],c["archive_position"],c["statistics"]),("corinthians",4,[12,6,2,4,19,15,14]))
        self.assertEqual(c["phases"][0]["group"],"K")
        self.assertEqual([len(p["matches"]) for p in g["phases"]],[8,6,2,2,2])
        self.assertEqual([len(p["matches"]) for p in c["phases"]],[6,2,2,2])

    def test_reject_changed_archive(self):
        with ZipFile(ROOT/ARCHIVE) as z:
            raw = z.read("br1982.bin")
        with self.assertRaises(ValueError):
            replay(raw+b" ")
