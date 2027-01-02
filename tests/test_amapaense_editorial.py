import unittest
from datetime import datetime,timedelta
from igfb_agent.public_export import build_public_data
from igfb_agent.editorial_cups import build_editorial_cups

class AmapaenseEditorial(unittest.TestCase):
    def test_finals_and_identity(self):
        pub=build_public_data(current_year=2027)
        obs=pub['observatory.json']
        clubs={c['id']:c for c in obs['clubs']}
        self.assertEqual(clubs['trem_ap']['city'],'Macapá')
        self.assertEqual(clubs['santos_ap']['state'],'AP')
        self.assertEqual(clubs['santos']['state'],'SP')
        self.assertEqual(clubs['sao_jose_ap']['official_name'],'Sociedade Esportiva e Recreativa São José')
        self.assertEqual(clubs['sao_jose_rs']['state'],'RS')
        static={(e['competition'],e['year']):e for e in build_editorial_cups()}
        for year,c,v,expected in [
            (2024,'trem_ap','oratorio_ap',[(['oratorio_ap','trem_ap'],0,1,'2024-07-17T20:15:00-03:00'),(['trem_ap','oratorio_ap'],2,1,'2024-07-24T20:15:00-03:00')]),
            (2025,'trem_ap','oratorio_ap',[(['trem_ap','oratorio_ap'],1,0,'2025-05-10T16:00:00-03:00'),(['oratorio_ap','trem_ap'],1,1,'2025-05-17T16:00:00-03:00')]),
            (2026,'santos_ap','sao_jose_ap',[(['sao_jose_ap','santos_ap'],0,4,'2026-03-28T16:00:00-03:00')])]:
            rows=[r for r in obs['records'] if r['edition_id']==f'amapaense:{year}']
            self.assertEqual(len(rows),len(expected)+2)
            self.assertTrue(all(r['value'] is None and r['status']=='official_final' for r in rows))
            self.assertEqual([(r['position'],r['club_ids']) for r in rows if r['kind']=='standing'],[(1,[c]),(2,[v])])
            matches=sorted([r for r in rows if r['kind']=='match'],key=lambda r:r['played_at'])
            self.assertEqual([(r['club_ids'],r['home_score'],r['away_score'],r['played_at']) for r in matches],expected)
            self.assertTrue(all(datetime.fromisoformat(r['played_at']).utcoffset()==timedelta(hours=-3) for r in matches))
            self.assertEqual([r['clubId'] for r in static['amapaense',year]['rows']],[c,v])
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])
