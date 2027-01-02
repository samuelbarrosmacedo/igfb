import unittest
from igfb_agent.public_export import build_public_data
from igfb_agent.editorial_cups import build_editorial_cups

class ParaibanoEditorial(unittest.TestCase):
    def test_finals_and_distinct_botafogos(self):
        pub=build_public_data(current_year=2027)
        obs=pub['observatory.json']
        comp=next(c for c in obs['competitions'] if c['id']=='paraibano')
        self.assertEqual((comp['state'],comp['scoring_category']),('PB',None))
        clubs={c['id']:c for c in obs['clubs']}
        self.assertEqual([clubs[c]['state'] for c in ['botafogo','botafogo_sp','botafogo_pb']],['RJ','SP','PB'])
        self.assertEqual(clubs['botafogo_pb']['city'],'João Pessoa')
        self.assertEqual(clubs['sousa_pb']['city'],'Sousa')
        static={(e['competition'],e['year']):e for e in build_editorial_cups()}
        for yr,c,v,games,pen in [
            (2024,'sousa_pb','botafogo_pb',[(0,0,'2024-04-06T16:30:00-03:00'),(1,1,'2024-04-13T16:30:00-03:00')],'Pênaltis 3–4'),
            (2025,'sousa_pb','botafogo_pb',[(1,0,'2025-03-23T17:00:00-03:00'),(1,1,'2025-03-30T16:00:00-03:00')],None),
            (2026,'botafogo_pb','sousa_pb',[(1,2,'2026-03-15T17:00:00-03:00'),(0,0,'2026-03-21T16:45:00-03:00')],None)]:
            with self.subTest(year=yr):
                rows=[r for r in obs['records'] if r['edition_id']==f'paraibano:{yr}']
                self.assertEqual(len(rows),4)
                self.assertTrue(all(r['status']=='official_final' and r['value'] is None for r in rows))
                standings=[r for r in rows if r['kind']=='standing']
                self.assertEqual([(r['position'],r['club_ids']) for r in standings],[(1,[c]),(2,[v])])
                matches=sorted((r for r in rows if r['kind']=='match'),key=lambda r:r['played_at'])
                self.assertEqual([r['club_ids'] for r in matches],[['sousa_pb','botafogo_pb'],['botafogo_pb','sousa_pb']])
                self.assertEqual([(r['home_score'],r['away_score'],r['played_at']) for r in matches],games)
                if pen:
                    self.assertIn(pen,matches[-1]['label'])
                    self.assertTrue(all('STJD' in r['revision_note'] for r in standings))
                if yr==2026:self.assertTrue(all('31/32' in r['revision_note'] for r in standings))
                self.assertEqual([r['clubId'] for r in static['paraibano',yr]['rows']],[c,v])
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])
