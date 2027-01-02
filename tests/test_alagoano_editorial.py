import unittest
from igfb_agent.public_export import build_public_data
from igfb_agent.editorial_cups import build_editorial_cups

class AlagoanoEditorial(unittest.TestCase):
    def test_final_tres_edicoes(self):
        pub=build_public_data(current_year=2027)
        doc=pub["observatory.json"]
        comp=next(c for c in doc["competitions"] if c["id"]=="alagoano")
        self.assertEqual((comp["state"],comp["scoring_category"]),("AL",None))
        static={(e["competition"],e["year"]):e for e in build_editorial_cups()}
        for yr,expected,agg in [
            (2024,[("asa","crb",0,1,"2024-03-30T17:00:00-03:00"),("crb","asa",3,1,"2024-04-06T17:00:00-03:00")],(4,1)),
            (2025,[("asa","crb",2,2,"2025-03-08T16:00:00-03:00"),("crb","asa",2,1,"2025-03-15T16:00:00-03:00")],(4,3)),
            (2026,[("crb","asa",3,0,"2026-02-28T16:00:00-03:00"),("asa","crb",1,1,"2026-03-07T16:00:00-03:00")],(4,1)),
        ]:
            with self.subTest(year=yr):
                rows=[r for r in doc["records"] if r["edition_id"]==f"alagoano:{yr}"]
                self.assertEqual(len(rows),4)
                self.assertTrue(all(r["value"] is None and r["status"]=="official_final" for r in rows))
                standings=sorted((r for r in rows if r["kind"]=="standing"),key=lambda r:r["position"])
                self.assertEqual([(r["position"],r["club_ids"]) for r in standings],[(1,["crb"]),(2,["asa"])])
                matches=sorted((r for r in rows if r["kind"]=="match"),key=lambda r:r["played_at"])
                self.assertEqual([(*r["club_ids"],r["home_score"],r["away_score"],r["played_at"]) for r in matches],expected)
                goals={"crb":0,"asa":0}
                for r in matches:
                    for club,g in zip(r["club_ids"],(r["home_score"],r["away_score"])): goals[club]+=g
                self.assertEqual((goals["crb"],goals["asa"]),agg)
                self.assertEqual([r["clubId"] for r in static["alagoano",yr]["rows"]],["crb","asa"])
        self.assertEqual(pub["manifest.json"]["approved_results"],54)
        self.assertFalse(pub["ranking.json"]["publication_authorized"])
        self.assertEqual(pub["ranking.json"]["ranking"],[])
