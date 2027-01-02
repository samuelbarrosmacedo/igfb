import unittest
from igfb_agent.observatory import build_observatory
from igfb_agent.public_export import build_public_data

class GauchoEditorialTests(unittest.TestCase):
    def test_finished_editions_and_recent_final_legs(self):
        doc = build_observatory(current_year=2027)
        comp = next(c for c in doc["competitions"] if c["id"] == "gaucho")
        self.assertIsNone(comp["scoring_category"])
        self.assertEqual(comp["state"], "RS")
        editions = [e for e in doc["editions"] if e["competition_id"] == "gaucho"]
        self.assertEqual({e["year"] for e in editions}, {2024, 2025, 2026})
        self.assertTrue(all(e["status"] == "finished" for e in editions))
        for year, champ, vice, scores, aggregate in [
            (2025, "internacional", "gremio", [(0,2),(1,1)], (3,1)),
            (2026, "gremio", "internacional", [(3,0),(1,1)], (4,1)),
        ]:
            with self.subTest(year=year):
                rows = [r for r in doc["records"] if r["edition_id"] == f"gaucho:{year}"]
                self.assertEqual(len(rows), 4)
                self.assertTrue(all(r["status"] == "official_final" for r in rows))
                standings = sorted((r for r in rows if r["kind"] == "standing"), key=lambda r: r["position"])
                self.assertEqual([r["club_ids"] for r in standings], [[champ],[vice]])
                self.assertTrue(all(r["value"] is None for r in standings))
                matches = sorted((r for r in rows if r["kind"] == "match"), key=lambda r: r["played_at"])
                self.assertEqual([r["club_ids"] for r in matches], [["gremio","internacional"],["internacional","gremio"]])
                self.assertEqual([(r["home_score"],r["away_score"]) for r in matches], scores)
                goals = {champ:0, vice:0}
                for r in matches:
                    for c,g in zip(r["club_ids"], (r["home_score"],r["away_score"])):
                        goals[c] += g
                self.assertEqual((goals[champ],goals[vice]), aggregate)

    def test_editorial_does_not_authorize_ranking(self):
        rank = build_public_data(current_year=2027)["ranking.json"]
        self.assertFalse(rank["publication_authorized"])
        self.assertEqual(rank["ranking"], [])
