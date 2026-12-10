import copy
import unittest

from igfb_agent.serie_a_identity_review import CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW
from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_1971_1972 import build_review as first
from igfb_agent.serie_a_participation_1973_1974 import build_review as second
from igfb_agent.serie_a_historical_identity_overlay import build_overlay, build_review


class HistoricalIdentityOverlayTest(unittest.TestCase):
    def test_overlay_preserves_source_coordinates_and_gb(self):
        editions = first()["editions"] + second()["editions"]
        original = copy.deepcopy(editions)
        result = build_overlay(editions)
        self.assertEqual(editions, original)
        self.assertEqual([result[key] for key in ("canonical_count", "base_null_count", "proposed_count",
                                                  "proposed_distinct_ids", "remaining_unproposed_count")],
                         [76, 50, 20, 9, 30])
        self.assertEqual(result["approved_results"], 0)
        self.assertIs(result["ranking_authorized"], False)
        for row, base in zip(result["rows"], [row for e in editions for row in e["participants"]], strict=True):
            self.assertEqual({key: row[key] for key in base}, base)
            if row["club_id_candidate"]:
                self.assertIsNone(row["club_id"])
                self.assertIs(row["approved"], False)
                self.assertTrue(row["identity_evidence_url"].startswith("https://"))
        americas = [row for row in result["rows"] if row["source_name"] in
                    {"América FC", "AMÉRICA Futebol Clube"}]
        for uf, club, count in (("GB", None, 4), ("MG", "america_mg", 4), ("RN", "america_rn", 2)):
            self.assertEqual([row["club_id_candidate"] for row in americas if row["source_uf"] == uf],
                             [club] * count)
        goias = next(row for row in result["rows"] if row["year"] == 1974 and row["club_id_candidate"] == "goias")
        self.assertIsNone(goias["source_uf"])
        self.assertIs(goias["roster_listed"], False)
        self.assertEqual(goias["identity_method"], "table_and_game_with_club_confirmation")

    def test_rejects_coordinate_and_game_drift(self):
        editions = first()["editions"] + second()["editions"]
        renamed = copy.deepcopy(editions)
        next(row for row in renamed[0]["participants"] if row["source_uf"] == "MG"
             and row["source_name"] == "América FC")["source_name"] = "AMÉRICA FC"
        with self.assertRaisesRegex(ValueError, "Cobertura"):
            build_overlay(renamed)
        moved = copy.deepcopy(editions)
        moved[0]["evidence_id"] = "rsssf-a-1972"
        with self.assertRaisesRegex(ValueError, "Edição"):
            build_overlay(moved)
        next(game for game in editions[-1]["opening_games"]["B"]
             if game["home"] == "Goiás" and game["away"] == "Sport")["home_goals"] = 2
        with self.assertRaisesRegex(ValueError, "Goiás 1974"):
            build_overlay(editions)

    def test_public_export_is_unchanged(self):
        export_options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**export_options)
        result = build_review()
        self.assertEqual(build_public_data(**export_options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertIs(before["ranking.json"]["publication_authorized"], False)
        self.assertLessEqual({row["club_id_candidate"] for row in result["rows"] if row["club_id_candidate"]}
                             & {club["id"] for club in before["observatory.json"]["clubs"]}, CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW)
