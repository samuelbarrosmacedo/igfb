import json
import unittest
from zipfile import ZipFile
from igfb_agent.serie_a_placement_1973_1974_replay import ARCHIVE,ROOT,RECEIPT,replay,run

class Placement1973and1974ReplayTest(unittest.TestCase):
    def test_receipt(self):
        data=run()
        self.assertEqual(data,json.loads((ROOT/RECEIPT).read_text()))
        self.assertTrue(all(x["scope"]=="candidate_only" and x["organizer_placement_rule"]=="not_located" for x in data["editions"]))

    def test_four_campaigns(self):
        a,b=run()["editions"]
        self.assertEqual([x["statistics"] for x in a["records"]],[[40,19,14,7,48,28,52],[40,17,13,10,37,31,47]])
        self.assertEqual([x["statistics"] for x in b["records"]],[[27,13,8,6,41,25,34],[27,12,10,5,40,26,34]])
        for e in (a,b):
            self.assertEqual([x["archive_position"] for x in e["records"]],[3,4])
            self.assertEqual(e["comparison"]["final_points"],[2,2])

    def test_misleading_tiebreakers(self):
        a,b=[e["comparison"] for e in run()["editions"]]
        self.assertEqual(a["final_wins"],[1,1])
        self.assertGreater(a["final_goal_difference"][0],a["final_goal_difference"][1])
        self.assertEqual(b["all_points"],[34,34])
        self.assertLess(b["final_goal_difference"][0],b["final_goal_difference"][1])
        self.assertGreater(b["final_wins"][0],b["final_wins"][1])
        self.assertGreater(b["all_wins"][0],b["all_wins"][1])

    def test_reject_wrong_or_modified_archive(self):
        with ZipFile(ROOT/ARCHIVE) as z:
            raw=z.read("br1973.bin")
        for year,data in ((1974,raw),(1973,raw+b" ")):
            with self.assertRaises(ValueError):
                replay(year,data)
