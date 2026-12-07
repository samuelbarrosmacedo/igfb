import copy
import json
import unittest
from igfb_agent.world_champion_review import PATH, ROOT, build_review, validate_review

class WorldChampionReviewTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / PATH).read_text(encoding="utf-8"))
        self.catalog = json.loads((ROOT / "config/observatory.json").read_text(encoding="utf-8"))

    def test_real_batch(self):
        result = build_review()
        self.assertEqual(result["editions_checked"], 55)
        self.assertEqual(len(result["candidates"]), 8)
        self.assertEqual(result["approved_results"], 0)
        self.assertFalse(result["ranking_authorized"])
        self.assertEqual(sum(r["competition"] == "world_classic" for r in result["candidates"]), 4)

    def test_distinct_2000_2025_formats(self):
        result = build_review()
        self.assertEqual([r["club_id"] for r in result["candidates"] if r["year"] == 2000], ["corinthians"])
        self.assertEqual(len([r for r in result["external_champions_context"] if r["year"] == 2025]), 2)

    def test_reject_duplicate(self):
        self.data["candidates"].append(copy.deepcopy(self.data["candidates"][0]))
        with self.assertRaises(ValueError):
            validate_review(self.data, self.catalog)

    def test_reject_promotion(self):
        self.data["candidates"][0]["approved"] = True
        with self.assertRaises(ValueError):
            validate_review(self.data, self.catalog)

    def test_reject_category_change(self):
        self.data["candidates"][0]["competition"] = "world_fifa_annual"
        with self.assertRaises(ValueError):
            validate_review(self.data, self.catalog)

    def test_reject_incomplete_coverage(self):
        self.data["coverage"][0]["years"].remove(1971)
        with self.assertRaises(ValueError):
            validate_review(self.data, self.catalog)

    def test_reject_unknown_source(self):
        self.data["candidates"][0]["source_ids"].append("missing")
        with self.assertRaises(ValueError):
            validate_review(self.data, self.catalog)
