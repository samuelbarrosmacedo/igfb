import unittest
from copy import deepcopy
from unittest.mock import patch

from igfb_agent.serie_a_modern_factual_acceptance import build_factual_acceptance, verify_receipt
from igfb_agent.serie_a_standings_review import build_review
from igfb_agent.serie_a_identity_review import build_identity_review
from igfb_agent.serie_a_participation_registry_rehearsal import build_registry_rehearsal

MODULE = "igfb_agent.serie_a_modern_factual_acceptance"


class FactualAcceptanceTest(unittest.TestCase):
    def test_receipt_and_no_scoring(self):
        result = verify_receipt()
        self.assertEqual(result["accepted_internal_factual_presences"], 470)
        self.assertEqual(result["editions"], 23)
        self.assertFalse(result["eligibility_decided"])
        self.assertFalse(result["ranking_authorized"])
        self.assertEqual(result["approved_results"], 0)
        records = build_factual_acceptance()["records"]
        self.assertEqual(len({(r["year"], r["club_id"]) for r in records}), 470)
        self.assertEqual(sum(r["identity_corroboration"] is not None for r in records),28)
        self.assertTrue(all(r["factual_presence_accepted_internal"] and
                            r["scoring_eligibility"] is None and not r["sporting_result_approved"]
                            for r in records))
        self.assertEqual({r["club_id"] for r in records if r["year"]==2016 and r["played"]==37},
                         {"atletico_mg","chapecoense"})
        self.assertTrue(all(r["played"] > 0 and 2003 <= r["year"] <= 2025 for r in records))

    def test_rejects_zero_played(self):
        report = deepcopy(build_review())
        report["tables"][0]["rows"][0]["played"] = 0
        with patch(MODULE+".build_review", return_value=report):
            with self.assertRaisesRegex(ValueError, "sem partida"):
                build_factual_acceptance()

    def test_rejects_duplicate_club(self):
        report = deepcopy(build_identity_review())
        report["rows"].append(report["rows"][0])
        with patch(MODULE+".build_identity_review", return_value=report):
            with self.assertRaisesRegex(ValueError, "Ocorrência sem identidade"):
                build_factual_acceptance()

    def test_rejects_missing_occurrence_proof(self):
        report = deepcopy(build_registry_rehearsal())
        report["scoped_identity_bridge"].pop()
        with patch(MODULE+".build_registry_rehearsal", return_value=report):
            with self.assertRaisesRegex(ValueError, "Proposta não corroborada"):
                build_factual_acceptance()
