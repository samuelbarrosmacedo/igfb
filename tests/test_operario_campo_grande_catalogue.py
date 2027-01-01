import unittest

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_placement_1971_1993_review import verify_receipt


class OperarioCampoGrandeCatalogueTests(unittest.TestCase):
    def test_identity_only_no_historical_placement_or_scoring(self):
        docs = build_public_data(current_year=2027)
        clubs = {c['id']: c for c in docs['clubs.json']['clubs']}
        card = clubs['operario_campo_grande']
        self.assertEqual((card['official_name'], card['city'], card['state']),
                         ('Operário Futebol Clube', 'Campo Grande', 'MS'))
        self.assertEqual(set(card['identity_source_ids']),
                         {'ffms-operario-campo-grande-filiacao', 'crfb-operario-campo-grande-identidade'})
        self.assertEqual(clubs['operario_pr']['city'], 'Ponta Grossa')
        self.assertTrue(all(card[k] is None for k in ('crest','titles','participations','relegations','score')))
        self.assertFalse(any('operario_campo_grande' in r['club_ids'] for r in docs['observatory.json']['records']))
        row = next(e for e in verify_receipt()['editions'] if e['year'] == 1977)
        self.assertEqual(row['status'], 'candidate_only')
        self.assertFalse(row['archive_rows'][2]['catalog_present'])
        self.assertEqual(docs['manifest.json']['approved_results'], 54)
        self.assertEqual(docs['ranking.json']['ranking'], [])
        self.assertFalse(docs['ranking.json']['publication_authorized'])
