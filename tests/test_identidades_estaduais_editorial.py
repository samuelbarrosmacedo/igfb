import unittest
from igfb_agent.editorial_cups import build_editorial_cups
from igfb_agent.observatory import build_observatory
from igfb_agent.public_export import build_public_data

class IdentidadesEstaduais(unittest.TestCase):
    def test_clubes_sem_pontos_e_vinculos(self):
        pub=build_public_data(current_year=2027)
        cards={c['id']:c for c in pub['clubs.json']['clubs']}
        self.assertEqual(len(cards),156)
        for cid,uf,city in (
            ('novorizontino','SP','Novo Horizonte'),
            ('nova_iguacu','RJ','Nova Iguaçu'),
            ('maringa_fc','PR','Maringá'),
            ('barra_fc','SC','Balneário Camboriú'),
        ):
            card=cards[cid]
            self.assertEqual((card['state'],card['city'],card['score'],card['crest']),(uf,city,None,None))
        self.assertEqual(cards['operario_pr']['city'],'Ponta Grossa')
        self.assertEqual(cards['operario_campo_grande']['city'],'Campo Grande')
        items={(x['competition'],x['year']):x for x in build_editorial_cups()}
        for key,ids in [
            (('carioca',2024),['flamengo','nova_iguacu']),
            (('paulista',2026),['palmeiras','novorizontino']),
            (('paranaense',2024),['athletico_pr','maringa_fc']),
            (('paranaense',2025),['operario_pr','maringa_fc']),
            (('paranaense',2026),['operario_pr','londrina']),
            (('catarinense',2026),['barra_fc','chapecoense']),
        ]:
            self.assertEqual([x['clubId'] for x in items[key]['rows']],ids)
        states={'carioca','paulista','mineiro','gaucho','baiano','pernambucano','cearense','paranaense','catarinense','paraense'}
        for (comp,year),item in items.items():
            if comp in states:
                self.assertTrue(all(r['clubId'] in cards for r in item['rows']))
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])

    def test_paulista_2026(self):
        doc=build_observatory(current_year=2027)
        e=next(e for e in doc['editions'] if e['id']=='paulista:2026')
        self.assertEqual((e['status'],e['participant_ids']),('finished',[]))
        rows=[r for r in doc['records'] if r['edition_id']==e['id']]
        self.assertEqual(len(rows),4)
        self.assertTrue(all(r['status']=='official_final' and r['value'] is None for r in rows))
        st=sorted((r for r in rows if r['kind']=='standing'),key=lambda r:r['position'])
        self.assertEqual([(r['position'],r['club_ids']) for r in st],[(1,['palmeiras']),(2,['novorizontino'])])
        matches=sorted((r for r in rows if r['kind']=='match'),key=lambda r:r['played_at'])
        self.assertEqual([(*r['club_ids'],r['home_score'],r['away_score'],r['played_at']) for r in matches],[
            ('palmeiras','novorizontino',1,0,'2026-03-04T20:00:00-03:00'),
            ('novorizontino','palmeiras',1,2,'2026-03-08T20:30:00-03:00')])
