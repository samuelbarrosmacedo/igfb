import json
import unittest
from collections import Counter

from igfb_agent.serie_a_descent_pilot import build_descent_pilot
from igfb_agent.serie_a_identity_review import build_identity_review
from igfb_agent.serie_a_standings_review import ROOT, build_review


class Presence2016TransitionTest(unittest.TestCase):
    def test_annex_archive_and_transition_are_consistent_without_scoring(self):
        root = ROOT / "docs/evidence"
        d = json.loads((root / "serie-a-2016-presencas-e-transicao-2017.json").read_text())
        self.assertEqual(d["approved_results"], 0)
        self.assertIs(d["ranking_authorized"], False)
        self.assertIs(d["index_eligibility_decided"], False)
        a16 = d["2016_serie_a_presence"]
        table = next(x for x in build_review()["tables"] if x["year"] == 2016)
        for k in ("edition_id", "evidence_id", "source_url", "sha256"):
            self.assertEqual(a16[k], table[k])
        identities = {r["position"]:r for r in build_identity_review()["rows"] if r["year"] == 2016}
        expected = {identities[r["position"]]["club_id_candidate"]:r["played"] for r in table["rows"]}
        observed = {r["club_id"]:r["played_in_archived_table"] for r in a16["club_editions"]}
        self.assertEqual(len(a16["club_editions"]), 20)
        self.assertEqual(observed, expected)
        self.assertEqual(Counter(observed.values()), {37:2, 38:18})
        self.assertEqual({c for c,g in observed.items() if g==37}, set(d["round_38_exception"]["club_ids"]))
        self.assertIs(d["round_38_exception"]["played_on_field"], False)
        self.assertIs(d["round_38_exception"]["on_field_score"], None)
        self.assertEqual({r["uf"]:r["club_id"] for r in a16["club_editions"] if r["source_label"]=="Atlético"},
                         {"MG":"atletico_mg", "PR":"athletico_pr"})
        latest_2015 = next(x for x in build_review()["tables"] if x["year"] == 2015)
        self.assertIn("Ponte Preta", {r["source_club"] for r in latest_2015["rows"]})
        origins = d["origin_cross_check"]
        printed_b = {r["club_id"] for r in a16["club_editions"] if r["prior_division_as_printed_in_annex"] == "B"}
        confirmed_b = set(origins["promoted_from_b_confirmed_by_cbf"])
        self.assertEqual(printed_b - confirmed_b, {"ponte_preta"})
        self.assertEqual(confirmed_b - printed_b, {"america_mg"})
        a17 = json.loads((root / "serie-a-2017-presencas-e-transicao-2018.json").read_text())
        for name in ("a2017", "b2017"):
            self.assertEqual(d["sources"][name], a17["sources"][name])
        next_clubs = a17["2017_serie_a_presence"]["club_editions"]
        promotions = d["b2016_promoted"]
        self.assertEqual([r["points"] for r in promotions], [76, 66, 65, 63])
        self.assertEqual([r["position"] for r in promotions], [1, 2, 3, 4])
        self.assertEqual({r["club_id"] for r in promotions}, {r["club_id"] for r in next_clubs if r["prior_division"]=="B"})
        self.assertEqual({r["club_id"] for r in promotions}, {r["club_id"] for r in next_clubs} - set(observed))
        descents = set(d["b2017_from_a2016"]["annex_a_ids"])
        self.assertEqual(descents, set(observed) - {r["club_id"] for r in next_clubs})
        pilot = next(x for x in build_descent_pilot()["editions"] if x["year"] == 2016)
        self.assertEqual(descents, {r["club_id_candidate"] for r in pilot["rows"]})
        self.assertEqual({r["club_id_candidate"] for r in identities.values() if r["status"]=="proposed_identity_candidate"},
                         set(d["identity_scope"]["documentary_edition_only"]))
        self.assertIs(d["identity_scope"]["resolver_policy_changed"], False)
        self.assertEqual(d["santa_cruz_points"], {
            "archived_table":31, "later_stjd_points_reported_by_press":28, "primary_decision_verified":False
        })
