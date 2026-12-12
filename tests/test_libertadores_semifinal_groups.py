from unittest import TestCase

from igfb_agent.libertadores_semifinal_groups import (
    ARCHIVE, ROOT, TABLES, _replay, build_semifinal_group_review, validate_1987,
)


class LibertadoresSemifinalGroupsTest(TestCase):
    def test_replays_exact_1987_scope_and_distinguishes_tiebreaks(self):
        report = build_semifinal_group_review()
        self.assertEqual((report["groups_documented"], report["groups_expected"],
                          report["matches_documented"]), (34, 34, 203))
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)
        one, two = report["editions"][-1]["groups"]
        self.assertEqual([one["qualification"], two["qualification"]], ["goal_difference", "points"])
        self.assertEqual([x["club"]["country"] for x in one["standings"]], ["CO", "CL", "EC"])
        self.assertEqual([x["points"] for x in one["standings"]], [6, 6, 0])
        self.assertEqual([x["gf"] - x["ga"] for x in one["standings"]], [6, 5, -11])
        self.assertEqual([x["points"] for x in two["standings"]], [5, 4, 3])
        self.assertEqual([x["qualifier"]["name"] for x in (one, two)], ["América de Cali", "Peñarol"])

    def test_1986_playoff_is_not_a_seventh_group_game(self):
        report = build_semifinal_group_review()
        self.assertEqual([e["year"] for e in report["editions"]], list(range(1971, 1988)))
        self.assertEqual(report["playoffs_documented"], 4)
        group = report["editions"][-2]["groups"][0]
        self.assertEqual(len(group["matches"]), 6)
        self.assertEqual([x["points"] for x in group["standings"]], [5, 5, 2])
        self.assertEqual(group["playoff"]["score_after_extra_time"], [0, 0])
        self.assertEqual(group["playoff"]["qualifier"]["name"], "River Plate")

    def test_rejects_changed_archive_wrong_finalists_and_incomplete_games(self):
        raw = (ROOT / ARCHIVE).read_bytes()
        with self.assertRaisesRegex(ValueError, "RSSSF"):
            validate_1987(raw + b".", [])
        with self.assertRaisesRegex(ValueError, "final documental"):
            validate_1987(raw, [{"country": "CL", "name": "Cobreloa"}])
        with self.assertRaisesRegex(ValueError, "incompleto"):
            _replay("1 Sep: Cobreloa - Barcelona 3-0", TABLES[0], "points")
        with self.assertRaisesRegex(ValueError, "duplicada"):
            _replay("1 Sep: Cobreloa - Barcelona 3-0\n2 Sep: Cobreloa - Barcelona 3-0",
                    TABLES[0], "goal_difference")

    def test_1984_unplayed_game_and_extra_match_remain_distinct(self):
        one, two = build_semifinal_group_review()["editions"][-4]["groups"]
        self.assertEqual(len(one["matches"]), 5)
        self.assertEqual(one["unplayed"]["home"]["name"], "Universidad Católica")
        self.assertEqual(one["unplayed"]["away"]["name"], "Nacional")
        self.assertEqual([r["played"] for r in one["standings"]], [4, 3, 3])
        self.assertEqual(len(two["matches"]), 6)
        self.assertEqual(two["playoff"]["score"], [0, 0])
        self.assertNotIn("score_after_extra_time", two["playoff"])
        self.assertEqual(two["qualifier"], {"country": "BR", "club_id": "gremio"})

    def test_an_unrecognized_unplayed_fixture_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "sem documentação"):
            _replay("  Cobreloa - Barcelona n/p", TABLES[0], "goal_difference")

    def test_1979_group_winner_is_decided_by_playoff_not_goal_difference(self):
        group = build_semifinal_group_review()["editions"][-9]["groups"][0]
        self.assertEqual(len(group["matches"]), 6)
        self.assertEqual(group["qualification"], "won_playoff")
        self.assertEqual([x["points"] for x in group["standings"]], [5, 5, 2])
        self.assertEqual(group["playoff"]["score_after_extra_time"], [1, 0])
        self.assertEqual(group["qualifier"]["name"], "Boca Juniors")

    def test_1980_annotated_venue_does_not_omit_matches(self):
        group = build_semifinal_group_review()["editions"][-8]["groups"][1]
        self.assertEqual(len(group["matches"]), 6)
        self.assertEqual([x["points"] for x in group["standings"]], [7, 5, 0])
        self.assertEqual(group["qualifier"]["name"], "Nacional")

    def test_1976_playoff_does_not_infer_extra_time(self):
        group = build_semifinal_group_review()["editions"][-12]["groups"][1]
        self.assertEqual(len(group["matches"]), 6)
        self.assertEqual(group["qualification"], "won_playoff")
        self.assertEqual(group["playoff"]["score"], [1, 0])
        self.assertNotIn("score_after_extra_time", group["playoff"])
        self.assertEqual(group["qualifier"]["name"], "River Plate")

    def test_1977_portuguesa_is_the_venezuelan_club(self):
        group = build_semifinal_group_review()["editions"][-11]["groups"][1]
        self.assertIn({"country": "VE", "name": "Portuguesa FC (Acarigua)"},
                      [x["club"] for x in group["standings"]])

    def test_1972_retains_administrative_result_with_its_status(self):
        report = build_semifinal_group_review()
        self.assertEqual(report["interrupted_scores_upheld"], 1)
        one, two = report["editions"][1]["groups"]
        self.assertEqual([x["points"] for x in one["standings"]], [4, 4, 4])
        self.assertEqual(one["qualifier"]["name"], "Universitario")
        affected = [g for g in two["matches"] if "status" in g]
        self.assertEqual(len(affected), 1)
        self.assertEqual(affected[0]["status"], "interrupted_score_upheld")
        self.assertEqual(affected[0]["score"], [1, 0])
        self.assertEqual([x["points"] for x in two["standings"]], [5, 4, 3])

    def test_1975_goal_difference_does_not_create_playoff(self):
        group = build_semifinal_group_review()["editions"][4]["groups"][1]
        self.assertEqual([x["points"] for x in group["standings"]], [4, 4, 4])
        self.assertEqual(group["qualification"], "goal_difference")
        self.assertEqual(group["qualifier"]["name"], "Independiente")
        self.assertNotIn("playoff", group)
