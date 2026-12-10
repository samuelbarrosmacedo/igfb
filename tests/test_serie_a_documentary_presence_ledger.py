import json
import unittest
from unittest.mock import patch

from igfb_agent.serie_a_documentary_crosscheck import ROOT, build_documentary_presence_ledger


class DocumentaryPresenceLedgerTest(unittest.TestCase):
    def test_finite_evidence_ledger_matches_versioned_fixture(self):
        ledger = build_documentary_presence_ledger()
        fixture = ROOT / "docs/evidence/presencas-documentais-serie-a-2020-2025.json"
        self.assertEqual(ledger, json.loads(fixture.read_bytes()))
        self.assertFalse(ledger["eligibility_decided"])
        self.assertFalse(ledger["ranking_authorized"])
        self.assertEqual(ledger["approved_results"], 0)
        self.assertEqual([row["year"] for row in ledger["editions"]], list(range(2020, 2026)))
        keys = {(row["edition_id"], club) for row in ledger["editions"] for club in row["club_ids"]}
        self.assertEqual(len(keys), ledger["total"])
        self.assertEqual(ledger["total"], 120)
        for row in ledger["editions"]:
            self.assertEqual(len(row["club_ids"]), 20)
            self.assertEqual(len({source["url"] for source in row["sources"]}), 2)
            self.assertEqual(row["sources"][1]["digest_scope"], "repository_transcription_bytes")

    def test_candidate_identity_cannot_enter_durable_ledger(self):
        summary = {"catalog_links": 119, "identity_proposals": 1, "occurrences": 120}
        with patch("igfb_agent.serie_a_documentary_crosscheck._crosscheck", return_value=(summary, [], [])):
            with self.assertRaisesRegex(ValueError, "vínculos canônicos"):
                build_documentary_presence_ledger()
