import unittest
from igfb_agent.public_export import build_public_data
from igfb_agent.editorial_cups import build_editorial_cups

class GoianoEditorial(unittest.TestCase):
    def test_identity_and_finals(self):
        pub=build_public_data(current_year=2027)
        doc=pub["observatory.json"]
        clubs={c["id"]:c for c in doc["clubs"]}
        self.assertEqual(len(clubs),215)
        self.assertEqual((clubs["anapolis_go"]["official_name"],clubs["anapolis_go"]["state"],clubs["anapolis_go"]["city"]),("Anápolis Futebol Clube","GO","Anápolis"))
        self.assertNotEqual(clubs["anapolis_go"]["id"],clubs["anapolina_go_historico"]["id"])
        comp=next(c for c in doc["competitions"] if c["id"]=="goiano")
        self.assertEqual((comp["state"],comp["scoring_category"]),("GO",None))
        static={(e["competition"],e["year"]):e for e in build_editorial_cups()}
        for yr,c,v,expected,aggregate in [
            (2024,"atletico_go","vila_nova_go",[("vila_nova_go","atletico_go",0,2,"2024-03-31T16:00:00-03:00"),("atletico_go","vila_nova_go",3,1,"2024-04-07T16:00:00-03:00")],(5,1)),
            (2025,"vila_nova_go","anapolis_go",[("anapolis_go","vila_nova_go",2,0,"2025-03-23T17:00:00-03:00"),("vila_nova_go","anapolis_go",3,0,"2025-03-30T17:00:00-03:00")],(3,2)),
            (2026,"goias","atletico_go",[("atletico_go","goias",0,2,"2026-03-07T16:00:00-03:00"),("goias","atletico_go",0,0,"2026-03-15T16:00:00-03:00")],(2,0)),
        ]:
            with self.subTest(year=yr):
                rows=[r for r in doc["records"] if r["edition_id"]==f"goiano:{yr}"]
                self.assertEqual(len(rows),4)
                self.assertTrue(all(r["value"] is None and r["status"]=="official_final" for r in rows))
                standings=sorted((r for r in rows if r["kind"]=="standing"),key=lambda r:r["position"])
                self.assertEqual([(r["position"],r["club_ids"]) for r in standings],[(1,[c]),(2,[v])])
                matches=sorted((r for r in rows if r["kind"]=="match"),key=lambda r:r["played_at"])
                self.assertEqual([(*r["club_ids"],r["home_score"],r["away_score"],r["played_at"]) for r in matches],expected)
                goals={c:0,v:0}
                for r in matches:
                    for club,g in zip(r["club_ids"],(r["home_score"],r["away_score"])):goals[club]+=g
                self.assertEqual((goals[c],goals[v]),aggregate)
                self.assertEqual([r["clubId"] for r in static["goiano",yr]["rows"]],[c,v])
        self.assertEqual(pub["manifest.json"]["approved_results"],54)
        self.assertFalse(pub["ranking.json"]["publication_authorized"])
        self.assertEqual(pub["ranking.json"]["ranking"],[])
