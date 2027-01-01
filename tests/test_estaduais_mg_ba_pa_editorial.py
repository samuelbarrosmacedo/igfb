import unittest
from igfb_agent.observatory import build_observatory
from igfb_agent.public_export import build_public_data

class EstaduaisComplementoEditorialTests(unittest.TestCase):
    def test_finais(self):
        doc=build_observatory(current_year=2027)
        for eid, champ, vice, expected, agg in [
            ('mineiro:2025','atletico_mg','america_mg',[('atletico_mg','america_mg',4,0),('america_mg','atletico_mg',1,0)],(4,1)),
            ('baiano:2025','bahia','vitoria',[('bahia','vitoria',2,0),('vitoria','bahia',1,1)],(3,1)),
            ('baiano:2026','bahia','vitoria',[('bahia','vitoria',2,1)],(2,1)),
            ('paraense:2025','remo','paysandu',[('paysandu','remo',2,3),('remo','paysandu',0,1)],(3,3)),
            ('paraense:2026','paysandu','remo',[('remo','paysandu',1,2),('paysandu','remo',0,0)],(2,1)),
        ]:
            with self.subTest(eid=eid):
                e=next(e for e in doc['editions'] if e['id']==eid)
                self.assertEqual(e['status'],'finished')
                self.assertEqual(e['participant_ids'],[])
                rows=[r for r in doc['records'] if r['edition_id']==eid]
                self.assertEqual(len(rows),len(expected)+2)
                self.assertTrue(all(r['status']=='official_final' and r['value'] is None for r in rows))
                standings=sorted((r for r in rows if r['kind']=='standing'),key=lambda r:r['position'])
                self.assertEqual([(r['position'],r['club_ids']) for r in standings],[(1,[champ]),(2,[vice])])
                matches=sorted((r for r in rows if r['kind']=='match'),key=lambda r:r['played_at'])
                self.assertEqual([(*r['club_ids'],r['home_score'],r['away_score']) for r in matches],expected)
                goals={champ:0,vice:0}
                for r in matches:
                    for c,g in zip(r['club_ids'],(r['home_score'],r['away_score'])):
                        goals[c]+=g
                self.assertEqual((goals[champ],goals[vice]),agg)
                if eid=='paraense:2025':
                    self.assertIn('Pênaltis 6–5',matches[-1]['label'])
    def test_catalogue_and_no_scoring(self):
        doc=build_observatory(current_year=2027)
        for key in ['mineiro','baiano','paraense']:
            comp=next(c for c in doc['competitions'] if c['id']==key)
            self.assertIsNone(comp['scoring_category'])
        para=next(c for c in doc['competitions'] if c['id']=='paraense')
        self.assertEqual(para['state'],'PA')
        pub=build_public_data(current_year=2027)
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])
