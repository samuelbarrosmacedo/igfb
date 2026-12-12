from unittest import TestCase

from igfb_agent.serie_a_modern_placement_ledger import (
    _sources, reconcile, verify_ledger,
)


class ModernPlacementLedgerTest(TestCase):
    def test_materializes_only_documentary_placements(self):
        ledger = verify_ledger()
        self.assertEqual(ledger["placement_count"], 46)
        self.assertEqual(ledger["approved_results"], 0)
        self.assertIs(ledger["eligibility_decided"], False)
        self.assertIs(ledger["ranking_authorized"], False)
        self.assertEqual([e["year"] for e in ledger["editions"]], list(range(2003, 2026)))
        by_year = {e["year"]: e for e in ledger["editions"]}
        self.assertEqual(by_year[2016]["administrative_difference"]["rsssf_played"]["played"], 37)
        self.assertEqual(by_year[2016]["administrative_difference"]["fgf_administrative"]["played"], 38)
        self.assertEqual(len(by_year[2021]["sources"]), 2)

    def test_rejects_multiple_mirrors_of_the_same_archive(self):
        with self.assertRaisesRegex(ValueError, "duas famílias"):
            _sources({"sources": [{"url": "https://www.rsssf.org/a", "sha256": "a" * 64},
                                  {"url": "https://www.rsssfbrasil.com/b"}]})

    def test_rejects_missing_year_or_collision_with_accepted_finalist(self):
        with self.assertRaisesRegex(ValueError, "Cobertura"):
            reconcile([], {}, {}, set())
        rows = [{"year": y, "edition_id": f"brasileirao:{y}",
                 "third_club_id": "a", "fourth_club_id": "b"} for y in range(2003, 2026)]
        with self.assertRaisesRegex(ValueError, "duplicada"):
            reconcile(rows, {2003: "a"}, {2003: "c"}, {"a", "b", "c"})
