import unittest
from unittest.mock import patch
from igfb_agent.serie_a_modern_placement_acceptance import (
    ROOT, ORIGINAL_2021, load_accepted_modern_placements, read_complete_2021,
)
from igfb_agent.serie_a_modern_placement_ledger import verify_ledger


class ModernPlacementAcceptanceTests(unittest.TestCase):
    def test_23_pairs_and_2021_clubs(self):
        rows = load_accepted_modern_placements()
        self.assertEqual(len(rows), 46)
        self.assertEqual(len({r.edition_id for r in rows}), 23)
        self.assertEqual({(r.club, r.outcome) for r in rows if r.year == 2021},
                         {("palmeiras", "third"), ("fortaleza", "fourth")})

    def test_rejects_altered_archival_bytes(self):
        with self.assertRaisesRegex(ValueError, "original"):
            read_complete_2021((ROOT / ORIGINAL_2021).read_bytes() + b"\n")

    def test_requires_2016_difference_to_remain_visible(self):
        ledger = verify_ledger()
        entry = next(e for e in ledger["editions"] if e["year"] == 2016)
        entry.pop("administrative_difference")
        with patch("igfb_agent.serie_a_modern_placement_acceptance.verify_ledger", return_value=ledger):
            with self.assertRaisesRegex(ValueError, "2016"):
                load_accepted_modern_placements()
