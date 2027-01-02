import unittest
from igfb_agent.observatory import build_observatory
from igfb_agent.public_export import build_public_data
from igfb_agent.editorial_cups import build_editorial_cups

class Estaduais2024Editorial(unittest.TestCase):
    def test_finais(self):
        doc=build_observatory(current_year=2027)
        for comp,c,v,results,agg in [
            ("gaucho","gremio","juventude",[( "juventude","gremio",0,0,"2024-03-30T16:30:00-03:00"),("gremio","juventude",3,1,"2024-04-06T16:30:00-03:00")],(3,1)),
            ("baiano","vitoria","bahia",[("vitoria","bahia",3,2,"2024-03-31T16:00:00-03:00"),("bahia","vitoria",1,1,"2024-04-07T16:00:00-03:00")],(4,3)),
            ("paraense","paysandu","remo",[("remo","paysandu",0,2,"2024-04-07T17:00:00-03:00"),("paysandu","remo",1,1,"2024-04-14T17:00:00-03:00")],(3,1)),
        ]:
            with self.subTest(comp=comp):
                eid=f"{comp}:2024"
                edition=next(e for e in doc["editions"] if e["id"]==eid)
                self.assertEqual((edition["status"],edition["participant_ids"]),("finished",[]))
                rows=[r for r in doc["records"] if r["edition_id"]==eid]
                self.assertEqual(len(rows),4)
                self.assertTrue(all(r["status"]=="official_final" and r["value"] is None for r in rows))
                standings=sorted((r for r in rows if r["kind"]=="standing"),key=lambda r:r["position"])
                self.assertEqual([(r["position"],r["club_ids"]) for r in standings],[(1,[c]),(2,[v])])
                matches=sorted((r for r in rows if r["kind"]=="match"),key=lambda r:r["played_at"])
                self.assertEqual([(*r["club_ids"],r["home_score"],r["away_score"],r["played_at"]) for r in matches],results)
                goals={c:0,v:0}
                for r in matches:
                    for club,g in zip(r["club_ids"],(r["home_score"],r["away_score"])): goals[club]+=g
                self.assertEqual((goals[c],goals[v]),agg)
                self.assertIsNone(next(x for x in doc["competitions"] if x["id"]==comp)["scoring_category"])
                item=next(x for x in build_editorial_cups() if (x["competition"],x["year"])==(comp,2024))
                self.assertEqual([x["clubId"] for x in item["rows"]],[c,v])

    def test_sem_pontos(self):
        pub=build_public_data(current_year=2027)
        self.assertEqual(pub["manifest.json"]["approved_results"],54)
        self.assertFalse(pub["ranking.json"]["publication_authorized"])
        self.assertEqual(pub["ranking.json"]["ranking"],[])
