import json
import unittest
from pathlib import Path
from unittest.mock import patch

from igfb_agent.serie_a_runner_up_packet import ROOT, PACKET, build_packet, verify_packet
from igfb_agent.serie_a_acceptance import load_accepted_champions

class RunnerUpPacketTests(unittest.TestCase):
    def test_reproduce_versioned_packet(self):
        report = verify_packet()
        self.assertEqual(report["ready_for_owner_review"], 52)
        self.assertEqual(len(report["packet_sha256"]), 64)
        self.assertEqual(report["approved_results"], 0)
        self.assertFalse(report["ranking_authorized"])
        self.assertEqual([r["year"] for r in report["excluded"]], [1987, 2019, 2021])

    def test_all_rows_distinct_from_champion(self):
        packet = json.loads((ROOT / PACKET).read_text(encoding="utf-8"))
        champions = {r.year: r.club for r in load_accepted_champions()}
        self.assertTrue(all(r["club_id"] != champions[r["year"]] for r in packet["rows"]))
        self.assertTrue(all(r["approved"] is False for r in packet["rows"]))
        self.assertEqual(len({r["year"] for r in packet["rows"]}), 52)

    def test_reject_changed_review(self):
        packet = json.loads((ROOT / PACKET).read_text(encoding="utf-8"))
        packet["rows"][0]["club_id"] = "flamengo"
        with patch("igfb_agent.serie_a_runner_up_packet.build_packet", return_value=packet):
            with self.assertRaisesRegex(ValueError, "diverge"):
                verify_packet()

    def test_reject_automatic_promotion(self):
        packet = json.loads((ROOT / PACKET).read_text(encoding="utf-8"))
        packet["rows"][0]["approved"] = True
        with patch("igfb_agent.serie_a_runner_up_packet.build_packet", return_value=packet):
            with self.assertRaisesRegex(ValueError, "diverge"):
                verify_packet()
