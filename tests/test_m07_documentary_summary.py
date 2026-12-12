from copy import deepcopy
from dataclasses import replace
import unittest

from igfb_agent.m07_documentary_summary import (build_summary, summarize_copa, summarize_copa_with_acceptance,
                                               summarize_finals, summarize_history, reconcile_runner_ups, reconcile_libertadores)
from igfb_agent.public_export import build_public_data
from igfb_agent.scoring import Result
from igfb_agent.serie_a_historical_identity_1977_1978 import build_review as overlay_77
from igfb_agent.serie_a_participation_1977_1978 import build_review as history_77
from igfb_agent.libertadores_final_review import build_review as lib_review
from igfb_agent.copa_do_brasil_final_review import build_review as copa_catalog
from igfb_agent.copa_do_brasil_historical_final_review import build_review as copa_historical


class M07DocumentarySummaryTest(unittest.TestCase):
    def test_vice_reconciliation_rejects_wrong_club_and_unapproved_result(self):
        review = {"rows": [{"year": 1987, "club_id": None}, {"year": 2019, "club_id": "santos"}],
                  "confirmed_for_review": 1, "approved_results": 0, "ranking_authorized": False}
        result = Result("santos", 2019, "brasileirao", "runner_up", "source", True, "brasileirao:2019")
        self.assertEqual(reconcile_runner_ups(review, [result]), 1)
        for invalid in (replace(result, club="flamengo"), replace(result, approved=False),
                        replace(result, competition="libertadores")):
            with self.assertRaises(ValueError):
                reconcile_runner_ups(review, [invalid])

    def test_libertadores_reconciliation_rejects_duplicate_or_wrong_outcome(self):
        row = {"year": 2021, "edition_id": "libertadores:2021", "club_id": "palmeiras",
               "outcome_claim": "champion", "approved": False}
        report = {"competition": "libertadores", "editions": [{"year": 2021}],
                  "candidates": [row], "approved_results": 0, "ranking_authorized": False}
        result = Result("palmeiras", 2021, "libertadores", "champion", "source", True, "libertadores:2021")
        self.assertEqual(reconcile_libertadores([report], [result])["accepted_internal_results"], 1)
        for invalid in ([result, result], [replace(result, outcome="runner_up")]):
            with self.assertRaises(ValueError):
                reconcile_libertadores([report], invalid)

    def test_counts_are_reconciled_without_publication(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        summary = build_summary()
        h = summary["historical_participations"]
        self.assertEqual(h["years"], list(range(1971, 1987)) + list(range(1988, 2000)) + [2001, 2002])
        self.assertEqual((h["candidates"], h["canonical_links"], h["identity_proposals"], h["unresolved"]),
                         (1097, 580, 517, 0))
        self.assertEqual([h["by_year"][y]["unresolved"] for y in (1982, 1993, 1995)], [0, 0, 0])
        self.assertEqual(h["by_year"][1980], {"candidates": 44, "canonical_links": 20,
                                             "identity_proposals": 24, "unresolved": 0})
        self.assertEqual(h["by_year"][1985], {"candidates": 44, "canonical_links": 19,
                                             "identity_proposals": 25, "unresolved": 0})
        self.assertEqual(h["by_year"][1986], {"candidates": 48, "canonical_links": 22,
                                             "identity_proposals": 26, "unresolved": 0})
        self.assertEqual(h["by_year"][1975], {"candidates": 42, "canonical_links": 21,
                                             "identity_proposals": 21, "unresolved": 0})
        self.assertEqual(h["by_year"][1976], {"candidates": 54, "canonical_links": 21,
                                             "identity_proposals": 33, "unresolved": 0})
        self.assertEqual([h["by_year"][year]["unresolved"] for year in (1988, 1989, 1990)], [0, 0, 0])
        self.assertEqual(h["by_year"][1979], {"candidates": 94, "canonical_links": 18,
                                             "identity_proposals": 76, "unresolved": 0})
        self.assertEqual(h["by_year"][1991]["canonical_links"], 18)
        self.assertEqual(h["by_year"][1992]["unresolved"], 0)
        self.assertEqual([h["by_year"][y]["candidates"] for y in (1993, 1994, 1995, 1996)], [32, 24, 24, 24])
        self.assertEqual([h["by_year"][y]["candidates"] for y in (1997, 1998, 1999)], [26, 24, 22])
        self.assertEqual(h["candidates"], h["canonical_links"] + h["identity_proposals"] + h["unresolved"])
        self.assertEqual(summary["separate_1987_module_context"], {
            "verde": {"played_clubs": 16, "first_stage_matches": 64},
            "amarelo": {"played_clubs": 15, "first_stage_matches": 56},
        })
        self.assertEqual([h["by_year"][y]["unresolved"] for y in (1997, 1998, 1999)], [0, 0, 0])
        self.assertEqual([h["by_year"][y]["candidates"] for y in (2001, 2002)], [28, 26])
        self.assertEqual([h["by_year"][y]["identity_proposals"] for y in (2001, 2002)], [7, 6])
        self.assertEqual([h["by_year"][y]["unresolved"] for y in (2001, 2002)], [0, 0])
        self.assertEqual(summary["separate_2000_module_context"], {
            "blue_clubs": 25, "blue_matches": 300, "round_of_16_clubs": 16,
            "round_of_16_origins": {"azul": 12, "amarelo": 3, "verde_branco": 1},
            "distinct_clubs_in_both_scopes": 29,
        })
        self.assertEqual(summary["modern_participation_links"], 470)
        self.assertEqual(summary["serie_a_runners_up_reviewed"], 54)
        self.assertEqual(summary["serie_a_runners_up_accepted_internal"], 54)
        self.assertEqual(summary["transitions"], {"observed": 90, "primary_rule_verified": 86,
                         "primary_rule_unverified": 4, "rule_years_pending": [2007],
                         "primary_next_tier_presence": 90, "secondary_only_next_tier_presence": 0,
                         "rule_corroborated_only_by_next_tier_regulation": 4})
        self.assertEqual((summary["copa_do_brasil"]["finals_documented"],
                          summary["copa_do_brasil"]["candidate_claims"]), (37, 62))
        self.assertEqual(summary["copa_do_brasil"]["years"], list(range(1989, 2026)))
        self.assertEqual(summary["copa_do_brasil"]["finals_with_catalog_ids"], 31)
        self.assertEqual(summary["copa_do_brasil"]["isolated_identity_result_proposals"], 6)
        self.assertEqual(summary["copa_do_brasil"]["validated_internal_finals"], 37)
        self.assertEqual(summary["copa_do_brasil"]["validated_internal_results"], 74)
        self.assertEqual(summary["copa_do_brasil"]["finals_with_internal_identity"], 6)
        self.assertIs(summary["copa_do_brasil"]["ranking_authorized"], False)
        self.assertEqual((summary["libertadores"]["finals_documented"],
                          summary["libertadores"]["candidate_claims"]), (55, 41))
        self.assertEqual(summary["libertadores"]["years"], list(range(1971, 2026)))
        self.assertEqual(summary["libertadores"]["accepted_internal_results"], 41)
        self.assertEqual(summary["libertadores"]["accepted_internal_outcomes"],
                         {"champion": 23, "runner_up": 18})
        self.assertEqual(summary["public_baseline"], {"approved_results": 54, "datasets": 10,
                         "ranking_authorized": False, "ranked_entries": 0})
        self.assertEqual(build_public_data(**options), before)

    def test_recent_placements_preserve_order_and_do_not_authorize_results(self):
        batch = build_summary()["crosschecked_placements"]
        self.assertEqual(batch["positions_documented"], 12)
        self.assertEqual(batch["approved_results"], 0)
        self.assertIs(batch["ranking_authorized"], False)
        self.assertEqual(
            [(row["edition_id"], row["third_club_id"], row["fourth_club_id"]) for row in batch["editions"]],
            [("brasileirao:2020", "atletico_mg", "sao_paulo"),
             ("brasileirao:2021", "palmeiras", "fortaleza"),
             ("brasileirao:2022", "fluminense", "corinthians"),
             ("brasileirao:2023", "atletico_mg", "flamengo"),
             ("brasileirao:2024", "flamengo", "fortaleza"),
             ("brasileirao:2025", "cruzeiro", "mirassol")],
        )

    def test_rejects_duplicate_editions_or_overlay_and_promoted_candidates(self):
        base, overlay = history_77(), overlay_77()
        with self.assertRaisesRegex(ValueError, "duplicada"):
            summarize_history([base, base], [overlay])
        with self.assertRaisesRegex(ValueError, "sobrepostas"):
            summarize_history([base], [overlay, overlay])
        tampered = deepcopy(overlay)
        next(r for r in tampered["rows"] if r["club_id_candidate"] is not None)["approved"] = True
        with self.assertRaisesRegex(ValueError, "não homologação"):
            summarize_history([base], [tampered])
        lib = lib_review()
        with self.assertRaisesRegex(ValueError, "duplicada"):
            summarize_finals([lib, lib], "libertadores")

    def test_copa_historical_proposals_cannot_reuse_an_edition_or_be_promoted(self):
        catalog, historical = copa_catalog(), copa_historical()
        duplicate = deepcopy(historical)
        duplicate["editions"][0]["year"] = catalog["editions"][0]["year"]
        with self.assertRaisesRegex(ValueError, "duplicada"):
            summarize_copa(catalog, duplicate)
        promoted = deepcopy(historical)
        promoted["proposals"][0]["club_id"] = "goias"
        with self.assertRaisesRegex(ValueError, "vínculo de produção"):
            summarize_copa(catalog, promoted)


    def test_copa_rejects_lost_outcome_and_published_ranking(self):
        catalog, historical = copa_catalog(), copa_historical()
        good = {"validated_internal_finals": 37, "validated_internal_results": 74,
                "finals_with_catalog_ids": 31, "finals_with_internal_identity": 6,
                "ranking_authorized": False}
        for modification in ({"validated_internal_results": 73}, {"ranking_authorized": True},
                             {"finals_with_internal_identity": 5}):
            with self.subTest(modification=modification), self.assertRaisesRegex(ValueError, "não reconcilia"):
                summarize_copa_with_acceptance(catalog, historical, {**good, **modification})
