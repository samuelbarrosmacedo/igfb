from hashlib import sha256
import unittest

from igfb_agent.copa_do_brasil_isolated_final_acceptance import (
    ROOT, SOURCES, dated_final, evidence_for, load_isolated_final_results,
)
from igfb_agent.public_export import build_public_data


class CopaDoBrasilIsolatedFinalAcceptanceTest(unittest.TestCase):
    def test_full_dated_sources_and_canonical_ids(self):
        args = {"current_year": 2026, "commit_sha": "a"*40, "generated_at": "2026-12-12T12:00:00Z"}
        before = build_public_data(**args)
        rows = load_isolated_final_results()
        self.assertEqual(len(rows), 12)
        self.assertTrue(all(r.approved is True and r.evidence_id == evidence_for(r.year).evidence_id for r in rows))
        self.assertEqual([(r.year, r.club) for r in rows if r.outcome == "champion"],
                         [(1990, "flamengo"), (1991, "criciuma"), (2002, "corinthians"),
                          (2004, "santo_andre"), (2005, "paulista_jundiai"), (2007, "fluminense")])
        self.assertEqual([(r.year, r.club) for r in rows if r.outcome == "runner_up"],
                         [(1990, "goias"), (1991, "gremio"), (2002, "brasiliense"),
                          (2004, "flamengo"), (2005, "fluminense"), (2007, "figueirense")])
        after = build_public_data(**args)
        self.assertEqual(before, after)
        self.assertEqual(after["manifest.json"]["approved_results"], 54)
        self.assertEqual(after["ranking.json"]["ranking"], [])
        self.assertIs(after["ranking.json"]["publication_authorized"], False)

    def test_dated_conflict_and_permission_are_not_inferred(self):
        evidence = evidence_for(2002)
        raw = (ROOT / "docs/evidence" / f"{evidence.evidence_id}.bin").read_bytes()
        self.assertEqual(dated_final(raw, 2002), (("2002-05-08", (2, 1)), ("2002-05-15", (1, 1))))
        with self.assertRaisesRegex(ValueError, "Hash"):
            dated_final(raw + b" ", 2002)
        missing = raw.replace(b"free to copy", b"not allowed")
        with self.assertRaisesRegex(ValueError, "Permiss"):
            dated_final(missing, 2002, expected_digest=sha256(missing).hexdigest())
        ambiguous = raw + b"\nFINAL\n"
        with self.assertRaisesRegex(ValueError, "amb"):
            dated_final(ambiguous, 2002, expected_digest=sha256(ambiguous).hexdigest())
        self.assertEqual(set(SOURCES), {1990, 1991, 2002, 2004, 2005, 2007})
