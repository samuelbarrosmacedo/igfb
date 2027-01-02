import unittest
from igfb_agent.observatory import build_observatory
from igfb_agent.public_export import build_public_data

class CearenseEditorialTests(unittest.TestCase):
    def test_finais(self):
        doc=build_observatory(current_year=2027)
        for year,champ,vice,scores,aggregate in [
            (2025,'ceara','fortaleza',[(0,1),(1,1)],(2,1)),
            (2026,'fortaleza','ceara',[(1,1),(1,1)],(2,2)),
        ]:
            with self.subTest(year=year):
                eid=f'cearense:{year}'
                edition=next(e for e in doc['editions'] if e['id']==eid)
                self.assertEqual(edition['status'],'finished')
                self.assertEqual(edition['participant_ids'],[])
                rows=[r for r in doc['records'] if r['edition_id']==eid]
                self.assertEqual(len(rows),4)
                self.assertTrue(all(r['status']=='official_final' and r['value'] is None for r in rows))
                standings=sorted((r for r in rows if r['kind']=='standing'),key=lambda r:r['position'])
                self.assertEqual([(r['position'],r['club_ids']) for r in standings],[(1,[champ]),(2,[vice])])
                matches=sorted((r for r in rows if r['kind']=='match'),key=lambda r:r['played_at'])
                self.assertEqual([r['club_ids'] for r in matches],[['fortaleza','ceara'],['ceara','fortaleza']])
                self.assertEqual([(r['home_score'],r['away_score']) for r in matches],scores)
                goals={champ:0,vice:0}
                for r in matches:
                    for c,g in zip(r['club_ids'],(r['home_score'],r['away_score'])): goals[c]+=g
                self.assertEqual((goals[champ],goals[vice]),aggregate)
                if year==2026: self.assertIn('Pênaltis 5–4 (Fortaleza–Ceará)',matches[-1]['label'])
    def test_no_scoring(self):
        doc=build_observatory(current_year=2027)
        self.assertIsNone(next(c for c in doc['competitions'] if c['id']=='cearense')['scoring_category'])
        pub=build_public_data(current_year=2027)
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])
