import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_historical_identity_1975_1976 import (
    _overlay, _with_1975_evidence, _with_1976_evidence, build_review,
)
from igfb_agent.serie_a_historical_identity_completion import build_review as prior_review
from igfb_agent.serie_a_participation_1975_1976 import build_review as participation_review
from igfb_agent.serie_a_standings_review import ARCHIVE, ROOT


class HistoricalIdentity1975And1976Test(unittest.TestCase):

    def test_state_only_londrina_does_not_fabricate_a_city_or_extend_to_other_years(self):
        from igfb_agent.serie_a_historical_identity_1975_1976 import apply_institutional_anchor
        coord = ("Londrina EC", "PR", "PR", "Londrina")
        for year in (1976, 1977):
            row = {"year": year, "source_location": "PR", "club_id_candidate": None}
            self.assertTrue(apply_institutional_anchor(row, coord))
            self.assertEqual((row["club_id_candidate"], row["source_location"]), ("londrina", "PR"))
            self.assertTrue(row["identity_anchor_url"].startswith("https://"))
        row = {"year": 1978, "source_location": "PR", "club_id_candidate": None}
        self.assertFalse(apply_institutional_anchor(row, coord))
        self.assertIsNone(row["club_id_candidate"])

    def test_continuity_is_exact_and_candidate_only(self):
        report = build_review()
        self.assertEqual((report["canonical_count"], report["base_null_count"],
                          report["proposed_count"], report["remaining_unproposed_count"]), (42, 54, 54, 0))
        self.assertEqual(report["proposed_by_year"], {1975: 21, 1976: 33})
        anchors = {"america_gb", "america_rn", "paysandu", "goias", "csa", "desportiva_es", "figueirense"}
        existing = {"america_mg", "nacional_am", "nautico", "santa_cruz"}
        expected = {1975: existing | anchors | {"remo", "moto_club_ma", "comercial_campo_grande",
                                                "rio_negro_am", "tiradentes_pi", "americano_campos",
                                                "campinense", "ceub", "sergipe", "goiania"},
                    1976: existing | anchors | {"abc_rn", "botafogo_sp", "ponte_preta", "avai", "caxias", "londrina",
                                                "mixto", "volta_redonda", "remo", "operario_campo_grande", "goiania",
                                                "rio_branco_es", "confianca", "uberaba", "rio_negro_am", "americano_campos",
                                                "fluminense_feira", "botafogo_pb", "treze", "crb", "sampaio_correa", "flamengo_pi"}}
        for year, ids in expected.items():
            candidates = [r for r in report["rows"] if r["year"] == year and r["club_id_candidate"]]
            self.assertEqual({r["club_id_candidate"] for r in candidates}, ids)
            self.assertTrue(all(r["club_id"] is None and r["approved"] is False for r in candidates))
            self.assertTrue(all(h["identity_evidence_url"].startswith("https://")
                                for r in candidates for h in r["identity_precedents"]))
        rows = {(r["year"], r["game_label"]): r for r in report["rows"]}
        remo = rows[1976, "Remo"]
        self.assertEqual((remo["source_location"], remo["source_uf"], remo["identity_context_uf"],
                          remo["club_id_candidate"]), ("Belém-SP", "SP", "PA", "remo"))
        self.assertEqual(remo["contemporary_fixture_evidence"]["role"], "contemporary_fixture_city")
        operario = rows[1976, "Operário"]
        goiania = rows[1976, "Goiânia"]
        self.assertEqual((operario["source_location"], operario["source_uf"], operario["source_table_name"]),
                         ("Campo Grande-MT", "MT", "Operário/CG-MT"))
        self.assertTrue(operario["historical_jurisdiction_evidence_url"].endswith("lcp31.htm"))
        self.assertEqual((goiania["source_location"], goiania["source_uf"]), ("GO", "GO"))
        self.assertEqual(operario["contemporary_fixture_evidence"], goiania["contemporary_fixture_evidence"])
        volta = rows[1976, "Volta Redonda"]
        self.assertEqual((volta["source_location"], volta["club_id_candidate"]), ("RJ", "volta_redonda"))
        self.assertIs(volta["approved"], False)
        self.assertEqual(rows[1975, "América-RJ"]["club_id_candidate"], "america_gb")
        self.assertEqual(rows[1975, "América-RJ"]["source_uf"], "RJ")
        comercial = rows[1975, "Comercial"]
        self.assertEqual((comercial["source_location"], comercial["source_uf"], comercial["source_table_name"]),
                         ("Campo Grande-MT", "MT", "Comercial-MS"))
        self.assertEqual(comercial["contemporary_fixture_evidence"]["home"], "Atlético-PR")
        self.assertEqual(comercial["contemporary_fixture_evidence"]["role"], "contemporary_result_no_home_inference")
        for name in ("Americano", "CEUB"):
            self.assertEqual(rows[1975, name]["source_group"], "D")
            self.assertEqual(rows[1975, name]["contemporary_fixture_evidence"]["archive_section"], "Group 6")
        self.assertEqual(rows[1975, "Goiânia"]["source_location"], "GO")
        self.assertEqual(rows[1975, "Desportiva"]["source_location"], "Cariacica-ES")
        self.assertTrue(rows[1975, "Desportiva"]["identity_anchor_url"].startswith("https://"))
        self.assertEqual(rows[1976, "Botafogo-PB"]["club_id_candidate"], "botafogo_pb")
        self.assertEqual(rows[1976, "Flamengo-PI"]["club_id_candidate"], "flamengo_pi")
        self.assertEqual(rows[1976, "Fluminense-BA"]["club_id_candidate"], "fluminense_feira")
        self.assertEqual(rows[1976, "Fluminense-RJ"]["club_id"], "fluminense")
        self.assertEqual(rows[1976, "Rio Branco"]["source_location"], "Cariacica-ES")
        self.assertEqual(rows[1976, "Rio Branco"]["source_table_name"], "Rio Branco-ES")
        self.assertEqual(rows[1976, "Uberaba"]["source_location"], "MG")
        self.assertEqual(rows[1976, "Americano"]["contemporary_fixture_evidence"]["archive_date"], "Sep 5")
        for home, away in (("Treze", "CRB"), ("Sampaio Corrêa", "Flamengo-PI")):
            self.assertEqual(rows[1976, home]["contemporary_fixture_evidence"],
                             rows[1976, away]["contemporary_fixture_evidence"])

    def test_refuses_wrong_group_wrong_source_and_tampered_acervo(self):
        original = _overlay(prior_review(), participation_review())
        with ZipFile(ROOT / ARCHIVE) as archive:
            raw = archive.read("br1976.bin")
        with self.assertRaisesRegex(ValueError, "Base"):
            _with_1976_evidence(original, raw + b"x")
        remo = next(r for r in original["rows"] if (r["year"], r["game_label"]) == (1976, "Remo"))
        remo["identity_context_uf"] = "SP"
        with self.assertRaisesRegex(ValueError, "contexto"):
            _with_1976_evidence(original, raw)
        remo["identity_context_uf"] = "PA"
        remo["source_group"] = "D"
        with self.assertRaisesRegex(ValueError, "divergente"):
            _with_1976_evidence(original, raw)

    def test_does_not_project_cariacica_onto_other_literals(self):
        report = participation_review()
        row = next(r for r in report["editions"][0]["participants"] if r["game_label"] == "Desportiva")
        row["source_location"] = "Vitória-ES"
        with self.assertRaisesRegex(ValueError, "Cobertura"):
            _overlay(prior_review(), report)

    def test_1975_rejects_later_stage_as_first_stage_or_wrong_uf(self):
        original = _overlay(prior_review(), participation_review())
        with ZipFile(ROOT / ARCHIVE) as archive:
            partial = _with_1976_evidence(original, archive.read("br1976.bin"))
            raw = archive.read("br1975.bin")
        ceub = next(r for r in partial["rows"] if (r["year"], r["game_label"]) == (1975, "CEUB"))
        ceub["source_group"] = "6"
        with self.assertRaisesRegex(ValueError, "divergente"):
            _with_1975_evidence(partial, raw)
        ceub["source_group"] = "D"
        comercial = next(r for r in partial["rows"] if (r["year"], r["game_label"]) == (1975, "Comercial"))
        comercial["source_uf"] = "MS"
        with self.assertRaisesRegex(ValueError, "divergente"):
            _with_1975_evidence(partial, raw)

    def test_refuses_ambiguity_and_does_not_change_exports(self):
        prior = prior_review()
        a = next(r for r in prior["rows"] if r["club_id_candidate"] == "america_mg")
        prior["rows"].append({**a, "club_id_candidate": "unrelated"})
        with self.assertRaisesRegex(ValueError, "conflitantes"):
            _overlay(prior, participation_review())
        opts = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**opts)
        build_review()
        self.assertEqual(build_public_data(**opts), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertIs(before["ranking.json"]["publication_authorized"], False)
