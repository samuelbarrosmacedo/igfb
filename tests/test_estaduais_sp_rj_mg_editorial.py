import unittest
from igfb_agent.observatory import build_observatory
from igfb_agent.public_export import build_public_data

class EstaduaisEditorialTests(unittest.TestCase):
    def test_finalists_and_scores(self):
        doc = build_observatory(current_year=2027)
        for eid, champ, vice, expected in [
            ('paulista:2025','corinthians','palmeiras',[(['palmeiras','corinthians'],0,1),(['corinthians','palmeiras'],0,0)]),
            ('carioca:2025','flamengo','fluminense',[(['fluminense','flamengo'],1,2),(['flamengo','fluminense'],0,0)]),
            ('carioca:2026','flamengo','fluminense',[(['fluminense','flamengo'],0,0)]),
            ('mineiro:2026','cruzeiro','atletico_mg',[(['cruzeiro','atletico_mg'],1,0)]),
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
                self.assertEqual([(r['club_ids'],r['home_score'],r['away_score']) for r in matches],expected)
                if eid=='carioca:2026':
                    self.assertIn('Pênaltis 4–5',matches[0]['label'])
                if eid=='mineiro:2026':
                    self.assertIn('mando da federação',matches[0]['label'])
    def test_scoring_boundary(self):
        cat=build_observatory(current_year=2027)
        comps={c['id']:c for c in cat['competitions']}
        self.assertEqual(comps['carioca']['scoring_category'],'estadual')
        self.assertIsNone(comps['paulista']['scoring_category'])
        self.assertIsNone(comps['mineiro']['scoring_category'])
        r=build_public_data(current_year=2027)['ranking.json']
        self.assertFalse(r['publication_authorized'])
        self.assertEqual(r['ranking'],[])
