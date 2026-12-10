from pathlib import Path
from unittest import TestCase
from zipfile import ZipFile

from igfb_agent.serie_a_placement_2018_2019 import _supplement_positions, build_placement_review
from igfb_agent.serie_a_runner_up_packet import SUPPLEMENT


class PlacementReviewTest(TestCase):
    def test_crosschecked_editions_and_documentary_state(self):
        p = build_placement_review()
        self.assertEqual(p["positions_documented"], 4)
        self.assertEqual(p["approved_results"], 0)
        self.assertIs(p["ranking_authorized"], False)
        self.assertEqual([(r["year"], r["third_club_id"], r["fourth_club_id"]) for r in p["editions"]],
                         [(2018, "internacional", "gremio"), (2019, "palmeiras", "gremio")])

    def test_restrict_combined_2019_document_to_final_serie_a(self):
        with ZipFile(Path(__file__).resolve().parents[1] / SUPPLEMENT) as z:
            raw = z.read("braz2019.html")
        # Both tiers have 20 clubs and 38 games. Only the section proves the tier.
        self.assertIn(b"3.Coritiba", raw)
        self.assertEqual([n for n, _ in _supplement_positions(raw)], ["Palmeiras", "Grêmio"])
        with self.assertRaisesRegex(ValueError, "Hash"):
            _supplement_positions(raw + b" ")
