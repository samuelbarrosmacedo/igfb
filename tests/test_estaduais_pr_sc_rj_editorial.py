import unittest
from igfb_agent.observatory import build_observatory
from igfb_agent.editorial_cups import build_editorial_cups
from igfb_agent.public_export import build_public_data

class EstaduaisPRSC_RJEditorial(unittest.TestCase):
    def test_finais(self):
        doc=build_observatory(current_year=2027)
        static={(x['competition'],x['year']):x for x in build_editorial_cups()}
        cases=[
            ('carioca',2024,'flamengo','nova_iguacu',[('nova_iguacu','flamengo',0,3,'2024-03-30T17:00:00-03:00'),('flamengo','nova_iguacu',1,0,'2024-04-07T17:00:00-03:00')],(4,0),None),
            ('paranaense',2024,'athletico_pr','maringa_fc',[('maringa_fc','athletico_pr',0,1,'2024-03-30T17:00:00-03:00'),('athletico_pr','maringa_fc',3,0,'2024-04-06T17:00:00-03:00')],(4,0),None),
            ('paranaense',2025,'operario_pr','maringa_fc',[('maringa_fc','operario_pr',2,2,'2025-03-22T16:00:00-03:00'),('operario_pr','maringa_fc',1,1,'2025-03-29T16:00:00-03:00')],(3,3),'Pênaltis 5–4'),
            ('paranaense',2026,'operario_pr','londrina',[('operario_pr','londrina',0,0,'2026-02-28T16:00:00-03:00'),('londrina','operario_pr',0,0,'2026-03-07T16:00:00-03:00')],(0,0),'Pênaltis 4–3'),
            ('catarinense',2024,'criciuma','brusque',[('brusque','criciuma',1,2,'2024-03-30T16:30:00-03:00'),('criciuma','brusque',1,1,'2024-04-06T16:30:00-03:00')],(3,2),None),
            ('catarinense',2025,'avai','chapecoense',[('chapecoense','avai',2,2,'2025-03-15T16:30:00-03:00'),('avai','chapecoense',1,1,'2025-03-22T16:30:00-03:00')],(3,3),'melhor campanha na primeira fase'),
            ('catarinense',2026,'barra_fc','chapecoense',[('barra_fc','chapecoense',3,1,'2026-03-01T18:00:00-03:00'),('chapecoense','barra_fc',1,0,'2026-03-08T18:00:00-03:00')],(3,2),None),
        ]
        for comp,year,c,v,match,aggregate,tiebreak in cases:
            with self.subTest(comp=comp,year=year):
                eid=f'{comp}:{year}'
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
                self.assertEqual((goals[c],goals[v]),aggregate)
                if tiebreak:self.assertIn(tiebreak,games[-1]['label'])
                else:self.assertEqual(games[-1]['label'],'Final — volta')
                self.assertEqual([r['clubId'] for r in static[comp,year]['rows']],[c,v])

    def test_sem_pontos(self):
        pub=build_public_data(current_year=2027)
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])
