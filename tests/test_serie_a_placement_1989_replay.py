import unittest
from zipfile import ZipFile
from igfb_agent.serie_a_placement_1989_replay import (
    ARCHIVE, ROOT, replay, verify_receipt, games,
)

class TestReplay1989(unittest.TestCase):
    def test_reproducible_receipt(self):
        r=verify_receipt()
        self.assertEqual(r["match_counts"],{"first_a":55,"first_b":55,"cross":64})
        self.assertEqual([(x["name"],x["statistics"][6],x["statistics"][1]) for x in r["nonfinalists"][:3]],
                         [("Cruzeiro",23,9),("Botafogo",22,9),("Palmeiras",22,8)])
        self.assertEqual(r["retained_in_1990"],16)
        self.assertEqual(r["article_57"],"not_located")
        self.assertEqual(r["approved_results"],0)
        self.assertFalse(r["ranking_authorized"])

    def test_bad_match(self):
        with self.assertRaises(ValueError):
            games(["Botafogo 3-x Cruzeiro"])

    def test_changed_score(self):
        with ZipFile(ROOT/ARCHIVE) as z:
            a,b=z.read("br1989.bin"),z.read("br1990.bin")
        modified=a.replace(b"1-2  Cruzeiro",b"2-2  Cruzeiro",1)
        self.assertNotEqual(a,modified)
        with self.assertRaises(ValueError):
            replay(modified,b)
