import unittest
from igfb_agent.public_export import build_public_data
from igfb_agent.editorial_cups import build_editorial_cups

class CapixabaoEditorial(unittest.TestCase):
    def test_finals_and_homonyms(self):
        pub=build_public_data(current_year=2027)
        obs=pub['observatory.json']
        comp=next(c for c in obs['competitions'] if c['id']=='capixabao')
        self.assertEqual((comp['state'],comp['scoring_category']),('ES',None))
        clubs={c['id']:c for c in obs['clubs']}
        self.assertEqual(clubs['rio_branco_es']['city'],'Vitória')
        self.assertEqual(clubs['rio_branco_fc_es']['city'],'Venda Nova do Imigrante')
        self.assertEqual(clubs['rio_branco_ac']['state'],'AC')
        self.assertIsNone(clubs['porto_vitoria_es']['city'])
        static={(e['competition'],e['year']):e for e in build_editorial_cups()}
        for yr,c,v,games,pen in [
            (2024,'rio_branco_es','rio_branco_fc_es',[('rio_branco_fc_es','rio_branco_es',1,2,'2024-04-07T16:00:00-03:00'),('rio_branco_es','rio_branco_fc_es',0,1,'2024-04-13T17:00:00-03:00')],'Pênaltis 3–2'),
            (2025,'rio_branco_es','porto_vitoria_es',[('porto_vitoria_es','rio_branco_es',1,0,'2025-04-01T19:30:00-03:00'),('rio_branco_es','porto_vitoria_es',2,0,'2025-04-05T16:30:00-03:00')],None),
            (2026,'porto_vitoria_es','serra_es',[('porto_vitoria_es','serra_es',3,1,'2026-03-21T16:00:00-03:00'),('serra_es','porto_vitoria_es',2,1,'2026-03-28T16:00:00-03:00')],None)]:
            with self.subTest(year=yr):
                rows=[r for r in obs['records'] if r['edition_id']==f'capixabao:{yr}']
                self.assertEqual(len(rows),4)
                self.assertTrue(all(r['status']=='official_final' and r['value'] is None for r in rows))
                self.assertEqual([(r['position'],r['club_ids']) for r in rows if r['kind']=='standing'],[(1,[c]),(2,[v])])
                matches=sorted((r for r in rows if r['kind']=='match'),key=lambda r:r['played_at'])
                self.assertEqual([(*r['club_ids'],r['home_score'],r['away_score'],r['played_at']) for r in matches],games)
                if pen:self.assertIn(pen,matches[-1]['label'])
                self.assertEqual([r['clubId'] for r in static['capixabao',yr]['rows']],[c,v])
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])
