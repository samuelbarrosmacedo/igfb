import unittest

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_historical_identity_1977_1978 import apply_overlay, build_review
from igfb_agent.serie_a_historical_identity_completion import build_review as prior_review
from igfb_agent.serie_a_participation_1977_1978 import build_review as participation_review


class HistoricalIdentity1977And1978Test(unittest.TestCase):
    def test_1977_contemporary_press_provenance(self):
        rows = {r["club_id_candidate"]: r for r in build_review()["rows"] if r["year"] == 1977}
        for cid, state, group, issue in (
            ("gremio_maringa", "PR", "A", "18832.pdf#page=8"),
            ("joinville", "SC", "A", "18832.pdf#page=8"),
            ("river_pi", "PI", "C", "18854.pdf#page=3"),
            ("flamengo_pi", "PI", "C", "18854.pdf#page=3"),
            ("goiania", "GO", "D", "18849.pdf#page=8"),
            ("vila_nova_go", "GO", "D", "18849.pdf#page=8"),
            ("vitoria_es", "ES", "E", "18905.pdf#page=15"),
            ("nacional_am", "AM", "F", "18849.pdf#page=8"),
            ("uberaba", "MG", "F", "18849.pdf#page=8"),
        ):
            row = rows[cid]
            self.assertEqual((row["source_uf"], row["source_group"]), (state, group))
            self.assertTrue(row["identity_fixture_url"].endswith(issue))
            self.assertEqual(row["identity_method"], "archived_roster_and_contemporary_press")
            self.assertIsNone(row["club_id"])
            self.assertFalse(row["approved"])

    def test_only_literals_with_a_roster_and_traceable_precedent(self):
        p = build_review()
        self.assertEqual((p["canonical_count"], p["base_null_count"],
                          p["proposed_count"], p["remaining_unproposed_count"]), (43, 93, 93, 0))
        self.assertEqual(p["proposed_by_year"], {1977: 40, 1978: 53})
        expected = {"abc_rn", "sergipe", "america_mg", "remo", "america_gb", "america_rn", "paysandu",
                    "goias", "csa", "desportiva_es", "ponte_preta", "botafogo_sp",
                    "botafogo_pb", "americano_campos", "sampaio_correa", "fast_am"}
        for year, ids in [(1977, expected | {"avai", "caxias", "londrina", "dom_bosco", "operario_campo_grande", "volta_redonda", "crb",
                                             "treze", "goytacaz", "confianca", "fluminense_feira",
                                             "nautico", "santa_cruz", "xv_piracicaba", "brasilia_ec",
                                             "gremio_maringa", "joinville", "river_pi", "flamengo_pi",
                                             "goiania", "vila_nova_go", "vitoria_es", "nacional_am", "uberaba"}),
                          (1978, expected | {"nautico", "figueirense", "caxias", "londrina", "dom_bosco", "mixto", "bangu",
                                             "chapecoense", "uberaba", "uberlandia", "anapolina", "noroeste_bauru", "goytacaz", "comercial_campo_grande", "comercial_ribeirao_preto", "joinville", "crb", "volta_redonda", "confianca",
                                             "gremio_maringa", "colorado_curitiba", "villa_nova_mg", "campinense",
                                             "brasilia_ec", "vila_nova_go", "moto_club", "river_pi", "rio_branco_es", "itabuna_ec",
                                             "brasil_pelotas", "xv_piracicaba", "nacional_am", "operario_campo_grande",
                                             "america_rio_preto", "flamengo_pi", "santa_cruz", "sport"})]:
            rows = [r for r in p["rows"] if r["year"] == year and r["club_id_candidate"]]
            self.assertEqual({r["club_id_candidate"] for r in rows}, ids)
            self.assertTrue(all(r["club_id"] is None and r["approved"] is False
                                and (r["roster_listed"] is True or r["identity_method"] == "exact_group_and_match_sheet_no_roster")
                                for r in rows))
            self.assertTrue(all(len(h["archived_sha256"]) == 64 and h["identity_evidence_url"].startswith("https://")
                                for r in rows for h in r["identity_precedents"]))
        rows = {(r["year"], r["match_name"]): r for r in p["rows"]}
        self.assertEqual(rows[1977, "América-RJ"]["club_id_candidate"], "america_gb")
        self.assertTrue(rows[1977, "América-RJ"]["identity_anchor_url"].startswith("https://"))
        self.assertEqual(rows[1978, "Botafogo-PB"]["club_id_candidate"], "botafogo_pb")
        self.assertEqual(rows[1978, "América-SP"]["club_id_candidate"], "america_rio_preto")
        missing = [r for r in p["rows"] if not r["roster_listed"]]
        self.assertEqual({r["match_name"] for r in missing}, {"Santa Cruz", "Sport"})
        self.assertEqual({r["club_id_candidate"] for r in missing}, {"santa_cruz", "sport"})
        self.assertTrue(all(r["source_name"] is None and r["source_location"] is None
                            and r["source_uf"] is None and r["club_id"] is None and not r["approved"]
                            for r in missing))
        self.assertEqual(rows[1977, "Sport"]["club_id"], "sport")
        self.assertIsNone(rows[1977, "Sport"]["club_id_candidate"])

    def test_1978_fixture_corroboration_does_not_merge_homonyms(self):
        r = build_review()
        rows = {(p["year"], p["source_table_name"]): p for p in r["rows"]}
        for club, cid in (("Uberaba", "uberaba"), ("Uberlândia", "uberlandia"),
                          ("Chapecoense", "chapecoense"), ("Goytacaz", "goytacaz")):
            row = rows[1978, club]
            self.assertEqual(row["club_id_candidate"], cid)
            self.assertFalse(row["approved"])
            self.assertTrue(row["identity_anchor_url"].startswith("https://"))
        self.assertEqual(rows[1978, "Americano"]["club_id_candidate"], "americano_campos")
        self.assertEqual(rows[1978, "Comercial-MT"]["club_id_candidate"], "comercial_campo_grande")

    def test_conflicting_precedent_rejected_and_public_data_unchanged(self):
        p = prior_review()
        a = next(r for r in p["rows"] if r["club_id_candidate"] == "america_mg")
        p["rows"].append({**a, "club_id_candidate": "unrelated"})
        with self.assertRaisesRegex(ValueError, "conflitantes"):
            apply_overlay(p, participation_review())
        opts = {"generated_at": "2026-12-05T00:00:00Z"}
        public = build_public_data(**opts)
        build_review()
        self.assertEqual(build_public_data(**opts), public)
        self.assertEqual(public["manifest.json"]["approved_results"], 54)
        self.assertEqual(public["ranking.json"]["ranking"], [])
        self.assertIs(public["ranking.json"]["publication_authorized"], False)


