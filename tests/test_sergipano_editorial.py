import unittest
from igfb_agent.public_export import build_public_data
from igfb_agent.editorial_cups import build_editorial_cups

class SergipanoEditorial(unittest.TestCase):
    def test_finals_and_identity(self):
        pub=build_public_data(current_year=2027)
        obs=pub['observatory.json']
        comp=next(c for c in obs['competitions'] if c['id']=='sergipano')
        self.assertEqual((comp['state'],comp['scoring_category']),('SE',None))
        clubs={c['id']:c for c in obs['clubs']}
        self.assertEqual((clubs['itabaiana_se']['official_name'],clubs['itabaiana_se']['city']),('Associação Olímpica de Itabaiana','Itabaiana'))
        static={(e['competition'],e['year']):e for e in build_editorial_cups()}
        for yr,c,v,games,pen in [
            (2024,'confianca','sergipe',[('sergipe','confianca',1,1,'2024-04-10T20:15:00-03:00'),('confianca','sergipe',0,0,'2024-04-13T16:00:00-03:00')],'Pênaltis 5–4'),
            (2025,'confianca','itabaiana_se',[('itabaiana_se','confianca',1,2,'2025-03-22T16:30:00-03:00'),('confianca','itabaiana_se',1,1,'2025-03-29T16:30:00-03:00')],None),
            (2026,'sergipe','confianca',[('confianca','sergipe',1,1,'2026-03-07T16:00:00-03:00'),('sergipe','confianca',1,0,'2026-03-14T16:00:00-03:00')],None)]:
            with self.subTest(year=yr):
                rows=[r for r in obs['records'] if r['edition_id']==f'sergipano:{yr}']
                self.assertEqual(len(rows),4)
                self.assertTrue(all(r['status']=='official_final' and r['value'] is None for r in rows))
                self.assertEqual([(r['position'],r['club_ids']) for r in rows if r['kind']=='standing'],[(1,[c]),(2,[v])])
                matches=sorted((r for r in rows if r['kind']=='match'),key=lambda r:r['played_at'])
                self.assertEqual([(*r['club_ids'],r['home_score'],r['away_score'],r['played_at']) for r in matches],games)
                if pen:self.assertIn(pen,matches[-1]['label'])
                self.assertEqual([r['clubId'] for r in static['sergipano',yr]['rows']],[c,v])
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])
