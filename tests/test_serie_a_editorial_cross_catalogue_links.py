import unittest
from collections import Counter

from igfb_agent.editorial_standings import COPA_CARDS_IN_SERIE_A, build_standings
from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_identity_review import COPA_FINAL_CATALOG_ONLY, build_identity_review


class SerieAEditorialCrossCatalogueLinksTest(unittest.TestCase):
    def test_reuse_existing_cards_without_approving_occurrences(self):
        previous = build_identity_review()
        tables = build_standings()
        editorial = {(t["year"], r[0], r[1]): r[2] for t in tables for r in t["rows"]
                     if r[2] in COPA_FINAL_CATALOG_ONLY}
        self.assertEqual(editorial, COPA_CARDS_IN_SERIE_A)
        self.assertEqual(Counter(editorial.values()), {"figueirense": 11, "santo_andre": 1, "brasiliense": 1})
        self.assertEqual(sum(bool(r[2]) for t in tables[:-1] for r in t["rows"]), 470)
        unresolved = [r for r in previous["rows"] if r["club_id_candidate"] in COPA_FINAL_CATALOG_ONLY]
        self.assertEqual(len(unresolved), 13)
        self.assertTrue(all(r["approved"] is False and r["status"] == "proposed_identity_candidate"
                            and r["source_kind"] == "archived_rsssf" for r in unresolved))
        self.assertEqual(previous, build_identity_review())
        public = build_public_data(current_year=2026)
        self.assertEqual(len(public["clubs.json"]["clubs"]), 145)
        self.assertEqual(public["manifest.json"]["approved_results"], 54)
        self.assertIs(public["ranking.json"]["publication_authorized"], False)
        self.assertEqual(public["ranking.json"]["ranking"], [])
