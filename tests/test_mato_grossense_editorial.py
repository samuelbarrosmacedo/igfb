import unittest
from igfb_agent.public_export import build_public_data
from igfb_agent.editorial_cups import build_editorial_cups

class MatoGrossenseEditorial(unittest.TestCase):
    def test_finals_and_identities(self):
        pub = build_public_data(current_year=2027)
        obs = pub['observatory.json']
        comp = next(c for c in obs['competitions'] if c['id']=='mato_grossense')
        self.assertEqual((comp['state'],comp['scoring_category']),('MT',None))
        clubs={c['id']:c for c in obs['clubs']}
        self.assertEqual(clubs['uniao_rondonopolis']['city'],'Rondonópolis')
        self.assertEqual(clubs['primavera_mt']['official_name'],'Primavera Atlético Clube')
        self.assertEqual(clubs['primavera_mt']['city'],'Primavera do Leste')
        static={(e['competition'],e['year']):e for e in build_editorial_cups()}
        for yr,c,v,games,pen in [
            (2024,'cuiaba','uniao_rondonopolis',[('cuiaba','uniao_rondonopolis',1,0,'2024-03-30T15:30:00-04:00'),('uniao_rondonopolis','cuiaba',0,1,'2024-04-06T15:30:00-04:00')],None),
            (2025,'primavera_mt','cuiaba',[('primavera_mt','cuiaba',1,2,'2025-03-22T15:30:00-04:00'),('cuiaba','primavera_mt',0,1,'2025-03-29T15:30:00-04:00')],'Pênaltis 2–4'),
            (2026,'mixto','luverdense',[('mixto','luverdense',0,0,'2026-03-01T17:00:00-04:00'),('luverdense','mixto',0,0,'2026-03-08T17:00:00-04:00')],'Pênaltis 3–5')]:
            with self.subTest(year=yr):
                rows=[r for r in obs['records'] if r['edition_id']==f'mato_grossense:{yr}']
                self.assertEqual(len(rows),4)
                self.assertTrue(all(r['status']=='official_final' and r['value'] is None for r in rows))
                self.assertEqual([(r['position'],r['club_ids']) for r in rows if r['kind']=='standing'],[(1,[c]),(2,[v])])
                matches=sorted((r for r in rows if r['kind']=='match'),key=lambda r:r['played_at'])
                self.assertEqual([(*r['club_ids'],r['home_score'],r['away_score'],r['played_at']) for r in matches],games)
                if pen: self.assertIn(pen,matches[-1]['label'])
                self.assertEqual([r['clubId'] for r in static['mato_grossense',yr]['rows']],[c,v])
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])
