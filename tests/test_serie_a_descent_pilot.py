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

    def test_corroborates_eight_editions_without_approval(self):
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
            self.assertEqual(e["regulation"]["article"], 7 if e["year"] == 2018 else 8)
            self.assertEqual(e["next_serie_b_year"], e["year"] + 1)
            self.assertNotEqual(e["serie_a_cbf_table_url"], e["next_serie_b_cbf_table_url"])
            if e["year"] != 2018:
                self.assertEqual(e["administrative_sanctions_review"], "out_of_scope_not_determined")
            self.assertTrue(all(r["approved"] is False for r in e["rows"]))
        self.assertEqual(
            [e["year"] for e in result["editions"] if e["cbf_direct_descent_report_url"]], [2025]
        )
        for e in result["editions"][4:6]:
            self.assertIn(f"regulamento-campeonato-brasileiro-{e['year']}.pdf#page=6",
                          e["regulation"]["document_url"])

    def test_2018_retains_both_classifications_and_nominal_b_evidence(self):
        edition = reconcile(self.tables, self.identities)["editions"][0]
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
