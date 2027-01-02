import unittest
from datetime import datetime, timedelta
from igfb_agent.public_export import build_public_data
from igfb_agent.editorial_cups import build_editorial_cups

class RoraimenseEditorial(unittest.TestCase):
    def test_finals_and_identity(self):
        pub = build_public_data(current_year=2027)
        obs = pub['observatory.json']
        clubs = {c['id']: c for c in obs['clubs']}
        self.assertEqual(clubs['sao_raimundo_rr']['official_name'], 'São Raimundo Esporte Clube')
        for c in ('gas_rr', 'sao_raimundo_rr', 'monte_roraima_rr', 'bare_rr'):
            self.assertEqual((clubs[c]['state'], clubs[c]['city']), ('RR','Boa Vista'))
        static = {(e['competition'], e['year']): e for e in build_editorial_cups()}
        for y, vice, ids, h, a, dt in [
            (2024,'sao_raimundo_rr',['sao_raimundo_rr','gas_rr'],2,3,'2024-06-11T19:30:00-04:00'),
            (2025,'monte_roraima_rr',['gas_rr','monte_roraima_rr'],1,1,'2025-04-05T20:00:00-04:00'),
            (2026,'bare_rr',['gas_rr','bare_rr'],2,0,'2026-04-01T19:00:00-04:00')]:
            rows = [r for r in obs['records'] if r['edition_id']==f'roraimense:{y}']
            self.assertEqual(len(rows),3)
            self.assertTrue(all(r['value'] is None and r['status']=='official_final' for r in rows))
            self.assertEqual([(r['position'],r['club_ids']) for r in rows if r['kind']=='standing'],[(1,['gas_rr']),(2,[vice])])
            m = next(r for r in rows if r['kind']=='match')
            self.assertEqual((m['club_ids'],m['home_score'],m['away_score'],m['played_at']),(ids,h,a,dt))
            self.assertEqual(datetime.fromisoformat(m['played_at']).utcoffset(),timedelta(hours=-4))
            if y==2025:
                self.assertIn('Pênaltis 4–3',m['label'])
                self.assertIn('atraso por chuva',m['revision_note'])
            if y==2024:self.assertIn('returno',m['revision_note'])
            self.assertEqual([r['clubId'] for r in static['roraimense',y]['rows']],['gas_rr',vice])
        self.assertEqual(pub['manifest.json']['approved_results'],54)
        self.assertFalse(pub['ranking.json']['publication_authorized'])
        self.assertEqual(pub['ranking.json']['ranking'],[])
