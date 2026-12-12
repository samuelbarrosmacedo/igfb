"""O lote só vincula coordenadas literais verificadas e não promove resultados."""
from copy import deepcopy
from importlib import import_module
import json
import unittest

from igfb_agent.serie_a_identity_review import CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW
from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_historical_identity_1979_1986 import KEY_YEARS, ROOT, build_overlay, build_review


class HistoricalIdentity19791986Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reports = [import_module(f"igfb_agent.serie_a_participation_{y}").build_review() for y in KEY_YEARS]
        cls.archives = {r["year"]: r["archived_sha256"] for r in cls.reports}
        config = json.loads((ROOT / "config/observatory.json").read_text(encoding="utf-8"))
        cls.catalog = {c["id"] for c in config["clubs"]} - CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW

    def test_1983_matchday_anchors_preserve_group_and_source(self):
        rows = {p["club_id_candidate"]: p for p in build_review()["proposals"] if p["year"] == 1983}
        for cid in ("rio_negro_am", "moto_club", "sergipe", "galicia", "tiradentes_pi",
                    "campo_grande_rj", "juventus_sp", "rio_branco_es", "ferroviaria_araraquara", "brasilia_ec", "treze"):
            self.assertTrue(rows[f"historical:{cid}"]["identity_fixture_url"].endswith("03_06.pdf#page=24"))
        reports = deepcopy(self.reports)
        edition = next(r for r in reports if r["year"] == 1983)
        next(r for r in edition["participants"] if r["source_table_name"] == "Galícia")["entry_group"] = "D"
        with self.assertRaises(ValueError):
            build_overlay(reports, self.archives, self.catalog)

    def test_1983_campo_grande_identity_keeps_disputed_entry_route(self):
        reports = deepcopy(self.reports)
        edition = next(r for r in reports if r["year"] == 1983)
        row = next(r for r in edition["participants"] if r["source_table_name"] == "Campo Grande")
        self.assertEqual(row["entry_route"], "prior_taca_de_prata_year_disputed")
        row["entry_route"] = "state_roster"
        with self.assertRaisesRegex(ValueError, "ingresso"):
            build_overlay(reports, self.archives, self.catalog)

    def test_1983_january_distinguishes_comercial_and_vila_nova(self):
        rows = {p["club_id_candidate"]: p for p in build_review()["proposals"] if p["year"] == 1983}
        for key, uf in (("comercial_campo_grande", "MS"), ("mixto", "MT"), ("vila_nova_go", "GO")):
            row = rows[f"historical:{key}"]
            self.assertEqual(row["source_uf"], uf)
            self.assertTrue(row["identity_fixture_url"].endswith("01_27.pdf#page=22"))
        for label, uf in (("Comercial", "SP"), ("Vila Nova", "MG")):
            reports = deepcopy(self.reports)
            edition = next(r for r in reports if r["year"] == 1983)
            row = next(r for r in edition["participants"] if r["source_table_name"] == label)
            row.get("entry_roster_literal", row)["source_uf"] = uf
            with self.assertRaisesRegex(ValueError, "coordenada"):
                build_overlay(reports, self.archives, self.catalog)

    def test_1983_preserves_second_phase_ingress_and_botafogo_identity(self):
        rows = {p["club_id_candidate"]: p for p in build_review()["proposals"] if p["year"] == 1983}
        for key, uf in (("colorado_curitiba", "PR"), ("uberaba", "MG"), ("americano_campos", "RJ"), ("botafogo_ribeirao", "SP")):
            row = rows[f"historical:{key}"]
            self.assertEqual(row["source_uf"], uf)
            self.assertTrue(row["identity_fixture_url"].endswith("03_11.pdf#page=15"))
        for label in ("Colorado", "Uberaba", "Americano", "Botafogo-SP"):
            with self.subTest(label=label):
                reports = deepcopy(self.reports)
                edition = next(r for r in reports if r["year"] == 1983)
                row = next(r for r in edition["participants"] if r["source_table_name"] == label)
                row["entry_phase"] = 3 - row["entry_phase"]
                with self.assertRaisesRegex(ValueError, "ingresso"):
                    build_overlay(reports, self.archives, self.catalog)

    def test_1981_group_a_preserves_londrina_entry_route(self):
        rows = {p["club_id_candidate"]: p for p in build_review()["proposals"] if p["year"] == 1981}
        for key in ("colorado_curitiba", "inter_limeira", "vila_nova_go", "londrina"):
            self.assertTrue(rows[f"historical:{key}"]["identity_fixture_url"].endswith("02_07.pdf#page=18"))
        self.assertEqual(rows["historical:inter_limeira"]["source_city"], "Limeira")
        reports = deepcopy(self.reports)
        edition = next(r for r in reports if r["year"] == 1981)
        row = next(r for r in edition["participants"] if r["group_match_label"] == "Londrina")
        row["entry_route"] = "state_roster"
        with self.assertRaisesRegex(ValueError, "ingresso"):
            build_overlay(reports, self.archives, self.catalog)

    def test_1981_group_b_keeps_pinheiros_and_desportiva_distinct(self):
        rows = {p["club_id_candidate"]: p for p in build_review()["proposals"] if p["year"] == 1981}
        for key, uf in (("operario_campo_grande", "MS"), ("galicia", "BA"), ("pinheiros_curitiba", "PR"),
                        ("brasilia_ec", "DF"), ("desportiva_es", "ES")):
            row = rows[f"historical:{key}"]
            self.assertEqual(row["source_uf"], uf)
            self.assertTrue(row["identity_fixture_url"].endswith("02_07.pdf#page=18"))
        reports = deepcopy(self.reports)
        edition = next(r for r in reports if r["year"] == 1981)
        next(r for r in edition["participants"] if r["group_match_label"] == "Pinheiros")["entry_group"] = "A"
        with self.assertRaisesRegex(ValueError, "ingresso"):
            build_overlay(reports, self.archives, self.catalog)

    def test_1981_groups_c_d_preserve_labels_and_state_roster(self):
        rows = {p["club_id_candidate"]: p for p in build_review()["proposals"] if p["year"] == 1981}
        for key, uf in (("mixto", "MT"), ("campinense", "PB"), ("river_pi", "PI"),
                        ("crb", "AL"), ("sampaio_correa", "MA"), ("itabaiana", "SE")):
            row = rows[f"historical:{key}"]
            self.assertEqual(row["source_uf"], uf)
            self.assertTrue(row["identity_fixture_url"].endswith("02_07.pdf#page=18"))
        for label, wrong in (("Mixto", "D"), ("Sampaio Corrêa", "C")):
            reports = deepcopy(self.reports)
            edition = next(r for r in reports if r["year"] == 1981)
            next(r for r in edition["participants"] if r["group_match_label"] == label)["entry_group"] = wrong
            with self.assertRaisesRegex(ValueError, "ingresso"):
                build_overlay(reports, self.archives, self.catalog)

    def test_1981_uberaba_stays_in_second_phase_and_bangu_is_canonical(self):
        review = build_review()
        rows = [p for p in review["rows"] if p["year"] == 1981]
        self.assertEqual(len(rows), 44)
        self.assertTrue(all(p["club_id"] or p["club_id_candidate"] for p in rows))
        self.assertEqual(sum(p["club_id"] == "bangu" for p in rows), 1)
        self.assertFalse(any(p["club_id_candidate"] == "historical:bangu" for p in rows))
        row = next(p for p in review["proposals"] if p["year"] == 1981 and p["source_label"] == "Uberaba")
        self.assertTrue(row["identity_fixture_url"].endswith("03_12.pdf#page=20"))
        reports = deepcopy(self.reports)
        edition = next(r for r in reports if r["year"] == 1981)
        next(r for r in edition["participants"] if r["group_match_label"] == "Uberaba")["entry_phase"] = 1
        with self.assertRaisesRegex(ValueError, "ingresso"):
            build_overlay(reports, self.archives, self.catalog)

    def test_1984_guide_keeps_literal_group_and_state_roster(self):
        rows = {p["club_id_candidate"]: p for p in build_review()["proposals"] if p["year"] == 1984}
        for key, uf in (("tuna_luso", "PA"), ("crb", "AL"), ("treze", "PB"), ("abc", "RN"), ("confianca", "SE")):
            self.assertEqual(rows[f"historical:{key}"]["source_uf"], uf)
            self.assertTrue(rows[f"historical:{key}"]["identity_fixture_url"].endswith("/edicao-714/"))
        self.assertEqual(rows["historical:brasil_pelotas"]["source_label"], "Brasil (Pelotas)")
        self.assertIsNone(rows["historical:brasilia_ec"]["source_city"])
        self.assertEqual(rows["historical:operario_campo_grande"]["source_uf"], "MS")
        self.assertEqual(rows["historical:operario_varzea_grande"]["source_uf"], "MT")
        self.assertEqual(rows["historical:moto_club"]["source_uf"], "MA")
        self.assertIsNone(rows["historical:joinville"]["source_city"])
        self.assertIsNone(rows["historical:santo_andre"]["source_city"])
        self.assertEqual(rows["historical:catuense"]["source_city"], "Alagoinhas")
        self.assertEqual(rows["historical:rio_branco_es"]["source_uf"], "ES")
        self.assertEqual(rows["historical:auto_esporte_pi"]["source_city"], "Teresina")
        self.assertTrue(rows["historical:uberlandia"]["identity_fixture_url"].endswith("/edicao-725/pagina/52/"))
        all_rows = [r for r in build_review()["rows"] if r["year"] == 1984]
        self.assertEqual(len(all_rows), 41)
        self.assertTrue(all(r["club_id"] or r["club_id_candidate"] for r in all_rows))
        wrong_entry = deepcopy(self.reports)
        year = next(r for r in wrong_entry if r["year"] == 1984)
        next(r for r in year["participants"] if r["group_match_label"] == "Uberlândia")["entry_phase"] = 1
        with self.assertRaisesRegex(ValueError, "Uberlândia"):
            build_overlay(wrong_entry, self.archives, self.catalog)
        reports = deepcopy(self.reports)
        edition = next(r for r in reports if r["year"] == 1984)
        row = next(r for r in edition["participants"] if r["group_match_label"] == "Treze")
        row["entry_group"] = "C"
        with self.assertRaisesRegex(ValueError, "ingresso"):
            build_overlay(reports, self.archives, self.catalog)

    def test_1980_group_coordinates_do_not_merge_homonyms(self):
        rows = {x["club_id_candidate"]: x for x in build_review()["proposals"] if x["year"] == 1980}
        self.assertEqual(rows["historical:colorado_curitiba"]["source_uf"], "PR")
        self.assertEqual(rows["historical:operario_campo_grande"]["source_uf"], "MS")
        self.assertEqual(rows["historical:crb"]["source_city"], "Maceió")
        self.assertEqual(rows["historical:desportiva_es"]["source_city"], "Cariacica")
        self.assertEqual(rows["historical:flamengo_pi"]["source_city"], "Teresina")
        self.assertTrue(all(rows["historical:" + slot]["approved"] is False
                            for slot in ("crb", "flamengo_pi", "desportiva_es")))
        wrong = deepcopy(self.reports)
        year = next(r for r in wrong if r["year"] == 1980)
        next(r for r in year["participants"] if r["group_match_label"] == "Flamengo-PI")["entry_group"] = "A"
        with self.assertRaisesRegex(ValueError, "ingresso de 1980"):
            build_overlay(wrong, self.archives, self.catalog)

    def test_1982_keeps_the_two_historical_homonyms_distinct(self):
        rows = {x["club_id_candidate"]: x for x in build_review()["proposals"] if x["year"] == 1982}
        self.assertEqual(rows["historical:internacional_santa_maria"]["source_city"], "Santa Maria")
        self.assertEqual(rows["historical:xv_jau"]["source_city"], "Jaú")
        self.assertEqual(rows["historical:taguatinga_df"]["source_uf"], "DF")
        self.assertTrue(all(x["approved"] is False for x in rows.values()))
        wrong = deepcopy(self.reports)
        year = next(r for r in wrong if r["year"] == 1982)
        next(r for r in year["participants"] if r["group_match_label"] == "Internacional/SM")["entry_group"] = "G"
        with self.assertRaisesRegex(ValueError, "ingresso de 1982"):
            build_overlay(wrong, self.archives, self.catalog)

    def test_coverage_and_preservation(self):
        r = build_review()
        self.assertEqual(r["proposed_count"], 253)
        self.assertEqual(r["coverage"], {
            "historical:itabuna_ec": 1, "historical:rio_branco_es": 4,
            "historical:colorado_curitiba": 4,
            "historical:flamengo_pi": 2, "historical:xv_jau": 2,
            "historical:taguatinga_df": 1, "historical:internacional_santa_maria": 1,
            "historical:gremio_maringa": 2,
            "historical:aa_colatina": 1,
            "historical:fluminense_feira": 1,
            "historical:guara_df": 1,
            "historical:campo_grande_rj": 2,
            "historical:fast_am": 1,
            "historical:rio_negro_am": 2,
            "historical:maranhao_ac": 2,
            "historical:central_caruaru": 2,
            "historical:piaui_ec": 2, "historical:alecrim": 1,
            "historical:tiradentes_pi": 2,
            "historical:galicia": 2,
            "historical:leonico": 2,
            "historical:potiguar_mossoro": 1,
            "historical:novo_hamburgo": 1,
            "historical:brasil_pelotas": 3,
            "historical:caldense": 1,
            "historical:operario_ponta_grossa": 1,
            "historical:sao_paulo_rio_grande": 3,
            "historical:villa_nova_mg": 2,
            "historical:tuna_luso": 3,
            "historical:asa": 1,
            "historical:itumbiara": 1,
            "historical:brasilia_ec": 5,
            "historical:river_pi": 3,
            "historical:america_gb": 7, "historical:goias": 7, "historical:joinville": 8, "historical:atletico_go": 3,
            "historical:nautico": 8, "historical:paysandu": 6, "historical:remo": 4, "historical:santa_cruz": 6,
            "historical:ponte_preta": 6, "historical:america_rn": 5, "historical:csa": 6,
            "historical:nacional_am": 7, "historical:ferroviario_ce": 6, "historical:figueirense": 1,
            "historical:america_mg": 1, "historical:gama": 2, "historical:criciuma": 2, "historical:anapolina": 3,
            **dict.fromkeys(("historical:avai", "historical:chapecoense",
                             "historical:dom_bosco",

                             "historical:comercial_ribeirao_preto",
                             "historical:caxias", "historical:confianca",
                             "historical:santo_andre", "historical:catuense", "historical:auto_esporte_pi",
                             "historical:francana", "historical:sao_bento_sorocaba",
                             "historical:xv_piracicaba", "historical:goytacaz",
                             "historical:itabaiana",
                             "historical:goiania",
                             "historical:sampaio_correa"), 1),
            "historical:uberlandia": 3, "historical:corumbaense": 1, "historical:juventus_sp": 1, "historical:ferroviaria_araraquara": 1, "historical:treze": 5, "historical:botafogo_pb": 4,
            "historical:comercial_campo_grande": 3, "historical:mixto": 6, "historical:vila_nova_go": 5,
            "historical:uberaba": 3, "historical:americano_campos": 3, "historical:america_rio_preto": 1, "historical:botafogo_ribeirao": 1,
            "historical:inter_limeira": 4, "historical:londrina": 3,
            "historical:operario_campo_grande": 6, "historical:operario_varzea_grande": 3, "historical:desportiva_es": 5, "historical:pinheiros_curitiba": 2,
            "historical:campinense": 2, "historical:crb": 4, "historical:itabaiana": 4, "historical:sampaio_correa": 4,
            "historical:abc": 3, "historical:confianca": 2,
            "historical:sao_jose_sp": 1, "historical:sobradinho_df": 1, "historical:sergipe": 4, "historical:moto_club": 4,
        })
        self.assertEqual(len(r["rows"]), 403)
        self.assertEqual(sum(x["club_id"] is not None for x in r["rows"]),
                         sum(x["mapped_count"] for x in self.reports))
        self.assertTrue(all(p["club_id"] is None and p["approved"] is False for p in r["proposals"]))
        self.assertIn((1984, "historical:joinville"), {(p["year"], p["club_id_candidate"]) for p in r["proposals"]})
        expected = {"historical:joinville", "historical:goias", "historical:atletico_go"}
        lot = {p["club_id_candidate"]: p for p in r["proposals"] if p["year"] == 1986}
        self.assertTrue(expected <= lot.keys())
        self.assertEqual(lot["historical:sergipe"]["identity_fixture_url"],
                         "https://hemeroteca-pdf.bn.gov.br/325538/per325538_1986_01569.pdf#page=6")
        self.assertTrue(lot["historical:joinville"]["identity_fixture_url"].endswith("#page=42"))
        self.assertEqual(lot["historical:goias"]["identity_fixture_url"],
                         lot["historical:atletico_go"]["identity_fixture_url"])

    def test_treze_1982_and_vila_nova_homonyms_1985_hold_documentary_coordinates(self):
        lot = {(p["year"], p["club_id_candidate"]): p for p in build_review()["proposals"]}
        self.assertTrue(lot[(1982, "historical:treze")]["identity_fixture_url"].endswith("#page=39"))
        for slot, uf in (("pinheiros_curitiba", "PR"), ("vila_nova_go", "GO"),
                         ("villa_nova_mg", "MG"), ("leonico", "BA")):
            p = lot[(1985, f"historical:{slot}")]
            self.assertEqual(p["source_uf"], uf)
            self.assertTrue(p["identity_fixture_url"].endswith("01086.pdf#page=9"))
        for slot, uf in (("mixto", "MT"), ("sergipe", "SE")):
            p = lot[(1985, f"historical:{slot}")]
            self.assertEqual(p["source_uf"], uf)
            self.assertTrue(p["identity_fixture_url"].endswith("02145.pdf#page=1"))
        sao_jose = lot[(1982, "historical:sao_jose_sp")]
        self.assertEqual(sao_jose["source_city"], "São José dos Campos")
        self.assertTrue(sao_jose["identity_fixture_url"].startswith("https://museudeesportes.sjc.sp.gov.br/"))
        for year, label, field, bad in ((1982, "Treze", "entry_phase", 2),
                                        (1982, "São José", "entry_group", "C"),
                                        (1985, "Sergipe", "source_group", "D"),
                                        (1985, "Villa Nova-MG", "source_group", "C")):
            reports = deepcopy(self.reports)
            edition = next(r for r in reports if r["year"] == year)
            row = next(r for r in edition["participants"] if r.get("source_table_name") == label)
            row[field] = bad
            with self.assertRaisesRegex(ValueError, "ingresso"):
                build_overlay(reports, self.archives, self.catalog)

    def test_1986_new_identity_rejects_wrong_group_and_route(self):
        examples = (("Joinville", "source_initial_group", "A"),
                    ("Goiás", "entry_route", "state_roster"),
                    ("Atlético-GO", "entry_level", "parallel"),
                    ("Sergipe", "entry_route", "parallel_to_main"),
                    ("Sobradinho", "source_initial_group", "B"),
                    ("Operário-MS", "entry_route", "state_roster"))
        for team, field, value in examples:
            with self.subTest(team=team):
                reports = deepcopy(self.reports)
                edition = next(r for r in reports if r["year"] == 1986)
                row = next(r for r in edition["participants"] if r.get("match_name") == team)
                row[field] = value
                with self.assertRaisesRegex(ValueError, "ingresso"):
                    build_overlay(reports, self.archives, self.catalog)

    def test_1986_closure_preserves_two_rosters_and_inter_limeira(self):
        report = build_review()
        lot = {r["club_id_candidate"]: r for r in report["proposals"] if r["year"] == 1986}
        self.assertEqual(len(lot), 26)
        self.assertNotIn("historical:bangu", lot)
        self.assertEqual(sum(r["year"] == 1986 and r["club_id"] == "bangu" for r in report["rows"]), 1)
        self.assertEqual(lot["historical:rio_branco_es"]["source_entry_1986"]["source_initial_table_name"], "Rio Branco-ES")
        self.assertEqual(lot["historical:tuna_luso"]["source_entry_1986"]["entry_route"], "prior_taca_de_prata")
        self.assertEqual(lot["historical:operario_varzea_grande"]["source_name"], "CE Operário Varzea-grandense")
        for key, old, printed, target in (("treze", "E", None, "I"), ("central_caruaru", "F", "J", "J"),
                                           ("inter_limeira", "G", "K", "K")):
            entry = lot[f"historical:{key}"]["source_entry_1986"]
            self.assertEqual((entry["source_parallel_group"], entry["source_main_group"], entry["derived_main_group"]),
                             (old, printed, target))
        for label, field, value in (("Treze", "source_main_group", "I"),
                                    ("Central", "source_parallel_group", "H"),
                                    ("Internacional-SP", "main_entry_phase", 1),
                                    ("Rio Branco", "source_initial_table_name", "Rio Branco")):
            reports = deepcopy(self.reports)
            edition = next(r for r in reports if r["year"] == 1986)
            next(r for r in edition["participants"] if r["match_name"] == label)[field] = value
            with self.assertRaisesRegex(ValueError, "ingresso"):
                build_overlay(reports, self.archives, self.catalog)

    def test_1980_closure_separates_state_roster_from_prata(self):
        report = build_review()
        lot = {r["club_id_candidate"]: r for r in report["proposals"] if r["year"] == 1980}
        self.assertEqual(len(lot), 24)
        self.assertNotIn("historical:bangu", lot)
        self.assertEqual(sum(r["year"] == 1980 and r["club_id"] == "bangu" for r in report["rows"]), 1)
        self.assertEqual(lot["historical:sao_paulo_rio_grande"]["source_city"], "Rio Grande")
        self.assertEqual(lot["historical:vila_nova_go"]["source_label"], "Vila Nova")
        for key, group in (("americano_campos", "F"), ("america_rio_preto", "L")):
            self.assertEqual(lot[f"historical:{key}"]["source_entry_1980"],
                             {"entry_phase": 2, "entry_group": group, "source_group": group,
                              "entry_route": "taca_de_prata_to_second_phase"})
        for label, field, value in (("Americano", "entry_phase", 1),
                                    ("América-SP", "source_group", None),
                                    ("Mixto", "entry_group", "D"),
                                    ("Vila Nova", "entry_route", "taca_de_prata_to_second_phase")):
            reports = deepcopy(self.reports)
            edition = next(r for r in reports if r["year"] == 1980)
            next(r for r in edition["participants"] if r["group_match_label"] == label)[field] = value
            with self.assertRaisesRegex(ValueError, "ingresso"):
                build_overlay(reports, self.archives, self.catalog)

    def test_1985_closure_does_not_treat_uberlandia_as_state_entry(self):
        report = build_review()
        lot = {r["club_id_candidate"]: r for r in report["proposals"] if r["year"] == 1985}
        self.assertEqual(len(lot), 25)
        self.assertNotIn("historical:bangu", lot)
        self.assertEqual(lot["historical:uberlandia"]["source_entry_1985"],
                         {"source_group": "D", "entry_route": "prior_taca_cbf"})
        self.assertEqual(lot["historical:flamengo_pi"]["source_name"], "Flamengo FC")
        self.assertEqual(lot["historical:corumbaense"]["source_location"], "Corumbá-MS")
        for club, k, wrong in (("Uberlândia", "entry_route", "state_roster"),
                               ("Botafogo-PB", "source_group", "D"),
                               ("Brasil", "source_group", "C"),
                               ("Corumbaense", "match_name", "Comercial")):
            reports = deepcopy(self.reports)
            edition = next(r for r in reports if r["year"] == 1985)
            next(r for r in edition["participants"] if r["match_name"] == club)[k] = wrong
            with self.assertRaisesRegex(ValueError, "ingresso"):
                build_overlay(reports, self.archives, self.catalog)

    def test_1982_closure_only_links_the_rio_grande_club_in_phase_two(self):
        report = build_review()
        lot = {r["club_id_candidate"]: r for r in report["proposals"] if r["year"] == 1982}
        self.assertEqual(len(lot), 26)
        self.assertNotIn("historical:bangu", lot)
        self.assertEqual(sum(r["year"] == 1982 and r["club_id"] == "bangu" for r in report["rows"]), 1)
        self.assertEqual(lot["historical:sao_paulo_rio_grande"]["source_entry_1982"],
                         {"entry_phase": 2, "entry_group": "M", "entry_route": "current_taca_de_prata_to_second_phase"})
        self.assertEqual(lot["historical:inter_limeira"]["source_city"], "Limeira")
        self.assertEqual(lot["historical:operario_campo_grande"]["source_uf"], "MS")
        for label, field, value in (("São Paulo-RS", "entry_phase", 1),
                                    ("São Paulo-RS", "entry_group", "E"),
                                    ("Internacional-SP", "entry_group", "H"),
                                    ("Desportiva", "entry_route", "current_taca_de_prata_to_second_phase")):
            reports = deepcopy(self.reports)
            edition = next(r for r in reports if r["year"] == 1982)
            next(r for r in edition["participants"] if r["group_match_label"] == label)[field] = value
            with self.assertRaisesRegex(ValueError, "ingresso"):
                build_overlay(reports, self.archives, self.catalog)


    def test_rejects_fabricated_coordinates_and_approval(self):
        for field, value in (("source_location", "Recife-RN"), ("approved", True), ("club_id", "sport")):
            with self.subTest(field=field):
                reports = deepcopy(self.reports)
                row = next(r for r in reports[0]["participants"] if r.get("match_name") == "Náutico")
                row[field] = value
                with self.assertRaises(ValueError):
                    build_overlay(reports, self.archives, self.catalog)
        reports = deepcopy(self.reports)
        reports[0]["archived_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "arquivo"):
            build_overlay(reports, self.archives, self.catalog)

    def test_additions_preserve_homonyms_and_limited_location(self):
        r = build_review()
        proposals = {(p["year"], p["club_id_candidate"]): p for p in r["proposals"]}
        self.assertEqual([proposals[(1979, f"historical:america_{suffix}")]["source_uf"]
                          for suffix in ("gb", "mg", "rn")], ["RJ", "MG", "RN"])
        criciuma = proposals[(1986, "historical:criciuma")]
        self.assertEqual(criciuma["source_location"], "SC")
        self.assertIsNone(criciuma["source_city"])
        reports = deepcopy(self.reports)
        row = next(x for x in reports[-1]["participants"] if x.get("match_name") == "Criciúma")
        row["source_parallel_group"] = "G"
        with self.assertRaisesRegex(ValueError, "ingresso"):
            build_overlay(reports, self.archives, self.catalog)
        reports = deepcopy(self.reports)
        row = next(x for x in reports[0]["participants"] if x.get("match_name") == "Nacional")
        row["source_location"] = "Manaus-PA"
        with self.assertRaisesRegex(ValueError, "coordenada"):
            build_overlay(reports, self.archives, self.catalog)

    def test_operario_varzea_grande_does_not_absorb_homonyms(self):
        review = build_review()
        row = next(p for p in review["proposals"] if p["club_id_candidate"] == "historical:operario_varzea_grande")
        self.assertEqual((row["year"], row["source_location"], row["source_label"]),
                         (1979, "Várzea Grande-MT", "Operário-MT"))
        reports = deepcopy(self.reports)
        impostor = next(p for p in reports[0]["participants"] if p.get("source_table_name") == "Operário-MS")
        impostor["source_location"], impostor["source_uf"] = "Várzea Grande-MT", "MT"
        with self.assertRaisesRegex(ValueError, "coordenada"):
            build_overlay(reports, self.archives, self.catalog)
        candidates = {p["source_name"]: p for p in review["proposals"] if p["year"] == 1979}
        for literal, suffix, label in (
            ("EC Comerical", "comercial_campo_grande", "Comercial-MS"),
            ("Operário FC", "operario_campo_grande", "Operário-MS"),
        ):
            p = candidates[literal]
            self.assertEqual((p["club_id_candidate"], p["source_location"], p["source_uf"], p["source_label"],
                              p["approved"], p["club_id"]),
                             (f"historical:{suffix}", "Campo Grande-MS", "MS", label, False, None))
        paulista = candidates["Comercial FC"]
        self.assertEqual((paulista["club_id_candidate"], paulista["source_location"], paulista["source_label"]),
                         ("historical:comercial_ribeirao_preto", "Ribeirão Preto-SP", "Comercial-SP"))
        self.assertIsNone(paulista["club_id"])
        tampered = deepcopy(self.reports)
        row = next(r for r in tampered[0]["participants"] if r.get("source_table_name") == "Comercial-SP")
        row["source_location"] = "Campo Grande-MS"
        with self.assertRaisesRegex(ValueError, "coordenada"):
            build_overlay(tampered, self.archives, self.catalog)
        self.assertEqual(candidates["Operário FEC"]["club_id_candidate"], "historical:operario_ponta_grossa")

    def test_preserves_two_xv_clubs_and_two_campos_clubs(self):
        rows = {p["club_id_candidate"]: p for p in build_review()["proposals"] if p["year"] == 1979}
        expected = {"xv_piracicaba": ("Piracicaba-SP", "XV de Novembro/P"),
                    "xv_jau": ("Jaú-SP", "XV de Novembro/J"),
                    "goytacaz": ("Campos-RJ", "Goytacaz"),
                    "americano_campos": ("Campos-RJ", "Americano")}
        for key, coord in expected.items():
            row = rows[f"historical:{key}"]
            self.assertEqual((row["source_location"], row["source_label"]), coord)
            self.assertIsNone(row["club_id"])
            self.assertIs(row["approved"], False)
        reports = deepcopy(self.reports)
        jau = next(r for r in reports[0]["participants"] if r.get("source_table_name") == "XV de Novembro/J")
        jau["source_location"] = "Piracicaba-SP"
        with self.assertRaisesRegex(ValueError, "coordenada"):
            build_overlay(reports, self.archives, self.catalog)

    def test_1979_botafogo_only_matches_joao_pessoa(self):
        r = build_review()
        botafogo = next(p for p in r["proposals"] if p["club_id_candidate"] == "historical:botafogo_pb")
        self.assertEqual((botafogo["year"], botafogo["source_location"], botafogo["source_uf"]),
                         (1979, "João Pessoa-PB", "PB"))
        self.assertIsNone(botafogo["club_id"])
        reports = deepcopy(self.reports)
        row = next(p for p in reports[0]["participants"] if p.get("source_table_name") == "Botafogo-PB")
        row["source_location"], row["source_uf"] = "Rio de Janeiro-RJ", "RJ"
        with self.assertRaisesRegex(ValueError, "coordenada"):
            build_overlay(reports, self.archives, self.catalog)

    def test_operario_from_parana_remains_distinct_from_ms_and_mt(self):
        rows = {p["club_id_candidate"]: p for p in build_review()["proposals"] if p["year"] == 1979}
        for slug, city in (("operario_ponta_grossa", "Ponta Grossa-PR"),
                           ("operario_campo_grande", "Campo Grande-MS"),
                           ("operario_varzea_grande", "Várzea Grande-MT")):
            self.assertEqual(rows[f"historical:{slug}"]["source_location"], city)
        reports = deepcopy(self.reports)
        row = next(p for p in reports[0]["participants"] if p.get("source_table_name") == "Operário-PR")
        row["source_location"], row["source_uf"] = "Campo Grande-MS", "MS"
        with self.assertRaisesRegex(ValueError, "coordenada"):
            build_overlay(reports, self.archives, self.catalog)

    def test_colorado_predecessor_and_three_manaus_clubs_remain_distinct(self):
        rows = {p["club_id_candidate"]: p for p in build_review()["proposals"] if p["year"] == 1979}
        self.assertEqual(rows["historical:colorado_curitiba"]["source_name"], "Colorado EC")
        self.assertNotIn("historical:parana_clube", rows)
        self.assertEqual({rows[f"historical:{slug}"]["source_label"]
                          for slug in ("nacional_am", "fast_am", "rio_negro_am")},
                         {"Nacional", "Fast", "Rio Negro"})
        self.assertTrue(all(rows[f"historical:{slug}"]["source_location"] == "Manaus-AM"
                            for slug in ("nacional_am", "fast_am", "rio_negro_am")))

    def test_two_1979_conflicts_preserve_original_coordinates_and_check_group(self):
        rows = {p["club_id_candidate"]: p for p in build_review()["proposals"] if p["year"] == 1979}
        self.assertEqual(rows["historical:itabuna_ec"]["source_name"], "Itabuna AC")
        self.assertEqual(rows["historical:rio_branco_es"]["source_location"], "Cariacica-ES")
        self.assertNotIn("historical:grapiuna", rows)
        for label in ("Itabuna", "Rio Branco"):
            with self.subTest(label=label):
                reports = deepcopy(self.reports)
                row = next(r for r in reports[0]["participants"] if r.get("source_table_name") == label)
                row["entry_group"] = "X"
                with self.assertRaisesRegex(ValueError, "Grupo"):
                    build_overlay(reports, self.archives, self.catalog)

    def test_anapolina_matches_three_exact_coordinates(self):
        r = build_review()
        matches = [p for p in r["proposals"] if p["club_id_candidate"] == "historical:anapolina"]
        self.assertEqual([(p["year"], p["source_location"], p["source_city"], p["source_uf"])
                          for p in matches], [(1979, "Anápolis-GO", None, "GO"),
                                               (1982, None, "Anápolis", "GO"),
                                               (1984, None, "Anápolis", "GO")])
        self.assertTrue(all(p["approved"] is False and p["club_id"] is None for p in matches))
        reports = deepcopy(self.reports)
        report = next(r for r in reports if r["year"] == 1982)
        row = next(p for p in report["participants"] if p.get("source_name") == "Associação Atlética ANAPOLINA")
        row["source_city"] = "Goiânia"
        with self.assertRaisesRegex(ValueError, "coordenada"):
            build_overlay(reports, self.archives, self.catalog)

    def test_public_snapshot_unchanged(self):
        s = dict(commit_sha="a" * 40, generated_at="2026-12-05T12:00:00Z")
        before = build_public_data(**s)
        build_review()
        self.assertEqual(build_public_data(**s), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertIs(before["ranking.json"]["publication_authorized"], False)
        self.assertEqual(before["ranking.json"]["ranking"], [])
