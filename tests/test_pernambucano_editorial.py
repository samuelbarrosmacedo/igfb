import unittest
from igfb_agent.observatory import build_observatory
from igfb_agent.public_export import build_public_data
from igfb_agent.editorial_cups import build_editorial_cups

class PernambucanoEditorialTests(unittest.TestCase):
    def test_finais(self):
        doc=build_observatory(current_year=2027)
        for year,vice,mandos,expected,goals_expected in [
            (2025,'retro_pe',[['retro_pe','sport'],['sport','retro_pe']],[(2,3),(1,2)],(4,4)),
            (2026,'nautico',[['sport','nautico'],['nautico','sport']],[(3,3),(0,3)],(6,3)),
        ]:
            with self.subTest(year=year):
                eid=f'pernambucano:{year}'
                edition=next(e for e in doc['editions'] if e['id']==eid)
                self.assertEqual(edition['status'],'finished')
                self.assertEqual(edition['participant_ids'],[])
                rows=[r for r in doc['records'] if r['edition_id']==eid]
                self.assertEqual(len(rows),4)
                self.assertTrue(all(r['status']=='official_final' and r['value'] is None for r in rows))
                standings=sorted((r for r in rows if r['kind']=='standing'),key=lambda r:r['position'])
                self.assertEqual([(r['position'],r['club_ids']) for r in standings],[(1,['sport']),(2,[vice])])
                matches=sorted((r for r in rows if r['kind']=='match'),key=lambda r:r['played_at'])
                self.assertEqual([r['club_ids'] for r in matches],mandos)
                self.assertEqual([(r['home_score'],r['away_score']) for r in matches],expected)
                goals={'sport':0,vice:0}
                for r in matches:
                    for c,g in zip(r['club_ids'],(r['home_score'],r['away_score'])): goals[c]+=g
                self.assertEqual((goals['sport'],goals[vice]),goals_expected)
                if year==2025:
                    self.assertIn('Pênaltis 4–2 (Sport–Retrô)',matches[-1]['label'])
                    self.assertEqual(matches[-1]['played_at'],'2025-04-02T21:30:00-03:00')
    def test_catalogue_link_and_no_scoring(self):
        doc=build_observatory(current_year=2027)
        self.assertIsNone(next(c for c in doc['competitions'] if c['id']=='pernambucano')['scoring_category'])
        item=next(x for x in build_editorial_cups() if (x['competition'],x['year'])==('pernambucano',2026))
        self.assertEqual([x['clubId'] for x in item['rows']],['sport','nautico'])
        pub=build_public_data(current_year=2027)
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])
