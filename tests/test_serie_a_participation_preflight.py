from dataclasses import replace
import unittest
from unittest.mock import patch

from igfb_agent.calendar import participation_editions
from igfb_agent.serie_a_participation_preflight import build_preflight
from igfb_agent.public_export import build_public_data
from igfb_agent.scoring import WEIGHTS


class ParticipationPreflightTest(unittest.TestCase):
    def test_alternatives_remain_read_only_and_use_same_years(self):
        out = build_preflight()
        self.assertEqual((out["facts"], len(out["editions"])), (470, 23))
        self.assertEqual(out["count_scope_2003_2024"], {
            "factual_pairs":450, "observed_again_next_in_scope":364, "not_observed_next_in_scope":86,
        })
        self.assertEqual(out["latest_pairs_without_next_year_in_scope"],20)
        self.assertIsNone(out["editions"][-1]["observed_again_next_in_scope"])
        self.assertEqual(out["normalized_table_years"],[2019,2021])
        self.assertEqual(out["locally_reconciled_original_years"],[2004,2010])
        self.assertEqual(out["administrative_departures"], [
            {"year":2013,"club_id":"portuguesa","status":"observed_serie_b_administrative_review"}
        ])
        self.assertEqual(out["identity_statuses"], {"catalog_candidate":442,"proposed_identity_candidate":28})
        self.assertEqual(out["approved_results"],0)
        self.assertIs(out["eligibility_decided"],False)
        self.assertIs(out["ranking_authorized"],False)

    def test_label_describes_participation_without_changing_index(self):
        data = build_public_data(current_year=2026)
        methodology = data["methodology.json"]
        self.assertEqual(methodology["competition_labels"]["serie_a_participation"],
                         "Participação na Série A")
        self.assertEqual(methodology["weights"]["serie_a_participation"], {"participated":8})
        self.assertEqual(WEIGHTS["serie_a_participation"], {"participated":8})
        self.assertEqual(data["manifest.json"]["approved_results"],54)
        self.assertEqual(data["ranking.json"]["ranking"],[])
        self.assertIs(data["ranking.json"]["publication_authorized"],False)

    def test_incorrect_registry_link_rejects_the_report(self):
        editions = list(participation_editions(2003, 2025))
        editions[0] = replace(editions[0], edition_id="brasileirao:2003")
        with patch("igfb_agent.serie_a_participation_preflight.participation_editions",
                   return_value=editions):
            with self.assertRaisesRegex(ValueError,"chave de critério divergente"):
                build_preflight()
