import unittest
from datetime import datetime,timedelta
from igfb_agent.public_export import build_public_data
from igfb_agent.editorial_cups import build_editorial_cups

class RondonienseEditorial(unittest.TestCase):
    def test_finals_and_identity(self):
        pub=build_public_data(current_year=2027)
        obs=pub['observatory.json']
        clubs={c['id']:c for c in obs['clubs']}
        self.assertEqual(clubs['barcelona_ro']['city'],'Porto Velho')
        self.assertEqual(clubs['guapore_ro']['city'],'Rolim de Moura')
        self.assertEqual(clubs['rondoniense_ro']['official_name'],'Rondoniense Social Clube')
        static={(e['competition'],e['year']):e for e in build_editorial_cups()}
        for year,c,v,expected in [
            (2024,'porto_velho_ro','barcelona_ro',[(['barcelona_ro','porto_velho_ro'],0,1,'2024-05-29T15:30:00-04:00'),(['porto_velho_ro','barcelona_ro'],0,0,'2024-06-05T15:00:00-04:00')]),
            (2025,'porto_velho_ro','guapore_ro',[(['guapore_ro','porto_velho_ro'],1,2,'2025-04-13T17:00:00-04:00'),(['porto_velho_ro','guapore_ro'],0,1,'2025-04-16T19:30:00-04:00')]),
            (2026,'guapore_ro','rondoniense_ro',[(['rondoniense_ro','guapore_ro'],0,1,'2026-03-21T15:30:00-04:00'),(['guapore_ro','rondoniense_ro'],0,0,'2026-03-28T15:30:00-04:00')])]:
            rows=[r for r in obs['records'] if r['edition_id']==f'rondoniense:{year}']
            self.assertEqual(len(rows),len(expected)+2)
            self.assertTrue(all(r['value'] is None and r['status']=='official_final' for r in rows))
            self.assertEqual([(r['position'],r['club_ids']) for r in rows if r['kind']=='standing'],[(1,[c]),(2,[v])])
            matches=sorted([r for r in rows if r['kind']=='match'],key=lambda r:r['played_at'])
            self.assertEqual([(r['club_ids'],r['home_score'],r['away_score'],r['played_at']) for r in matches],expected)
            self.assertTrue(all(datetime.fromisoformat(r['played_at']).utcoffset()==timedelta(hours=-4) for r in matches))
            if year==2025:
                self.assertIn('Pênaltis 4–2',matches[-1]['label'])
                self.assertIn('Cassolão',matches[0]['revision_note'])
            self.assertEqual([r['clubId'] for r in static['rondoniense',year]['rows']],[c,v])
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])
