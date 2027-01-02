import unittest
from igfb_agent.public_export import build_public_data
from igfb_agent.editorial_cups import build_editorial_cups

class PotiguarEditorial(unittest.TestCase):
    def test_finals_and_identity(self):
        pub = build_public_data(current_year=2027)
        obs = pub['observatory.json']
        comp = next(c for c in obs['competitions'] if c['id']=='potiguar')
        self.assertEqual((comp['state'],comp['scoring_category']),('RN',None))
        clubs={c['id']:c for c in obs['clubs']}
        self.assertEqual((clubs['santa_cruz_natal']['state'],clubs['santa_cruz_natal']['city']),('RN','Natal'))
        self.assertEqual(clubs['santa_cruz']['state'],'PE')
        static={(e['competition'],e['year']):e for e in build_editorial_cups()}
        for yr,v,games,pen in [
            (2024,'santa_cruz_natal',[('america_rn','abc_rn',0,0,'2024-03-03T16:00:00-03:00'),('santa_cruz_natal','america_rn',0,1,'2024-04-10T20:00:00-03:00')],None),
            (2025,'abc_rn',[('america_rn','abc_rn',1,1,'2025-03-22T16:00:00-03:00'),('abc_rn','america_rn',0,1,'2025-03-29T16:00:00-03:00')],None),
            (2026,'abc_rn',[('america_rn','abc_rn',1,1,'2026-03-18T20:30:00-03:00'),('abc_rn','america_rn',1,1,'2026-03-21T16:00:00-03:00')],'Pênaltis 2–4')]:
            with self.subTest(year=yr):
                rows=[r for r in obs['records'] if r['edition_id']==f'potiguar:{yr}']
                self.assertEqual(len(rows),4)
                self.assertTrue(all(r['status']=='official_final' and r['value'] is None for r in rows))
                self.assertEqual([(r['position'],r['club_ids']) for r in rows if r['kind']=='standing'],[(1,['america_rn']),(2,[v])])
                matches=sorted((r for r in rows if r['kind']=='match'),key=lambda r:r['played_at'])
                self.assertEqual([(*r['club_ids'],r['home_score'],r['away_score'],r['played_at']) for r in matches],games)
                if yr==2024:
                    self.assertEqual([r['phase'] for r in matches],['Final do primeiro turno','Final do segundo turno'])
                    self.assertIn('Pênaltis 4–2',matches[0]['label'])
                    self.assertNotIn('Final geral',matches[-1]['label'])
                if pen: self.assertIn(pen,matches[-1]['label'])
                self.assertEqual([r['clubId'] for r in static['potiguar',yr]['rows']],['america_rn',v])
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])
