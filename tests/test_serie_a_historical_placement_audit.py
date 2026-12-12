from unittest import TestCase
from zipfile import ZipFile

from igfb_agent.serie_a_historical_placement_audit import build_review, validate_edition
from igfb_agent.serie_a_standings_review import ARCHIVE, ROOT


class HistoricalPlacementAuditTest(TestCase):
    def test_does_not_turn_playoff_losers_into_ordered_places(self):
        report = build_review()
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)
        one, two, three = report["editions"]
        self.assertEqual([e["year"] for e in (one, two, three)], [2000, 2001, 2002])
        self.assertEqual([len(e["ties"]) for e in report["editions"]], [2, 2, 2])
        self.assertIsNone(one["third_documented"])
        self.assertIsNone(two["third_documented"])
        self.assertEqual(three["third_documented"], "gremio")
        self.assertTrue(all(e["fourth_documented"] is None for e in report["editions"]))

    def test_requires_the_exact_original(self):
        with ZipFile(ROOT / ARCHIVE) as archive:
            raw = archive.read("br2002.bin")
        with self.assertRaisesRegex(ValueError, "RSSSF"):
            validate_edition(2002, raw + b" ")
