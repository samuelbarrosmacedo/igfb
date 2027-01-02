import unittest
from igfb_agent.observatory import build_observatory
from igfb_agent.editorial_cups import build_editorial_cups
from igfb_agent.public_export import build_public_data

class Estaduais2024Fechamento(unittest.TestCase):
    def test_quatro_finais(self):
        doc=build_observatory(current_year=2027)
        static={(x['competition'],x['year']):x for x in build_editorial_cups()}
        for comp,c,v,match,agg in [
            ('paulista','palmeiras','santos',[('santos','palmeiras',1,0,'2024-03-31T18:00:00-03:00'),('palmeiras','santos',2,0,'2024-04-07T18:00:00-03:00')],(2,1)),
            ('mineiro','atletico_mg','cruzeiro',[('atletico_mg','cruzeiro',2,2,'2024-03-30T16:30:00-03:00'),('cruzeiro','atletico_mg',1,3,'2024-04-07T15:30:00-03:00')],(5,3)),
            ('pernambucano','sport','nautico',[('nautico','sport',0,2,'2024-03-30T16:30:00-03:00'),('sport','nautico',0,0,'2024-04-06T16:30:00-03:00')],(2,0)),
            ('cearense','ceara','fortaleza',[('fortaleza','ceara',0,0,'2024-03-30T16:40:00-03:00'),('ceara','fortaleza',1,1,'2024-04-06T16:40:00-03:00')],(1,1)),
        ]:
            with self.subTest(comp=comp):
                eid=f'{comp}:2024'
                ed=next(e for e in doc['editions'] if e['id']==eid)
                self.assertEqual((ed['status'],ed['participant_ids']),('finished',[]))
                rows=[r for r in doc['records'] if r['edition_id']==eid]
                self.assertEqual(len(rows),4)
                self.assertTrue(all(r['status']=='official_final' and r['value'] is None for r in rows))
                st=sorted((r for r in rows if r['kind']=='standing'),key=lambda r:r['position'])
                self.assertEqual([(r['position'],r['club_ids']) for r in st],[(1,[c]),(2,[v])])
                games=sorted((r for r in rows if r['kind']=='match'),key=lambda r:r['played_at'])
                self.assertEqual([(*r['club_ids'],r['home_score'],r['away_score'],r['played_at']) for r in games],match)
                goals={c:0,v:0}
                for r in games:
                    for club,g in zip(r['club_ids'],(r['home_score'],r['away_score'])):goals[club]+=g
                self.assertEqual((goals[c],goals[v]),agg)
                if comp=='cearense':self.assertIn('Pênaltis 3–2',games[-1]['label'])
                self.assertEqual([r['clubId'] for r in static[comp,2024]['rows']],[c,v])

    def test_30_finais_sem_pontos(self):
        pub=build_public_data(current_year=2027)
        doc=pub['observatory.json']
        comps={'paulista','mineiro','carioca','gaucho','baiano','paraense','cearense','pernambucano','paranaense','catarinense'}
        expected={f'{comp}:{yr}' for comp in comps for yr in (2024,2025,2026)}
        editions={e['id']:e for e in doc['editions']}
        for eid in expected:
            self.assertEqual(editions[eid]['status'],'finished')
            rows=[r for r in doc['records'] if r['edition_id']==eid]
            self.assertEqual(sorted(r['position'] for r in rows if r['kind']=='standing'),[1,2])
            self.assertGreaterEqual(sum(r['kind']=='match' for r in rows),1)
            self.assertTrue(all(r['value'] is None for r in rows))
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])
