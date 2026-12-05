import unittest
from collections import Counter

from igfb_agent.public_export import build_public_data

from igfb_agent.serie_a_identity_review import (
    _alias_index, build_identity_review, resolve_rows,
)


class SerieAIdentityReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_identity_review()

    def test_real_coverage_never_homologates(self):
        self.assertEqual(self.report["total_rows"], 470)
        self.assertEqual(self.report["status_counts"], {
            "catalog_candidate": 374, "known_identity_missing_from_catalog": 1,
            "needs_identity_evidence": 4, "no_catalog_alias": 14, "proposed_identity_candidate": 77,
        })
        self.assertTrue(all(r["approved"] is False for r in self.report["rows"]))
        self.assertEqual(self.report["approved_results"], 0)
        self.assertFalse(self.report["ranking_authorized"])

    def test_atletico_depends_on_year_and_source(self):
        candidates = {(r["year"], r["source_club"]): r for r in self.report["rows"]}
        self.assertEqual(candidates[2019, "Atlético"]["club_id_candidate"], "atletico_mg")
        self.assertEqual(candidates[2021, "Atlético"]["club_id_candidate"], "atletico_go")
        self.assertEqual(candidates[2021, "Atlético"]["status"], "proposed_identity_candidate")
        self.assertEqual(candidates[2021, "Atlético"]["documented_name_without_catalog"],
                         "Atlético Goianiense (GO)")
        self.assertEqual(candidates[2021, "America"]["documented_name_without_catalog"],
                         "América Futebol Clube (MG)")
        self.assertIsNone(candidates[2010, "Grêmio Prudente"]["club_id_candidate"])
        self.assertEqual(candidates[2010, "Grêmio"]["club_id_candidate"], "gremio")

    def test_no_global_alias_for_homonyms_or_missing_catalog_id(self):
        with self.assertRaises(ValueError):
            _alias_index({"atletico_mg"}, {"atletico_mg": ["Atlético"]})
        with self.assertRaises(ValueError):
            _alias_index({"atletico_mg"}, {"atletico_go": ["Atlético-GO"]})
        with self.assertRaises(ValueError):
            _alias_index({"a", "b"}, {"a": ["Nome"], "b": ["Nome"]})

    def test_source_or_position_change_does_not_reuse_edition_alias(self):
        ids = {r["club_id_candidate"] for r in self.report["rows"] if r["status"] == "catalog_candidate"}
        table = {"year": 2019, "approved": False, "source_kind": "archived_rsssf",
                 "source_url": "https://example.test", "evidence_id": "fixture",
                 "rows": [{"source_club": "Atlético", "position": 13}]}
        with self.assertRaisesRegex(ValueError, "origem"):
            resolve_rows([table], ids)
        table["source_kind"] = "cbf_normalized_final_table"
        table["rows"][0]["position"] = 12
        with self.assertRaisesRegex(ValueError, "posição"):
            resolve_rows([table], ids)

    def test_source_backed_proposals_and_public_invariance(self):
        inputs = {"commit_sha": "a" * 40, "generated_at": "2026-12-05T00:00:00Z", "current_year": 2026}
        before = build_public_data(**inputs)
        report = build_identity_review()
        after = build_public_data(**inputs)
        self.assertEqual(before, after)
        self.assertEqual(after["manifest.json"]["approved_results"], 54)
        self.assertIs(after["ranking.json"]["publication_authorized"], False)
        self.assertEqual(after["ranking.json"]["ranking"], [])
        self.assertEqual(report["mapped_candidates"], 451)
        self.assertEqual(Counter(r["club_id_candidate"] for r in report["rows"]
                                 if r["status"] == "proposed_identity_candidate"),
                         {"goias": 15, "figueirense": 11, "ponte_preta": 9,
                          "atletico_go": 8, "chapecoense": 7, "avai": 7,
                          "parana": 6, "criciuma": 5, "nautico": 5, "cuiaba": 4})
        self.assertTrue(all(c["crest"] is None for c in report["proposed_catalog_clubs"]))
        public_ids = {c["id"] for c in after["observatory.json"]["clubs"]}
        self.assertFalse(public_ids & {c["id"] for c in report["proposed_catalog_clubs"]})

    def test_alias_cannot_repeat_same_club_in_an_edition(self):
        ids = {r["club_id_candidate"] for r in self.report["rows"] if r["status"] == "catalog_candidate"}
        table = {"year": 2010, "approved": False, "source_kind": "archived_rsssf",
                 "source_url": "https://example.test", "evidence_id": "fixture",
                 "rows": [{"source_club": "Grêmio", "position": 1},
                          {"source_club": "Grêmio/RS", "position": 2}]}
        with self.assertRaisesRegex(ValueError, "duplicado"):
            resolve_rows([table], ids)
