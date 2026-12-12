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
            "catalog_candidate": 442, "proposed_identity_candidate": 28,
        })
        self.assertTrue(all(r["approved"] is False for r in self.report["rows"]))
        self.assertEqual(self.report["approved_results"], 0)
        self.assertFalse(self.report["ranking_authorized"])

    def test_atletico_depends_on_year_and_source(self):
        candidates = {(r["year"], r["source_club"]): r for r in self.report["rows"]}
        self.assertEqual(candidates[2019, "Atlético"]["club_id_candidate"], "atletico_mg")
        self.assertEqual(candidates[2021, "Atlético"]["club_id_candidate"], "atletico_go")
        self.assertEqual(candidates[2021, "Atlético"]["status"], "catalog_candidate")
        self.assertEqual(candidates[2021, "Atlético"]["documented_name_without_catalog"],
                         "Atlético Goianiense (GO)")
        self.assertEqual(candidates[2021, "America"]["documented_name_without_catalog"],
                         "América Futebol Clube (MG)")
        self.assertEqual(candidates[2010, "Grêmio"]["club_id_candidate"], "gremio")

    def test_america_and_barueri_are_scoped_not_global(self):
        expected = {
            (2011, 19, "América"): "america_mg",
            (2016, 20, "América"): "america_mg",
            (2021, 8, "America"): "america_mg",
            (2009, 11, "Barueri"): "gremio_barueri",
            (2010, 20, "Grêmio Prudente"): "gremio_barueri",
        }
        candidates = {(r["year"], r["position"], r["source_club"]): r for r in self.report["rows"]}
        self.assertEqual({key: candidates[key]["club_id_candidate"] for key in expected}, expected)
        self.assertTrue(all(candidates[key]["identity_evidence_url"] for key in expected))
        ids = {r["club_id_candidate"] for r in self.report["rows"] if r["status"] == "catalog_candidate"}
        for key in expected:
            year, position, name = key
            source = candidates[key]["source_kind"]
            table = {"year": year, "approved": False, "source_kind": source,
                     "source_url": "https://example.test", "evidence_id": "fixture",
                     "rows": [{"source_club": name, "position": position + 1}]}
            with self.assertRaisesRegex(ValueError, "posição"):
                resolve_rows([table], ids)
            table["rows"][0]["position"] = position
            table["source_kind"] = "outra_fonte"
            with self.assertRaisesRegex(ValueError, "origem"):
                resolve_rows([table], ids)
        # Uma grafia ambígua fora das ocorrências registradas não ganha ID.
        table = {"year": 2012, "approved": False, "source_kind": "archived_rsssf",
                 "source_url": "https://example.test", "evidence_id": "fixture",
                 "rows": [{"source_club": name, "position": i} for i, name in
                          enumerate(("América", "Barueri", "Grêmio Prudente"), 1)]}
        self.assertTrue(all(r["club_id_candidate"] is None for r in resolve_rows([table], ids)))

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
        self.assertEqual(report["mapped_candidates"], 470)
        self.assertEqual(Counter(r["club_id_candidate"] for r in report["rows"]
                                 if r["status"] == "proposed_identity_candidate"),
                         {"figueirense": 11, "nautico": 5,
                          "paysandu": 3, "santa_cruz": 2, "gremio_barueri": 2, "america_rn": 1,
                          "brasiliense": 1, "ipatinga": 1, "joinville": 1, "santo_andre": 1})
        self.assertTrue(all(c["crest"] is None for c in report["proposed_catalog_clubs"]))
        public_ids = {c["id"] for c in after["observatory.json"]["clubs"]}
        self.assertFalse(public_ids & {c["id"] for c in report["proposed_catalog_clubs"]})
        self.assertEqual(len(report["catalog_registered_from_proposals"]), 10)
        registered = {c["id"]: c for c in after["observatory.json"]["clubs"]
                      if c["id"] in report["catalog_registered_from_proposals"]}
        self.assertEqual(set(registered), set(report["catalog_registered_from_proposals"]))
        self.assertTrue(all(c["crest"]["source_url"].startswith("https://commons.wikimedia.org/wiki/File:")
                            and "PD-textlogo" in c["crest"]["license"] for cid, c in registered.items() if cid not in {"parana", "csa", "ponte_preta"}))

    def test_new_catalog_cards_are_not_sporting_approvals(self):
        records = self.report["rows"]
        data = build_public_data(current_year=2026)
        clubs = {c["id"]: c for c in data["clubs.json"]["clubs"]}
        for cid, state, city, year, position, occurrences in (
            ("parana", "PR", "Curitiba", 2018, 20, 6),
            ("csa", "AL", "Maceió", 2019, 18, 1),
            ("ponte_preta", "SP", "Campinas", 2017, 19, 9),
        ):
            rows = [r for r in records if r["club_id_candidate"] == cid]
            self.assertEqual(len(rows), occurrences)
            self.assertTrue(all(r["status"] == "catalog_candidate" and r["approved"] is False for r in rows))
            self.assertTrue(any(r["year"] == year and r["position"] == position for r in rows))
            card = clubs[cid]
            self.assertEqual((card["state"], card["city"]), (state, city))
            self.assertTrue(all(card[k] is None for k in ("crest","titles","score","relegations","participations")))
        self.assertEqual(data["manifest.json"]["approved_results"], 54)
        self.assertFalse(data["ranking.json"]["publication_authorized"])

    def test_alias_cannot_repeat_same_club_in_an_edition(self):
        ids = {r["club_id_candidate"] for r in self.report["rows"] if r["status"] == "catalog_candidate"}
        table = {"year": 2010, "approved": False, "source_kind": "archived_rsssf",
                 "source_url": "https://example.test", "evidence_id": "fixture",
                 "rows": [{"source_club": "Grêmio", "position": 1},
                          {"source_club": "Grêmio/RS", "position": 2}]}
        with self.assertRaisesRegex(ValueError, "duplicado"):
            resolve_rows([table], ids)
