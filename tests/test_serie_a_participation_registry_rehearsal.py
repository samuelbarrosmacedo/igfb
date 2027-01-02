import unittest
from copy import deepcopy
from zipfile import ZipFile
from unittest.mock import patch

from igfb_agent.serie_a_participation_registry_rehearsal import build_registry_rehearsal, verify_supplement_presence
from igfb_agent.serie_a_identity_review import build_identity_review
from igfb_agent.serie_a_runner_up_packet import SUPPLEMENT
from igfb_agent.serie_a_standings_review import ROOT, build_review


class RegistryParticipationRehearsalTest(unittest.TestCase):
    def test_reconciles_catalog_archive_and_rejects_scoring(self):
        preview = build_registry_rehearsal()
        self.assertEqual(preview["factual_occurrences"],470)
        self.assertEqual(preview["unapproved_registry_rows"],470)
        self.assertEqual(preview["checked_original_evidence"],23)
        self.assertEqual(preview["withheld_before_registry"],
                         {})
        comparisons = {r["year"]: r for r in preview["supplemental_source_comparisons"]}
        self.assertEqual(set(comparisons), {2019, 2021})
        self.assertEqual([r["matching_clubs"] for r in comparisons.values()], [20, 20])
        self.assertEqual(comparisons[2019]["differences"], {
            "internacional": {"position": (8, 7), "goals_against": (39, 38)},
            "corinthians": {"position": (7, 8)},
            "vasco": {"position": (13, 12)},
            "atletico_mg": {"position": (12, 13), "goals_for": (45, 44)},
        })
        self.assertEqual(comparisons[2021]["differences"], {})
        self.assertEqual(len(preview["scoped_identity_bridge"]), 28)
        self.assertEqual(preview["additional_corroborated_identities"], 15)
        self.assertTrue(all(r["participation_approved"] is False for r in preview["scoped_identity_bridge"]))
        self.assertEqual(build_identity_review()["status_counts"]["proposed_identity_candidate"], 28)
        self.assertIs(preview["score_rejected_for_unapproved_rows"],True)
        self.assertIs(preview["eligibility_decided"],False)
        self.assertEqual(preview["approved_results"],0)
        self.assertIs(preview["ranking_authorized"],False)

    def test_guard_rejects_if_scoring_accepts_unapproved_rows(self):
        with patch("igfb_agent.serie_a_participation_registry_rehearsal.score_verified",
                   return_value={}):
            with self.assertRaisesRegex(ValueError,"não pode produzir pontuação"):
                build_registry_rehearsal()

    def test_supplement_rejects_mutation_wrong_edition_and_wrong_membership(self):
        candidates = build_identity_review()["rows"]
        tables = {t["year"]: t for t in build_review()["tables"]}
        with ZipFile(ROOT/SUPPLEMENT) as z:
            a, b = [z.read(f"braz{y}.html") for y in (2019, 2021)]
        with self.assertRaisesRegex(ValueError, "Hash"):
            verify_supplement_presence(2019, a+b" ", candidates, tables[2019])
        with self.assertRaisesRegex(ValueError, "Hash"):
            verify_supplement_presence(2019, b, candidates, tables[2019])
        altered = deepcopy(candidates)
        target = next(r for r in altered if r["year"] == 2019 and r["club_id_candidate"] == "flamengo")
        target["club_id_candidate"] = "figueirense"
        with self.assertRaisesRegex(ValueError, "não coincidem"):
            verify_supplement_presence(2019, a, altered, tables[2019])
        table = deepcopy(tables[2019])
        table["rows"][0]["points"] = 91
        with self.assertRaisesRegex(ValueError, "Divergências complementares"):
            verify_supplement_presence(2019, a, candidates, table)