class OperarioCampoGrandeTest(unittest.TestCase):
    def test_historical_jurisdiction_and_edition_stay_literal(self):
        rows = [r for r in build_review()["rows"] if r["source_name"] == "Operário FC"]
        self.assertEqual([(r["year"], r["source_location"], r["source_uf"], r["source_table_name"],
                           r["club_id_candidate"], r["approved"]) for r in rows],
                         [(1977, "Campo Grande-MT", "MT", "Operário/CG", "operario_campo_grande", False),
                          (1978, "Campo Grande-MT", "MT", "Operário/CG-MT", "operario_campo_grande", False)])


class Comercial1978Test(unittest.TestCase):
    def test_comercial_homonyms_remain_distinct(self):
        rows = {r["source_table_name"]: r for r in build_review()["rows"] if r["year"] == 1978}
        for label, name, literal_place, uf, candidate in (
            ("Comercial-MT", "EC Comercial", "Campo Grande-MT", "MT", "comercial_campo_grande"),
            ("Comercial-SP", "Comercial FC", "Ribeirão Preto-SP", "SP", "comercial_ribeirao_preto"),
            ("Joinville", "Joinville EC", "Joinville-SC", "SC", "joinville"),
        ):
            row = rows[label]
            self.assertEqual((row["source_name"], row["source_location"], row["source_uf"],
                              row["club_id_candidate"], row["approved"]),
                             (name, literal_place, uf, candidate, False))


class GrupoRegional1978Test(unittest.TestCase):
    def test_three_identities_and_itabuna_is_not_grapiuna(self):
        rows = {(r["year"], r["source_table_name"]): r for r in build_review()["rows"]}
        for label, cid in (("CRB", "crb"), ("Volta Redonda", "volta_redonda"), ("Confiança", "confianca")):
            self.assertEqual(rows[1978, label]["club_id_candidate"], cid)
            self.assertIs(rows[1978, label]["approved"], False)
        for label, place, cid in (("CRB", "Maceió-AL", "crb"), ("Volta Redonda", "RJ", "volta_redonda")):
            row = rows[1977, label]
            self.assertEqual((row["source_location"], row["club_id_candidate"], row["approved"]), (place, cid, False))
        self.assertEqual(rows[1977, "Confiança"]["club_id_candidate"], "confianca")
        itabuna = rows[1978, "Itabuna"]
        self.assertEqual((itabuna["source_name"], itabuna["source_group"], itabuna["club_id_candidate"]),
                         ("Itabuna AC", "D", "itabuna_ec"))
        self.assertFalse(itabuna["approved"])
        self.assertTrue(itabuna["identity_fixture_url"].endswith("1978.05.14.pdf#page=12"))
        self.assertEqual(itabuna["identity_edition_guide_url"], "https://placar.com.br/revista/edicao-413/")


