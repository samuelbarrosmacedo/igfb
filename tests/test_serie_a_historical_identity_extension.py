import copy
import unittest

from igfb_agent.serie_a_identity_review import CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW
from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_historical_identity_overlay import build_review as base_review
from igfb_agent.serie_a_historical_identity_extension import build_review, extend_overlay


class HistoricalIdentityExtensionTest(unittest.TestCase):
    def test_keeps_originals_and_separates_three_americas(self):
        base = base_review()
        snapshot = copy.deepcopy(base)
        extended = extend_overlay(base)
        self.assertEqual(base, snapshot)
        self.assertEqual([extended[k] for k in ("canonical_count", "base_null_count", "proposed_count",
                                                "historical_proposal_count", "remaining_unproposed_count")],
                         [76, 50, 44, 24, 6])
        for old, new in zip(base["rows"], extended["rows"], strict=True):
            for key in set(old) - {"club_id_candidate", "identity_method", "identity_evidence_url"}:
                self.assertEqual(old[key], new[key])
            if old["club_id_candidate"]:
                self.assertEqual(old, new)
        self.assertCountEqual(
            [r.get("match_name") or r.get("source_table_name") for r in extended["rows"]
             if r["club_id"] is None and r["club_id_candidate"] is None],
            ["ABC", "Moto Clube", "Comercial", "Sampaio Correa", "Operário/CG", "Itabaiana"])
        for uf, club, count in (("GB", "america_gb", 4), ("MG", "america_mg", 4), ("RN", "america_rn", 2)):
            self.assertEqual([r["club_id_candidate"] for r in extended["rows"]
                              if r["source_name"] in {"América FC", "AMÉRICA Futebol Clube"}
                              and r["source_uf"] == uf], [club] * count)

    def test_rejects_historical_coordinate_drift(self):
        for field, value in (("source_uf", "RJ"), ("source_name", "America FC"),
                             ("source_location", "Natal-RN"), ("evidence_id", "rsssf-a-1972")):
            with self.subTest(field=field):
                base = base_review()
                row = next(r for r in base["rows"] if r["year"] == 1971 and r["source_uf"] == "GB"
                           and r["source_name"] == "América FC")
                row[field] = value
                with self.assertRaises(ValueError):
                    extend_overlay(base)
        base = base_review()
        next(r for r in base["rows"] if r["year"] == 1974 and r["source_name"] == "OLARIA Atlético Clube"
             )["source_jurisdiction"] = "Rio de Janeiro"
        with self.assertRaisesRegex(ValueError, "Coordenada"):
            extend_overlay(base)

    def test_public_export_does_not_contain_proposed_ids(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        extension = build_review()
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertIs(before["ranking.json"]["publication_authorized"], False)
        public_ids = {c["id"] for c in before["observatory.json"]["clubs"]}
        self.assertLessEqual(public_ids & {r["club_id_candidate"] for r in extension["rows"] if r["club_id_candidate"]}, CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW)
