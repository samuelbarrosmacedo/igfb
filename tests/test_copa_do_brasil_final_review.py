import json
from pathlib import Path
import tempfile
import unittest

from igfb_agent.copa_do_brasil_final_review import PATH, build_review


class CopaDoBrasilFinalReviewTests(unittest.TestCase):
    def test_six_editions_twelve_candidates_no_approval(self):
        report = build_review()
        self.assertEqual(len(report["editions"]), 6)
        self.assertEqual(len(report["candidates"]), 12)
        self.assertEqual(len({(c["edition_id"], c["outcome_claim"]) for c in report["candidates"]}), 12)
        self.assertTrue(all(c["source_page_checked"] and not c["source_archived"] and not c["approved"]
                            for c in report["candidates"]))
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)
        finals = {r["year"]: r["final"] for r in report["editions"]}
        self.assertEqual(finals[2022], {"legs": [[0, 0], [1, 1]], "aggregate": [1, 1], "penalties": [6, 5]})
        self.assertEqual(finals[2025], {"legs": [[0, 0], [2, 1]], "aggregate": [2, 1], "penalties": None})

    def test_invalid_candidate_evidence_and_aggregate_are_rejected(self):
        def include_penalties(rows):
            rows[2]["final"]["aggregate"] = [7, 6]

        def fake_archive_hash(rows):
            rows[0]["evidence"]["sha256"] = "a" * 64

        def unauthorized_approval(rows):
            rows[0]["claims"][0]["approved"] = True

        def wrong_edition_evidence(rows):
            rows[0]["claims"][1]["evidence_id"] = rows[1]["evidence"]["evidence_id"]

        def duplicate_club(rows):
            rows[0]["claims"][1]["club_id"] = rows[0]["claims"][0]["club_id"]

        for change in (include_penalties, fake_archive_hash, unauthorized_approval,
                       wrong_edition_evidence, duplicate_club):
            with self.subTest(change=change.__name__), tempfile.TemporaryDirectory() as folder:
                payload = json.loads(PATH.read_text())
                change(payload["editions"])
                path = Path(folder) / PATH.name
                path.write_text(json.dumps(payload))
                with self.assertRaises(ValueError):
                    build_review(path)
