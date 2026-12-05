import json
from pathlib import Path
import tempfile
import unittest

from igfb_agent.copa_do_brasil_final_review import PATH, build_review


class CopaDoBrasilFinalReviewTests(unittest.TestCase):
    def test_eleven_editions_twenty_two_candidates_no_approval(self):
        report = build_review()
        self.assertEqual(len(report["editions"]), 11)
        self.assertEqual(len(report["candidates"]), 22)
        self.assertEqual(len({(c["edition_id"], c["outcome_claim"]) for c in report["candidates"]}), 22)
        self.assertTrue(all(c["source_page_checked"] and not c["source_archived"] and not c["approved"]
                            for c in report["candidates"]))
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)
        finals = {r["year"]: r["final"] for r in report["editions"]}
        self.assertEqual(finals[2016]["aggregate"], [4, 2])
        self.assertEqual(finals[2017], {"legs": [[1, 1], [0, 0]], "aggregate": [1, 1], "penalties": [5, 3]})
        self.assertEqual(finals[2018]["aggregate"], [3, 1])
        self.assertEqual(finals[2019]["aggregate"], [3, 1])
        self.assertEqual(finals[2020], {"legs": [[1, 0], [2, 0]], "aggregate": [3, 0], "penalties": None})
        self.assertEqual(finals[2022], {"legs": [[0, 0], [1, 1]], "aggregate": [1, 1], "penalties": [6, 5]})
        self.assertEqual(finals[2025], {"legs": [[0, 0], [2, 1]], "aggregate": [2, 1], "penalties": None})

    def test_invalid_candidate_evidence_and_aggregate_are_rejected(self):
        def include_penalties(rows):
            next(r for r in rows if r["year"] == 2022)["final"]["aggregate"] = [7, 6]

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

        for change in (inject_non_cbf_support, include_penalties, fake_archive_hash, unauthorized_approval,
                       wrong_edition_evidence, duplicate_club):
            with self.subTest(change=change.__name__), tempfile.TemporaryDirectory() as folder:
                payload = json.loads(PATH.read_text())
                change(payload["editions"])
                path = Path(folder) / PATH.name
                path.write_text(json.dumps(payload))
                with self.assertRaises(ValueError):
                    build_review(path)
