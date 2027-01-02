import unittest
from datetime import datetime,timedelta
from igfb_agent.public_export import build_public_data
from igfb_agent.editorial_cups import build_editorial_cups

class AcreanoEditorial(unittest.TestCase):
    def test_hexagonal_and_finais_unicas(self):
        pub=build_public_data(current_year=2027)
        obs=pub['observatory.json']
        clubs={c['id']:c for c in obs['clubs']}
        comp=next(c for c in obs['competitions'] if c['id']=='acreano')
        self.assertEqual((comp['state'],comp['scoring_category']),('AC',None))
        self.assertEqual(clubs['humaita_ac']['city'],'Porto Acre')
        self.assertEqual(clubs['santa_cruz_ac']['official_name'],'Santa Cruz Acre Esporte Clube')
        self.assertEqual(clubs['santa_cruz_ac']['state'],'AC')
        self.assertEqual(clubs['santa_cruz']['state'],'PE')
        self.assertEqual(clubs['santa_cruz_natal']['state'],'RN')
        static={(e['competition'],e['year']):e for e in build_editorial_cups()}
        for yr,c,v,ids,scores,dates in [
            (2024,'independencia_ac','humaita_ac',[['rio_branco_ac','humaita_ac'],['independencia_ac','sao_francisco_ac']],[(0,3),(4,1)],['2024-04-25T15:30:00-05:00','2024-04-25T17:30:00-05:00']),
            (2025,'independencia_ac','galvez_ac',[['galvez_ac','independencia_ac']],[(1,3)],['2025-03-29T15:30:00-05:00']),
            (2026,'santa_cruz_ac','rio_branco_ac',[['rio_branco_ac','santa_cruz_ac']],[(0,1)],['2026-03-21T20:00:00-05:00'])]:
            with self.subTest(year=yr):
                eid=f'acreano:{yr}'
                edition=next(e for e in obs['editions'] if e['id']==eid)
                self.assertEqual(edition['format'],'league' if yr==2024 else 'mixed')
                rows=[r for r in obs['records'] if r['edition_id']==eid]
                self.assertEqual(len(rows),len(ids)+2)
                self.assertTrue(all(r['status']=='official_final' and r['value'] is None for r in rows))
                standings=[r for r in rows if r['kind']=='standing']
                self.assertEqual([(r['position'],r['club_ids']) for r in standings],[(1,[c]),(2,[v])])
                matches=sorted((r for r in rows if r['kind']=='match'),key=lambda r:r['played_at'])
                self.assertEqual([r['club_ids'] for r in matches],ids)
                self.assertEqual([(r['home_score'],r['away_score']) for r in matches],scores)
                self.assertEqual([r['played_at'] for r in matches],dates)
                self.assertTrue(all(datetime.fromisoformat(r['played_at']).utcoffset()==timedelta(hours=-5) for r in matches))
                if yr==2024:
                    self.assertTrue(all(r['phase']=='Hexagonal final' and 'não confronto eliminatório' in r['revision_note'] for r in matches))
                    self.assertFalse(any(set(r['club_ids'])=={c,v} for r in matches))
                    self.assertTrue(all('10 pontos Independência, 9 Humaitá' in r['revision_note'] for r in standings))
                else:self.assertEqual(matches[0]['label'],'Final geral — Jogo único')
                self.assertEqual([r['clubId'] for r in static['acreano',yr]['rows']],[c,v])
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])
