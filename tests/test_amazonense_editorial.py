import unittest
from igfb_agent.public_export import build_public_data
from igfb_agent.editorial_cups import build_editorial_cups

class AmazonenseEditorial(unittest.TestCase):
    def test_finais_gerais_horario_local(self):
        pub=build_public_data(current_year=2027)
        doc=pub["observatory.json"]
        comp=next(c for c in doc["competitions"] if c["id"]=="amazonense")
        self.assertEqual((comp["state"],comp["scoring_category"]),("AM",None))
        static={(e["competition"],e["year"]):e for e in build_editorial_cups()}
        for yr,c,v,match,pen in [
            (2024,"manaus","amazonas_saf",("manaus","amazonas_saf",1,1,"2024-04-14T17:00:00-04:00"),"Pênaltis 4–2"),
            (2025,"amazonas_saf","nacional_am",("nacional_am","amazonas_saf",1,2,"2025-04-01T20:00:00-04:00"),None),
            (2026,"nacional_am","amazonas_saf",("nacional_am","amazonas_saf",2,1,"2026-03-21T15:30:00-04:00"),None),
        ]:
            with self.subTest(year=yr):
                rows=[r for r in doc["records"] if r["edition_id"]==f"amazonense:{yr}"]
                self.assertEqual(len(rows),3)
                self.assertTrue(all(r["value"] is None and r["status"]=="official_final" for r in rows))
                st=sorted((r for r in rows if r["kind"]=="standing"),key=lambda r:r["position"])
                self.assertEqual([(r["position"],r["club_ids"]) for r in st],[(1,[c]),(2,[v])])
                matches=[r for r in rows if r["kind"]=="match"]
                self.assertEqual(len(matches),1)
                r=matches[0]
                self.assertEqual((*r["club_ids"],r["home_score"],r["away_score"],r["played_at"]),match)
                if pen: self.assertIn(pen,r["label"])
                self.assertEqual([r["clubId"] for r in static["amazonense",yr]["rows"]],[c,v])
        self.assertEqual(pub["manifest.json"]["approved_results"],54)
        self.assertFalse(pub["ranking.json"]["publication_authorized"])
        self.assertEqual(pub["ranking.json"]["ranking"],[])
