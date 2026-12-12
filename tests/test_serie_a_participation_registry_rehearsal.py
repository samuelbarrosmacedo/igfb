import unittest
from unittest.mock import patch

from igfb_agent.serie_a_participation_registry_rehearsal import build_registry_rehearsal


class RegistryParticipationRehearsalTest(unittest.TestCase):
    def test_reconciles_catalog_archive_and_rejects_scoring(self):
        preview = build_registry_rehearsal()
        self.assertEqual(preview["factual_occurrences"],470)
        self.assertEqual(preview["unapproved_registry_rows"],402)
        self.assertEqual(preview["checked_original_evidence"],21)
        self.assertEqual(preview["withheld_before_registry"],
                         {"identity_proposal":28,"normalized_transcription":40})
        self.assertIs(preview["score_rejected_for_unapproved_rows"],True)
        self.assertIs(preview["eligibility_decided"],False)
        self.assertEqual(preview["approved_results"],0)
        self.assertIs(preview["ranking_authorized"],False)

    def test_guard_rejects_if_scoring_accepts_unapproved_rows(self):
        with patch("igfb_agent.serie_a_participation_registry_rehearsal.score_verified",
                   return_value={}):
            with self.assertRaisesRegex(ValueError,"não pode produzir pontuação"):
                build_registry_rehearsal()
