import json
from pathlib import Path
import tempfile
import unittest

from igfb_agent.copa_do_brasil_final_review import (
    GREMIO_1997_AWAY_GOALS, INTER_1992_AWAY_GOALS, JUVENTUDE_1999_SCORES, PATH,
    SPORT_2008_AWAY_GOALS, VASCO_2011_AWAY_GOALS, _validate_away_goals, build_review,
)
from igfb_agent.public_export import build_public_data


class CopaDoBrasilFinalReviewTests(unittest.TestCase):
    def test_thirty_one_editions_sixty_two_candidates_no_approval(self):
        report = build_review()
        self.assertEqual(len(report["editions"]), 31)
        self.assertEqual(len(report["candidates"]), 62)
        self.assertEqual(len({(c["edition_id"], c["outcome_claim"]) for c in report["candidates"]}), 62)
        self.assertTrue(all(c["source_page_checked"] and not c["source_archived"] and not c["approved"]
                            for c in report["candidates"]))
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)
        finals = {r["year"]: r["final"] for r in report["editions"]}
        self.assertEqual(finals[1992]["away_goals_tiebreak"], {
            "home_order": ["runner_up", "champion"], "away_goals": [1, 0],
            "source_url": INTER_1992_AWAY_GOALS,
        })
        self.assertEqual(finals[1997]["away_goals_tiebreak"], {
            "home_order": ["champion", "runner_up"], "away_goals": [2, 0],
            "source_url": GREMIO_1997_AWAY_GOALS,
        })
        self.assertEqual(finals[1999], {"legs": [[2, 1], [0, 0]], "aggregate": [2, 1], "penalties": None})
        self.assertEqual(next(r for r in report["editions"] if r["year"] == 1999)["evidence"]["club_scores_url"],
                         JUVENTUDE_1999_SCORES)
        self.assertEqual(finals[2001], {"legs": [[2, 2], [3, 1]], "aggregate": [5, 3], "penalties": None})
        self.assertEqual(finals[2008], {
            "legs": [[1, 3], [2, 0]], "aggregate": [3, 3], "penalties": None,
            "away_goals_tiebreak": {"home_order": ["runner_up", "champion"],
                                   "away_goals": [1, 0], "source_url": SPORT_2008_AWAY_GOALS},
        })
        self.assertEqual(finals[2010], {"legs": [[2, 0], [1, 2]], "aggregate": [3, 2], "penalties": None})
        self.assertEqual(finals[2011], {
            "legs": [[1, 0], [2, 3]], "aggregate": [3, 3], "penalties": None,
            "away_goals_tiebreak": {"home_order": ["champion", "runner_up"],
                                   "away_goals": [2, 0], "source_url": VASCO_2011_AWAY_GOALS},
        })
        self.assertEqual(finals[2015], {"legs": [[0, 1], [2, 1]], "aggregate": [2, 2], "penalties": [4, 3]})
        self.assertEqual(finals[2016]["aggregate"], [4, 2])
        self.assertEqual(finals[2017], {"legs": [[1, 1], [0, 0]], "aggregate": [1, 1], "penalties": [5, 3]})
        self.assertEqual(finals[2018]["aggregate"], [3, 1])
        self.assertEqual(finals[2019]["aggregate"], [3, 1])
        self.assertEqual(finals[2020], {"legs": [[1, 0], [2, 0]], "aggregate": [3, 0], "penalties": None})
        self.assertEqual(finals[2022], {"legs": [[0, 0], [1, 1]], "aggregate": [1, 1], "penalties": [6, 5]})
        self.assertEqual(finals[2025], {"legs": [[0, 0], [2, 1]], "aggregate": [2, 1], "penalties": None})

    def test_away_goals_guard_does_not_accept_penalties_or_unproven_mandates(self):
        rule = {"home_order": ["champion", "runner_up"], "away_goals": [2, 0],
                "source_url": VASCO_2011_AWAY_GOALS}
        legs, aggregate = [[1, 0], [2, 3]], [3, 3]
        _validate_away_goals(2011, legs, aggregate, None, rule)
        for year, penalties, altered in (
                (2011, [5, 3], rule),
                (2008, None, rule),
                (2008, [1, 0], {"home_order": ["runner_up", "champion"], "away_goals": [1, 0],
                                  "source_url": SPORT_2008_AWAY_GOALS}),
                (2015, None, rule),
                (2011, None, {**rule, "home_order": ["runner_up", "champion"]}),
                (2011, None, {**rule, "away_goals": [3, 0]}),
                (2011, None, {**rule, "source_url": "https://example.com/regra"}),
        ):
            with self.subTest(year=year, penalties=penalties, altered=altered), self.assertRaises(ValueError):
                _validate_away_goals(year, legs, aggregate, penalties, altered)

    def test_copa_candidates_do_not_change_public_export(self):
        public = build_public_data()
        self.assertEqual(public["manifest.json"]["approved_results"], 54)
        self.assertEqual(public["ranking.json"]["ranking"], [])
        self.assertIs(public["ranking.json"]["publication_authorized"], False)
        self.assertFalse(any(row["id"].startswith("copa_do_brasil:")
                             for row in public["observatory.json"]["editions"]))

    def test_invalid_candidate_evidence_and_aggregate_are_rejected(self):
        def include_penalties(rows):
            next(r for r in rows if r["year"] == 2022)["final"]["aggregate"] = [7, 6]

        def fake_2008_aggregate_winner(rows):
            final = next(r for r in rows if r["year"] == 2008)["final"]
            del final["away_goals_tiebreak"]
            final["legs"][1][0] += 1
            final["aggregate"][0] += 1

        def drop_official_score_source(rows):
            del next(r for r in rows if r["year"] == 1999)["evidence"]["club_scores_url"]

        def fake_archive_hash(rows):
            rows[0]["evidence"]["sha256"] = "a" * 64

        def unauthorized_approval(rows):
            rows[0]["claims"][0]["approved"] = True

        def wrong_edition_evidence(rows):
            rows[0]["claims"][1]["evidence_id"] = rows[1]["evidence"]["evidence_id"]

        def duplicate_club(rows):
            rows[0]["claims"][1]["club_id"] = rows[0]["claims"][0]["club_id"]

        def inject_non_cbf_support(rows):
            next(r for r in rows if r["year"] == 2017)["evidence"]["supporting_urls"] = [
                "https://example.com/futebol-brasileiro/final"
            ]

        for change in (inject_non_cbf_support, include_penalties, fake_2008_aggregate_winner,
                       drop_official_score_source, fake_archive_hash, unauthorized_approval,
                       wrong_edition_evidence, duplicate_club):
            with self.subTest(change=change.__name__), tempfile.TemporaryDirectory() as folder:
                payload = json.loads(PATH.read_text())
                change(payload["editions"])
                path = Path(folder) / PATH.name
                path.write_text(json.dumps(payload))
                with self.assertRaises(ValueError):
                    build_review(path)
