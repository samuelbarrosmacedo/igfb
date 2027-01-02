import unittest
from igfb_agent.public_export import build_public_data
from igfb_agent.editorial_cups import build_editorial_cups

class CandangaoEditorial(unittest.TestCase):
    def test_final_and_identities(self):
        pub=build_public_data(current_year=2027)
        doc=pub['observatory.json']
        comp=next(c for c in doc['competitions'] if c['id']=='candangao')
        self.assertEqual((comp['state'],comp['scoring_category']),('DF',None))
        clubs={c['id']:c for c in doc['clubs']}
        for cid in ('capital_df','ceilandia_df','sobradinho_df'):
            self.assertEqual(clubs[cid]['state'],'DF')
            self.assertTrue(clubs[cid]['identity_source_ids'])
        self.assertNotEqual(clubs['capital_df']['official_name'],clubs['ceilandia_df']['official_name'])
        static={(e['competition'],e['year']):e for e in build_editorial_cups()}
        for yr,c,v,expected,pen in [
            (2024,'ceilandia_df','capital_df',[('ceilandia_df','capital_df',1,1,'2024-03-31T15:30:00-03:00'),('capital_df','ceilandia_df',0,0,'2024-04-06T15:00:00-03:00')],'Pênaltis 3–4'),
            (2025,'gama_df','capital_df',[('capital_df','gama_df',1,1,'2025-03-29T16:00:00-03:00')],'Pênaltis 1–3'),
            (2026,'gama_df','sobradinho_df',[('gama_df','sobradinho_df',0,0,'2026-03-21T16:00:00-03:00')],'Pênaltis 5–4')]:
            with self.subTest(year=yr):
                rows=[r for r in doc['records'] if r['edition_id']==f'candangao:{yr}']
                self.assertEqual(len(rows),2+len(expected))
                self.assertTrue(all(r['value'] is None and r['status']=='official_final' for r in rows))
                st=sorted((r for r in rows if r['kind']=='standing'),key=lambda r:r['position'])
                self.assertEqual([(r['position'],r['club_ids']) for r in st],[(1,[c]),(2,[v])])
                matches=sorted((r for r in rows if r['kind']=='match'),key=lambda r:r['played_at'])
                self.assertEqual([(*r['club_ids'],r['home_score'],r['away_score'],r['played_at']) for r in matches],expected)
                self.assertIn(pen,matches[-1]['label'])
                self.assertEqual([r['clubId'] for r in static['candangao',yr]['rows']],[c,v])
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])
