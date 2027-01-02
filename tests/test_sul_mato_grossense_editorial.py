import unittest
from datetime import datetime,timedelta
from igfb_agent.public_export import build_public_data
from igfb_agent.editorial_cups import build_editorial_cups

class SulMatoGrossenseEditorial(unittest.TestCase):
    def test_finals_identities_and_local_time(self):
        pub=build_public_data(current_year=2027)
        obs=pub['observatory.json']
        clubs={c['id']:c for c in obs['clubs']}
        comp=next(c for c in obs['competitions'] if c['id']=='sul_mato_grossense')
        self.assertEqual((comp['state'],comp['scoring_category']),('MS',None))
        self.assertEqual(clubs['operario_campo_grande']['city'],'Campo Grande')
        self.assertEqual([clubs[i]['city'] for i in ('dourados_ms','ivinhema_ms','bataguassu_ms')],['Dourados','Ivinhema','Bataguassu'])
        static={(e['competition'],e['year']):e for e in build_editorial_cups()}
        c='operario_campo_grande'
        for yr,v,ids,scores,dates in [
            (2024,'dourados_ms',[['dourados_ms',c],[c,'dourados_ms']],[(1,0),(3,1)],['2024-04-14T15:00:00-04:00','2024-04-21T15:00:00-04:00']),
            (2025,'ivinhema_ms',[[c,'ivinhema_ms'],['ivinhema_ms',c]],[(1,0),(0,1)],['2025-03-29T18:00:00-04:00','2025-04-06T17:00:00-04:00']),
            (2026,'bataguassu_ms',[['bataguassu_ms',c],[c,'bataguassu_ms']],[(1,3),(2,1)],['2026-03-21T15:30:00-04:00','2026-04-02T19:30:00-04:00'])]:
            with self.subTest(year=yr):
                rows=[r for r in obs['records'] if r['edition_id']==f'sul_mato_grossense:{yr}']
                self.assertEqual(len(rows),4)
                self.assertTrue(all(r['status']=='official_final' and r['value'] is None for r in rows))
                standings=[r for r in rows if r['kind']=='standing']
                self.assertEqual([(r['position'],r['club_ids']) for r in standings],[(1,[c]),(2,[v])])
                matches=sorted((r for r in rows if r['kind']=='match'),key=lambda r:r['played_at'])
                self.assertEqual([r['club_ids'] for r in matches],ids)
                self.assertEqual([(r['home_score'],r['away_score']) for r in matches],scores)
                self.assertEqual([r['played_at'] for r in matches],dates)
                self.assertTrue(all(datetime.fromisoformat(r['played_at']).utcoffset()==timedelta(hours=-4) for r in matches))
                if yr==2026:self.assertTrue(all('homologação federativa final original não localizada' in r['revision_note'] for r in standings))
                self.assertEqual([r['clubId'] for r in static['sul_mato_grossense',yr]['rows']],[c,v])
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])
