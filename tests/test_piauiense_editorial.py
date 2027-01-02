import unittest
from igfb_agent.public_export import build_public_data
from igfb_agent.editorial_cups import build_editorial_cups

class PiauienseEditorial(unittest.TestCase):
    def test_finals_and_identities(self):
        pub=build_public_data(current_year=2027)
        obs=pub['observatory.json']
        clubs={c['id']:c for c in obs['clubs']}
        comp=next(c for c in obs['competitions'] if c['id']=='piauiense')
        self.assertEqual((comp['state'],comp['scoring_category']),('PI',None))
        self.assertEqual([clubs[i]['state'] for i in ('fluminense','fluminense_pi','piaui_ec','parnahyba_pi','atletico_piauiense','altos')],['RJ','PI','PI','PI','PI','PI'])
        self.assertEqual(clubs['piaui_ec']['city'],'Teresina')
        self.assertIsNone(clubs['fluminense_pi']['city'])
        static={(e['competition'],e['year']):e for e in build_editorial_cups()}
        for yr,c,v,ids,scores,dates in [
            (2024,'altos','parnahyba_pi',[['parnahyba_pi','altos'],['altos','parnahyba_pi']],[(1,1),(0,0)],['2024-03-30T16:00:00-03:00','2024-04-06T16:00:00-03:00']),
            (2025,'piaui_ec','fluminense_pi',[['fluminense_pi','piaui_ec'],['piaui_ec','fluminense_pi']],[(2,2),(2,0)],['2025-03-22T16:00:00-03:00','2025-03-29T16:00:00-03:00']),
            (2026,'piaui_ec','atletico_piauiense',[['piaui_ec','atletico_piauiense'],['atletico_piauiense','piaui_ec']],[(1,0),(0,0)],['2026-03-18T19:00:00-03:00','2026-03-21T17:00:00-03:00'])]:
            with self.subTest(year=yr):
                rows=[r for r in obs['records'] if r['edition_id']==f'piauiense:{yr}']
                self.assertEqual(len(rows),4)
                self.assertTrue(all(r['status']=='official_final' and r['value'] is None for r in rows))
                self.assertEqual([(r['position'],r['club_ids']) for r in rows if r['kind']=='standing'],[(1,[c]),(2,[v])])
                matches=sorted((r for r in rows if r['kind']=='match'),key=lambda r:r['played_at'])
                self.assertEqual([r['club_ids'] for r in matches],ids)
                self.assertEqual([(r['home_score'],r['away_score']) for r in matches],scores)
                self.assertEqual([r['played_at'] for r in matches],dates)
                if yr==2024:self.assertIn('Pênaltis 4–3',matches[1]['label'])
                self.assertEqual([r['clubId'] for r in static['piauiense',yr]['rows']],[c,v])
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])
