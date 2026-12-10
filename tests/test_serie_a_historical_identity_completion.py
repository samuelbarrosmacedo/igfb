import copy
import unittest

from igfb_agent.serie_a_identity_review import CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW
from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_historical_identity_extension import build_review as preceding_review
from igfb_agent.serie_a_historical_identity_completion import (
    SINGLETONS, build_review, complete_overlay,
)


class HistoricalIdentityCompletionTest(unittest.TestCase):
    def test_completes_candidates_without_replacing_source_fields(self):
        prior = preceding_review()
        snapshot = copy.deepcopy(prior)
        result = complete_overlay(prior)
        self.assertEqual(prior, snapshot)
        self.assertEqual([result[k] for k in ("canonical_count", "base_null_count", "proposed_count",
                                              "proposed_distinct_ids", "remaining_unproposed_count",
                                              "singleton_proposal_count", "approved_results")],
                         [76, 50, 50, 25, 0, 6, 0])
        self.assertIs(result["ranking_authorized"], False)
        for before, after in zip(prior["rows"], result["rows"], strict=True):
            if before["club_id"] is not None or before["club_id_candidate"] is not None:
                self.assertEqual(before, after)
            else:
                key = tuple(before[k] for k in ("edition_id", "evidence_id", "source_name", "source_uf"))
                self.assertEqual(after["club_id_candidate"], SINGLETONS[key][0])
                for field in set(before) - {"club_id_candidate", "identity_method", "identity_evidence_url"}:
                    self.assertEqual(before[field], after[field])
        rows = {r["club_id_candidate"]: r for r in result["rows"] if r["club_id_candidate"]}
        self.assertEqual(rows["comercial_campo_grande"]["source_uf"], "MS")
        self.assertEqual(rows["operario_campo_grande"]["source_uf"], "MT")
        self.assertEqual(rows["operario_campo_grande"]["source_jurisdiction"], "Mato Grosso")

    def test_rejects_homonyms_and_retroactive_relabeling(self):
        for candidate, field, wrong in (
                ("operario_campo_grande", "source_location", "Várzea Grande"),
                ("operario_campo_grande", "source_uf", "MS"),
                ("comercial_campo_grande", "source_uf", "MT"),
                ("comercial_campo_grande", "source_location", "Ribeirão Preto-SP"),
                ("sampaio_correa_ma", "source_location", "Saquarema"),
                ("abc_rn", "source_name", "América FC"),
                ("itabaiana_se", "evidence_id", "rsssf-a-1973")):
            with self.subTest(candidate=candidate, field=field):
                prior = preceding_review()
                key = next(key for key, value in SINGLETONS.items() if value[0] == candidate)
                row = next(r for r in prior["rows"] if tuple(r[k] for k in
                           ("edition_id", "evidence_id", "source_name", "source_uf")) == key)
                row[field] = wrong
                with self.assertRaises(ValueError):
                    complete_overlay(prior)

    def test_public_export_is_unchanged(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        result = build_review()
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertIs(before["ranking.json"]["publication_authorized"], False)
        self.assertFalse(any(row["id"].startswith("copa_do_brasil:")
                             for row in before["observatory.json"]["editions"]))
        ids = {r["club_id_candidate"] for r in result["rows"] if r["club_id_candidate"]}
        self.assertLessEqual(ids & {r["id"] for r in before["observatory.json"]["clubs"]}, CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW)
