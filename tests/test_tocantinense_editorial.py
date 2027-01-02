import unittest
from datetime import datetime,timedelta
from igfb_agent.public_export import build_public_data
from igfb_agent.editorial_cups import build_editorial_cups

class TocantinenseEditorial(unittest.TestCase):
    def test_final_replacement_and_state_coverage(self):
        pub=build_public_data(current_year=2027)
        obs=pub['observatory.json']
        clubs={c['id']:c for c in obs['clubs']}
        self.assertEqual(clubs['araguaina_to']['official_name'],'Araguaína Futebol e Regatas')
        self.assertEqual(clubs['uniao_to']['official_name'],'União Atlético Clube')
        self.assertEqual(clubs['tocantinopolis_to']['official_name'],'Tocantinópolis Esporte Clube')
        self.assertEqual(clubs['uniao_to']['city'],'Araguaína')
        self.assertEqual(clubs['tocantinopolis_to']['city'],'Tocantinópolis')
        static={(e['competition'],e['year']):e for e in build_editorial_cups()}
        u,t,a='uniao_to','tocantinopolis_to','araguaina_to'
        for y,champ,vice,expected in [
            (2024,u,t,[([t,u],1,2,'2024-03-30T17:00:00-03:00'),([u,t],2,1,'2024-04-06T18:30:00-03:00')]),
            (2025,a,t,[([a,t],2,1,'2025-12-27T16:00:00-03:00'),([t,a],1,1,'2025-12-30T16:00:00-03:00')]),
            (2026,t,u,[([u,t],1,1,'2026-04-02T20:00:00-03:00'),([t,u],2,1,'2026-04-05T15:45:00-03:00')])]:
            rows=[r for r in obs['records'] if r['edition_id']==f'tocantinense:{y}']
            self.assertEqual(len(rows),4)
            self.assertTrue(all(r['value'] is None and r['status']=='official_final' for r in rows))
            self.assertEqual([(r['position'],r['club_ids']) for r in rows if r['kind']=='standing'],[(1,[champ]),(2,[vice])])
            matches=[r for r in rows if r['kind']=='match']
            self.assertEqual([(m['club_ids'],m['home_score'],m['away_score'],m['played_at']) for m in matches],expected)
            self.assertTrue(all(datetime.fromisoformat(m['played_at']).utcoffset()==timedelta(hours=-3) for m in matches))
            self.assertEqual([r['clubId'] for r in static['tocantinense',y]['rows']],[champ,vice])
            if y==2025:
                self.assertTrue(all('anulada' in r['revision_note'] for r in rows))
                self.assertNotIn(u,[c for r in rows for c in r['club_ids']])
        state={c['id']:c['state'] for c in obs['competitions'] if c['jurisdiction']=='state'}
        self.assertEqual(set(state.values()),set('AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO'.split()))
        self.assertEqual(len(state),27)
        self.assertEqual({(e['competition'],e['year']) for e in static.values() if e['competition'] in state and e['year'] in (2024,2025,2026)}, {(cid,y) for cid in state for y in (2024,2025,2026)})
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])
