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

    def test_corroborates_four_editions_without_approval(self):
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
            self.assertEqual(e["regulation"]["article"], 8)
            self.assertEqual(e["next_serie_b_year"], e["year"] + 1)
            self.assertNotEqual(e["serie_a_cbf_table_url"], e["next_serie_b_cbf_table_url"])
            self.assertEqual(e["administrative_sanctions_review"], "out_of_scope_not_determined")
            self.assertTrue(all(r["approved"] is False for r in e["rows"]))
        self.assertEqual(
            [e["year"] for e in result["editions"] if e["cbf_direct_descent_report_url"]], [2025]
        )
        for e in result["editions"][:2]:
            self.assertIn(f"regulamento-campeonato-brasileiro-{e['year']}.pdf#page=6",
                          e["regulation"]["document_url"])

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
