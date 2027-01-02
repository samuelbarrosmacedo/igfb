import unittest
from igfb_agent.public_export import build_public_data
from igfb_agent.editorial_cups import build_editorial_cups

class MaranhenseEditorial(unittest.TestCase):
    def test_finals_and_annulled_match(self):
        pub=build_public_data(current_year=2027)
        obs=pub['observatory.json']
        clubs={c['id']:c for c in obs['clubs']}
        comp=next(c for c in obs['competitions'] if c['id']=='maranhense')
        self.assertEqual((comp['state'],comp['scoring_category']),('MA',None))
        self.assertTrue(all(clubs[i]['state']=='MA' for i in ('sampaio_correa_ma','maranhao_ac','imperatriz_ma','iape_ma')))
        self.assertEqual(clubs['iape_ma']['city'],'São Luís')
        static={(e['competition'],e['year']):e for e in build_editorial_cups()}
        for yr,c,v,ids,scores,dates in [
            (2024,'sampaio_correa_ma','maranhao_ac',[['sampaio_correa_ma','maranhao_ac'],['maranhao_ac','sampaio_correa_ma']],[(1,0),(0,1)],['2024-05-29T19:30:00-03:00','2024-06-15T15:45:00-03:00']),
            (2025,'maranhao_ac','imperatriz_ma',[['imperatriz_ma','maranhao_ac'],['maranhao_ac','imperatriz_ma']],[(0,0),(2,0)],['2025-05-14T20:15:00-03:00','2025-05-17T15:30:00-03:00']),
            (2026,'iape_ma','maranhao_ac',[['maranhao_ac','iape_ma'],['iape_ma','maranhao_ac']],[(0,0),(1,0)],['2026-02-22T16:00:00-03:00','2026-03-01T16:00:00-03:00'])]:
            with self.subTest(year=yr):
                rows=[r for r in obs['records'] if r['edition_id']==f'maranhense:{yr}']
                self.assertEqual(len(rows),4)
                self.assertTrue(all(r['status']=='official_final' and r['value'] is None for r in rows))
                standings=[r for r in rows if r['kind']=='standing']
                self.assertEqual([(r['position'],r['club_ids']) for r in standings],[(1,[c]),(2,[v])])
                matches=sorted((r for r in rows if r['kind']=='match'),key=lambda r:r['played_at'])
                self.assertEqual([r['club_ids'] for r in matches],ids)
                self.assertEqual([(r['home_score'],r['away_score']) for r in matches],scores)
                self.assertEqual([r['played_at'] for r in matches],dates)
                if yr==2024:self.assertTrue(all('3–3 anterior foi anulado' in r['revision_note'] for r in standings))
                if yr==2025:self.assertIn('agenda inicial 16h',matches[-1]['revision_note'])
                self.assertEqual([r['clubId'] for r in static['maranhense',yr]['rows']],[c,v])
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])
