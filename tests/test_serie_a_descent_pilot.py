"""O piloto é independente e não cria homologações."""
import unittest
from copy import deepcopy

from igfb_agent.serie_a_descent_pilot import build_descent_pilot, reconcile
from igfb_agent.serie_a_identity_review import build_identity_review
from igfb_agent.serie_a_standings_review import build_review


class DescentPilotTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = build_review()["tables"]
        cls.identities = build_identity_review()["rows"]

    def test_corroborates_whole_points_era_without_approval(self):
        result = build_descent_pilot()
        self.assertEqual(result, reconcile(self.tables, self.identities))
        self.assertEqual(result["approved_results"], 0)
        self.assertIs(result["ranking_authorized"], False)
        summaries = {
            e["year"]: [(r["club_id_candidate"], r["serie_a_position"], r["serie_a_points"],
                         r["next_serie_b_observed_position"]) for r in e["rows"]]
            for e in result["editions"]
        }
        self.assertEqual(summaries, {
            2003: [("fortaleza", 23, 49, None), ("bahia", 24, 46, None)],
            2004: [("criciuma", 21, 50, None), ("guarani", 22, 49, None),
                   ("vitoria", 23, 48, None), ("gremio", 24, 39, None)],
            2005: [("coritiba", 19, 49, None), ("atletico_mg", 20, 47, None),
                   ("paysandu", 21, 41, None), ("brasiliense", 22, 41, None)],
            2006: [("ponte_preta", 17, 39, None), ("fortaleza", 18, 38, None),
                   ("sao_caetano", 19, 36, None), ("santa_cruz", 20, 28, None)],
            2007: [("corinthians", 17, 44, None), ("juventude", 18, 41, None),
                   ("parana", 19, 41, None), ("america_rn", 20, 17, None)],
            2008: [("figueirense", 17, 44, None), ("vasco", 18, 40, None),
                   ("portuguesa", 19, 38, None), ("ipatinga", 20, 35, None)],
            2009: [("coritiba", 17, 45, None), ("santo_andre", 18, 41, None),
                   ("nautico", 19, 38, None), ("sport", 20, 31, None)],
            2010: [("vitoria", 17, 42, None), ("guarani", 18, 37, None),
                   ("goias", 19, 33, None), ("gremio_barueri", 20, 28, None)],
            2011: [("athletico_pr", 17, 41, None), ("ceara", 18, 39, None),
                   ("america_mg", 19, 37, None), ("avai", 20, 31, None)],
            2012: [("sport", 17, 41, None), ("palmeiras", 18, 34, None),
                   ("atletico_go", 19, 30, None), ("figueirense", 20, 30, None)],
            2013: [("portuguesa", 17, 44, None), ("vasco", 18, 44, None),
                   ("ponte_preta", 19, 37, None), ("nautico", 20, 20, None)],
            2014: [("vitoria", 17, 38, None), ("bahia", 18, 37, None),
                   ("botafogo", 19, 34, None), ("criciuma", 20, 32, None)],
            2015: [("avai", 17, 42, None), ("vasco", 18, 41, None),
                   ("goias", 19, 38, None), ("joinville", 20, 31, None)],
            2016: [("internacional", 17, 43, None), ("figueirense", 18, 37, None),
                   ("santa_cruz", 19, 31, None), ("america_mg", 20, 28, None)],
            2017: [("coritiba", 17, 43, None), ("avai", 18, 43, None),
                   ("ponte_preta", 19, 39, None), ("atletico_go", 20, 36, None)],
            2018: [("sport", 17, 42, None), ("america_mg", 18, 40, None),
                   ("vitoria", 19, 37, None), ("parana", 20, 23, None)],
            2019: [("cruzeiro", 17, 36, 11), ("csa", 18, 32, 5),
                   ("chapecoense", 19, 32, 1), ("avai", 20, 20, 9)],
            2020: [("vasco", 17, 41, 10), ("goias", 18, 37, 2),
                   ("coritiba", 19, 31, 3), ("botafogo", 20, 27, 1)],
            2021: [("gremio", 17, 43, 2), ("bahia", 18, 43, 3),
                   ("sport", 19, 38, 7), ("chapecoense", 20, 15, 14)],
            2022: [("ceara", 17, 37, 11), ("atletico_go", 18, 36, 4),
                   ("avai", 19, 35, 13), ("juventude", 20, 22, 2)],
            2023: [("santos", 17, 43, 1), ("goias", 18, 38, 6),
                   ("coritiba", 19, 30, 12), ("america_mg", 20, 24, 8)],
            2024: [("athletico_pr", 17, 42, 2), ("criciuma", 18, 38, 5),
                   ("atletico_go", 19, 30, 11), ("cuiaba", 20, 30, 10)],
            2025: [("ceara", 17, 43, 16), ("fortaleza", 18, 43, 4),
                   ("juventude", 19, 35, 2), ("sport", 20, 17, 9)],
        })
        for e in result["editions"]:
            self.assertEqual(e["regulation"]["article"], {2003: 15, 2004: 18, 2005: 14, 2006: 14, 2007: None, 2008: 14, 2009: 14, 2010: 14, 2011: 12, 2012: 12, 2013: 12, 2014: 12, 2015: 12, 2016: 12, 2017: 13, 2018: 7}.get(e["year"], 8))
            self.assertEqual(e["next_serie_b_year"], e["year"] + 1)
            if e["year"] >= 2018:
                self.assertNotEqual(e["serie_a_cbf_table_url"], e["next_serie_b_cbf_table_url"])
            if e["year"] not in (2010, 2013, 2014, 2016, 2018):
                self.assertEqual(e["administrative_sanctions_review"], "out_of_scope_not_determined")
            self.assertTrue(all(r["approved"] is False for r in e["rows"]))
        self.assertEqual(
            [e["year"] for e in result["editions"] if e["cbf_direct_descent_report_url"]], [2015, 2025]
        )
        for e in [e for e in result["editions"] if e["year"] in (2022, 2023)]:
            self.assertIn(f"regulamento-campeonato-brasileiro-{e['year']}.pdf#page=6",
                          e["regulation"]["document_url"])

    def test_early_formats_preserve_two_four_four_and_keep_2005_context_separate(self):
        e2003, e2004, e2005 = reconcile(self.tables, self.identities)["editions"][:3]
        self.assertEqual([len(e["rows"]) for e in (e2003, e2004, e2005)], [2, 4, 4])
        for e in (e2003, e2004, e2005):
            self.assertTrue(all(r["next_serie_b_observed_position"] is None for r in e["rows"]))
        self.assertIs(e2003["regulation"]["primary_text_verified"], True)
        self.assertEqual(e2003["regulation"]["article"], 15)
        self.assertIn("20060512162114id_", e2003["regulation"]["document_url"])
        self.assertTrue(e2003["regulation"]["document_url"].endswith("#page=4"))
        self.assertIs(e2004["regulation"]["primary_text_verified"], True)
        self.assertEqual(e2004["regulation"]["article"], 18)
        self.assertIn("20060512162040id_", e2004["regulation"]["document_url"])
        self.assertTrue(e2004["regulation"]["document_url"].endswith("#page=5"))
        self.assertIs(e2005["regulation"]["primary_text_verified"], True)
        self.assertEqual(e2005["regulation"]["article"], 14)
        self.assertIn("20060512162126id_", e2005["regulation"]["document_url"])
        self.assertTrue(e2005["regulation"]["document_url"].endswith("#page=4"))
        self.assertEqual(e2003["regulation"]["article_number_in_secondary_transcription"], 15)
        self.assertIn("netvasco", e2003["regulation"]["secondary_rule_transcription_url"])
        bras = next(r for r in e2005["rows"] if r["club_id_candidate"] == "brasiliense")
        self.assertEqual(bras["next_serie_b_participation_source_kind"], "stjd_published_match_record")
        self.assertEqual(bras["next_serie_b_participation_evidence_url"],
                         "https://docs.trt10.jus.br/docs/pub/pub000000763.pdf#page=47")
        self.assertIsNone(bras["next_serie_b_observed_position"])
        self.assertIs(bras["approved"], False)
        self.assertEqual(e2005["reported_competition_level_observation"]["annulled_fixtures"], 11)
        self.assertIs(e2005["reported_competition_level_observation"]["descent_causality_established"], False)
        self.assertIsNone(e2005["reported_administrative_observation"])

    def test_early_formats_reject_changed_marks_and_missing_2004_normalization(self):
        for year, mutate in (
            (2003, lambda t: t["rows"][21].update(relegation_label=True)),
            (2004, lambda t: t.pop("normalization")),
            (2005, lambda t: t["rows"][-1].update(played=38)),
        ):
            with self.subTest(year=year):
                tables = deepcopy(self.tables)
                mutate(next(t for t in tables if t["year"] == year))
                with self.assertRaisesRegex(ValueError, str(year)):
                    reconcile(tables, self.identities)

    def test_2006_2007_cbf_nominal_presence_and_distinct_rule_evidence(self):
        e2006, e2007 = [e for e in reconcile(self.tables, self.identities)["editions"] if e["year"] in (2006, 2007)]
        self.assertEqual(e2006["regulation"]["article"], 14)
        self.assertIs(e2006["regulation"]["primary_text_verified"], True)
        self.assertIn("20060512162058id_", e2006["regulation"]["document_url"])
        self.assertTrue(e2006["regulation"]["document_url"].endswith("#page=5"))
        self.assertIsNone(e2007["regulation"]["article"])
        self.assertIs(e2007["regulation"]["primary_text_verified"], False)
        for e in (e2006, e2007):
            self.assertIsNone(e["next_serie_b_cbf_table_url"])
            for r in e["rows"]:
                self.assertEqual(r["next_serie_b_participation_source_kind"], "cbf_match_or_club_record")
                self.assertIsNone(r["next_serie_b_observed_position"])
                self.assertIn(str(e["year"] + 1), r["next_serie_b_participation_evidence_url"])
        self.assertEqual(e2006["regulation"]["article_number_in_secondary_transcription"], 14)
        self.assertIsNone(e2007["regulation"]["article_number_in_secondary_transcription"])

    def test_serie_b_2008_rule_and_names_do_not_promote_missing_serie_a_document(self):
        result = reconcile(self.tables, self.identities)
        e = next(x for x in result["editions"] if x["year"] == 2007)
        reg = e["regulation"]
        self.assertIs(reg["primary_text_verified"], False)
        self.assertIsNone(reg["document_url"])
        self.assertIn("www2.cbf.com.br", reg["unverified_cited_cbf_document_url"])
        cor = reg["next_tier_primary_corroboration"]
        self.assertIs(cor["not_the_original_serie_a_regulation"], True)
        self.assertIn("20090306071633id_", cor["document_url"])
        self.assertEqual(cor["entry_criterion"], {"article": 2, "clause": "b", "page": 1, "bottom_clubs": 4})
        self.assertEqual(cor["named_entries_article"], 3)
        self.assertEqual(cor["named_entries_by_page"], {"america_rn": 1, "corinthians": 2, "juventude": 2, "parana": 2})
        self.assertEqual(cor["named_entries_by_page"].keys(), {r["club_id_candidate"] for r in e["rows"]})
        self.assertTrue(all(r["approved"] is False for r in e["rows"]))

    def test_2008_and_2009_distinguish_presence_from_regulation_evidence(self):
        result = reconcile(self.tables, self.identities)
        e2008, e2009 = [e for e in result["editions"] if e["year"] in (2008, 2009)]
        self.assertEqual(result["candidates_with_primary_serie_b_presence"], 90)
        self.assertEqual(result["candidates_with_secondary_only_serie_b_presence"], 0)
        self.assertIs(e2008["regulation"]["primary_text_verified"], True)
        self.assertEqual(e2008["regulation"]["article"], 14)
        self.assertIn("20090206000607id_", e2008["regulation"]["document_url"])
        self.assertTrue(e2008["regulation"]["document_url"].endswith("#page=5"))
        self.assertIs(e2009["regulation"]["primary_text_verified"], True)
        self.assertEqual(e2009["regulation"]["article"], 14)
        self.assertIn("20090611172121id_", e2009["regulation"]["document_url"])
        self.assertTrue(e2009["regulation"]["document_url"].endswith("#page=5"))
        self.assertTrue(all(e["next_serie_b_cbf_table_url"] is None for e in (e2008, e2009)))
        self.assertEqual(e2008["regulation"]["article_number_in_secondary_transcription"], 14)
        self.assertIsNone(e2009["regulation"]["article_number_in_secondary_transcription"])
        link_ids = {"figueirense": 764885, "vasco": 764936, "portuguesa": 764902, "ipatinga": 764885}
        for row in e2008["rows"]:
            self.assertEqual(row["next_serie_b_participation_source_kind"], "cbf_match_or_club_record")
            self.assertIn(f"/{link_ids[row['club_id_candidate']]}?", row["next_serie_b_participation_evidence_url"])
            self.assertIsNone(row["next_serie_b_cbf_entry_indexed_unverified_url"])
            self.assertIsNone(row["next_serie_b_observed_position"])
        self.assertTrue(all(r["next_serie_b_participation_source_kind"] ==
                            "cbf_match_or_club_record" for r in e2009["rows"]))

    def test_2010_prudente_keeps_archive_points_and_only_observed_presence(self):
        result = reconcile(self.tables, self.identities)
        e2010, e2011 = [e for e in result["editions"] if e["year"] in (2010, 2011)]
        for e in (e2010, e2011):
            self.assertIs(e["regulation"]["primary_text_verified"], True)
            self.assertIsNone(e["next_serie_b_cbf_table_url"])
            self.assertTrue(all(r["next_serie_b_observed_position"] is None for r in e["rows"]))
        r = next(r for r in e2010["rows"] if r["club_id_candidate"] == "gremio_barueri")
        self.assertEqual((r["serie_a_position"], r["serie_a_points"]), (20, 28))
        self.assertIn("gremio-barueri", r["next_serie_b_participation_evidence_url"])
        report = e2010["reported_administrative_observation"]
        self.assertEqual(report["points_before_deduction_computed_as_3w_plus_d"], 31)
        self.assertIs(report["deduction_already_reflected_in_archive"], True)
        self.assertIs(report["descent_causality_established"], False)

    def test_2013_actual_divisions_are_not_counterfactual_sporting_results(self):
        result = reconcile(self.tables, self.identities)
        e2012, e2013 = [e for e in result["editions"] if e["year"] in (2012, 2013)]
        self.assertEqual(e2012["regulation"]["article"], 12)
        self.assertEqual(e2013["regulation"]["article"], 12)
        self.assertIs(e2013["regulation"]["primary_text_verified"], True)
        self.assertTrue(e2013["regulation"]["document_url"].endswith("1939216081.pdf#page=6"))
        self.assertEqual(result["observed_serie_b_cases_with_separate_administrative_review"], 1)
        self.assertNotIn("fluminense", {r["club_id_candidate"] for r in e2013["rows"]})
        portuguesa = next(r for r in e2013["rows"] if r["club_id_candidate"] == "portuguesa")
        self.assertEqual(portuguesa["status"], "observed_serie_b_administrative_review")
        self.assertEqual(portuguesa["serie_a_points"], 44)
        self.assertEqual(len([r for r in e2013["rows"] if r["status"] ==
                              "documentary_candidate"]), 3)
        dossier = e2013["separate_administrative_review"]
        self.assertIs(dossier["sporting_classification_authorized"], False)
        self.assertEqual(dossier["observed_2014_divisions"]["Fluminense"]["division"], "Série A")
        self.assertEqual(dossier["observed_2014_divisions"]["Portuguesa"]["division"], "Série B")

    def test_2014_primary_rule_is_verified_but_administrative_case_stays_separate(self):
        result = reconcile(self.tables, self.identities)
        e2014, e2015 = [e for e in result["editions"] if e["year"] in (2014, 2015)]
        self.assertEqual(result["candidates_with_verified_primary_rule_text"], 86)
        self.assertEqual(result["candidates_with_unverified_primary_rule_text"], 4)
        self.assertEqual(e2014["regulation"]["article"], 12)
        self.assertTrue(e2014["regulation"]["document_url"].endswith("48489904.pdf#page=6"))
        self.assertIs(e2014["regulation"]["primary_text_verified"], True)
        self.assertTrue(all(r["status"] == "documentary_candidate"
                            for r in e2014["rows"]))
        report = e2014["reported_administrative_observation"]
        self.assertIs(report["suspensive_effect_documented"], True)
        self.assertIs(report["descent_causality_established"], False)
        self.assertEqual(next(r for r in e2014["rows"] if r["club_id_candidate"] == "criciuma")["serie_a_points"], 32)
        self.assertEqual(e2015["regulation"]["article"], 12)
        self.assertIn("campeoes-e-rebaixados-do-brasileiro-em-2015", e2015["cbf_direct_descent_report_url"])

    def test_2018_retains_both_classifications_and_nominal_b_evidence(self):
        edition = next(e for e in reconcile(self.tables, self.identities)["editions"] if e["year"] == 2018)
        self.assertIsNone(edition["next_serie_b_cbf_table_url"])
        self.assertEqual(edition["administrative_sanctions_review"],
                         "reported_commission_decision_final_outcome_unverified")
        self.assertIs(edition["reported_administrative_observation"]["descent_causality_established"], False)
        self.assertEqual(
            {r["club_id_candidate"]: (r["serie_a_cbf_observed_position"], r["serie_a_cbf_observed_points"])
             for r in edition["rows"]},
            {"sport": (18, 39), "america_mg": (17, 40), "vitoria": (19, 37), "parana": (20, 23)},
        )
        for row in edition["rows"]:
            self.assertIsNone(row["next_serie_b_observed_position"])
            self.assertIn("/serie-b/2019/", row["next_serie_b_participation_evidence_url"])

    def test_2016_2017_preserve_nominal_evidence_without_inventing_cbf_positions(self):
        result = reconcile(self.tables, self.identities)
        for edition in [e for e in result["editions"] if e["year"] in (2016, 2017)]:
            self.assertIsNone(edition["serie_a_cbf_table_url"])
            self.assertIsNone(edition["next_serie_b_cbf_table_url"])
            for row in edition["rows"]:
                self.assertIsNone(row["serie_a_cbf_observed_position"])
                self.assertIsNone(row["serie_a_cbf_observed_points"])
                self.assertIsNone(row["next_serie_b_observed_position"])
                self.assertIn(f'/serie-b/{edition["year"] + 1}/', row["next_serie_b_participation_evidence_url"])
        reported = next(e for e in result["editions"] if e["year"] == 2016)["reported_administrative_observation"]
        self.assertEqual(reported["club_id_candidate"], "santa_cruz")
        self.assertEqual(reported["points_after_deduction_reported"], 28)
        self.assertIs(reported["descent_causality_established"], False)

    def test_2021_requires_normalized_cbf_source(self):
        result = reconcile(self.tables, self.identities)
        edition = next(e for e in result["editions"] if e["year"] == 2021)
        self.assertEqual(edition["candidate_source_evidence_id"], "cbf-a-final-2021")
        self.assertEqual(edition["candidate_source_kind"], "cbf_normalized_final_table")
        self.assertIsNone(edition["candidate_archive_evidence_id"])
        tables = deepcopy(self.tables)
        next(t for t in tables if t["year"] == 2021).update(
            source_kind="archived_rsssf", evidence_id="rsssf-a-2021"
        )
        with self.assertRaisesRegex(ValueError, "Fonte candidata inesperada em 2021"):
            reconcile(tables, self.identities)

    def test_large_table_position_alone_is_not_enough(self):
        tables = deepcopy(self.tables)
        table = next(t for t in tables if t["year"] == 2024)
        table["rows"][16]["points"] = 41
        with self.assertRaisesRegex(ValueError, "Divergência documental"):
            reconcile(tables, self.identities)
        self.assertEqual(self.tables[-2]["rows"][16]["points"], 42)

    def test_rejects_wrong_identity_or_approval(self):
        for changes in ({"club_id_candidate": "atletico_mg"}, {"approved": True},
                        {"source_evidence_id": "rsssf-a-2024"}):
            with self.subTest(changes=changes):
                identities = deepcopy(self.identities)
                row = next(r for r in identities if r["year"] == 2025 and r["position"] == 17)
                row.update(changes)
                with self.assertRaisesRegex(ValueError, "Divergência documental"):
                    reconcile(self.tables, identities)