class Continuity1977And1978Test(unittest.TestCase):
    def test_exact_literal_and_group_are_required(self):
        for field, altered in (("source_location", "Ribeirão Preto-SP"), ("source_group", "Z"),
                               ("source_uf", "SP"), ("source_table_name", "America"), ("roster_listed", False)):
            with self.subTest(field=field):
                base = participation_review()
                row = next(p for e in base["editions"] if e["year"] == 1978
                           for p in e["participants"] if p["match_name"] == "Americano")
                row[field] = altered
                with self.assertRaisesRegex(ValueError, "Cobertura ou segregação"):
                    apply_overlay(prior_review(), base)

    def test_fast_stays_distinct_from_nacional(self):
        rows = [r for r in build_review()["rows"] if r["match_name"] in ("Fast", "Nacional")]
        self.assertEqual(len(rows), 4)
        for r in rows:
            expected = "fast_am" if r["match_name"] == "Fast" else "nacional_am"
            self.assertEqual(r["club_id_candidate"], expected)
            self.assertFalse(r["approved"])


    def test_preserves_edition_and_does_not_merge_regional_homonyms(self):
        rows = {(r["year"], r["source_table_name"]): r for r in build_review()["rows"]}
        self.assertEqual(rows[1977, "Vila Nova"]["club_id_candidate"], "vila_nova_go")
        self.assertEqual(rows[1977, "Vitória-ES"]["club_id_candidate"], "vitoria_es")
        self.assertNotEqual(rows[1977, "Vitória-BA"]["club_id"], "vitoria_es")
        self.assertEqual(rows[1977, "Grêmio Maringá"]["club_id_candidate"], "gremio_maringa")
        self.assertEqual(rows[1977, "Ríver"]["club_id_candidate"], "river_pi")
        self.assertEqual(rows[1977, "Flamengo-PI"]["club_id_candidate"], "flamengo_pi")
        self.assertNotEqual(rows[1977, "Flamengo-RJ"]["club_id"], "flamengo_pi")
        self.assertEqual(rows[1978, "Villa Nova-MG"]["club_id_candidate"], "villa_nova_mg")
        self.assertEqual(rows[1978, "Vila Nova-GO"]["club_id_candidate"], "vila_nova_go")
        self.assertEqual(rows[1978, "Colorado"]["club_id_candidate"], "colorado_curitiba")
        itabuna = rows[1978, "Itabuna"]
        self.assertEqual((itabuna["source_name"], itabuna["source_group"], itabuna["club_id_candidate"]),
                         ("Itabuna AC", "D", "itabuna_ec"))
        self.assertFalse(itabuna["approved"])
        self.assertTrue(itabuna["identity_fixture_url"].endswith("1978.05.14.pdf#page=12"))
        self.assertEqual(itabuna["identity_edition_guide_url"], "https://placar.com.br/revista/edicao-413/")
        row = rows[1978, "Rio Branco"]
        self.assertEqual((row["club_id_candidate"], row["source_location"], row["source_group"]),
                         ("rio_branco_es", "Cariacica-ES", "C"))
        self.assertTrue(row["identity_anchor_url"].startswith("https://www.futebolcapixaba.com/"))
        self.assertTrue(row["identity_fixture_url"].endswith("per829587_1978_00104.pdf#page=2"))
        self.assertFalse(row["approved"])

    def test_split_labels_require_the_city_and_exact_table_label(self):
        rows = {(r["year"], r["source_table_name"]): r for r in build_review()["rows"]}
        for name, cid in (("Brasil (Pelotas)", "brasil_pelotas"), ("XV de Novembro (Pir.)", "xv_piracicaba")):
            row = rows[1978, name]
            self.assertEqual(row["club_id_candidate"], cid)
            self.assertFalse(row["approved"])
            self.assertTrue(row["identity_draw_url"].endswith("1978_00101.pdf#page=2"))
            base = participation_review()
            next(p for e in base["editions"] if e["year"] == 1978
                 for p in e["participants"] if p["source_table_name"] == name)["source_table_name"] = row["match_name"]
            with self.assertRaisesRegex(ValueError, "Cobertura ou segregação"):
                apply_overlay(prior_review(), base)

    def test_missing_roster_cannot_be_fabricated_or_move_groups(self):
        for field, value in (("roster_listed", True), ("source_name", "Santa Cruz Futebol Clube"),
                             ("source_group", "E")):
            base = participation_review()
            row = next(p for e in base["editions"] if e["year"] == 1978
                       for p in e["participants"] if p["source_table_name"] == "Santa Cruz")
            row[field] = value
            with self.assertRaisesRegex(ValueError, "Cobertura ou segregação"):
                apply_overlay(prior_review(), base)

    def test_archived_opponent_coordinates_and_incomplete_places_are_preserved(self):
        rows = {r["source_table_name"]: r for r in build_review()["rows"] if r["year"] == 1977}
        for label, cid, place, group in (("Náutico", "nautico", "Recife-PE", "B"),
                                        ("Santa Cruz", "santa_cruz", "PE", "B"),
                                        ("XV/Novembro (P)", "xv_piracicaba", "Piracicaba-SP", "B"),
                                        ("Brasília", "brasilia_ec", "DF", "D")):
            row = rows[label]
            self.assertEqual((row["club_id_candidate"], row["source_location"], row["source_group"]),
                             (cid, place, group))
            self.assertTrue(row["identity_fixture_url"].endswith("campeao-brasileiro-de-1977/"))
            self.assertFalse(row["approved"])
        base = participation_review()
        next(p for e in base["editions"] if e["year"] == 1977
             for p in e["participants"] if p["source_table_name"] == "XV/Novembro (P)")["source_location"] = "Jaú-SP"
        with self.assertRaisesRegex(ValueError, "Cobertura ou segregação"):
            apply_overlay(prior_review(), base)
