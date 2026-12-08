import json
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from igfb_agent.serie_a_runner_up_packet import (ROOT, PACKET, build_packet, verify_packet,
    documentary_acceptance_report, load_documentary_accepted_runner_ups,
    SUPPLEMENT, verified_supplement_row,
)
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

    def test_accepts_only_validated_vices_and_does_not_release_ranking(self):
        results = load_documentary_accepted_runner_ups()
        self.assertEqual([r.year for r in results],
                         [year for year in range(1971, 2026) if year != 1987])
        self.assertTrue(all(r.approved and r.outcome == "runner_up" for r in results))
        report = documentary_acceptance_report()
        self.assertEqual(report["accepted_results"], 54)
        self.assertEqual([row["year"] for row in report["excluded"]], [1987])
        self.assertFalse(report["ranking_authorized"])
        self.assertEqual({r.year: r.club for r in results if r.year in {2019, 2021}},
                         {2019: "santos", 2021: "flamengo"})

    def test_supplement_cannot_use_changed_or_wrong_season_bytes(self):
        with ZipFile(ROOT / SUPPLEMENT) as archive:
            raw = archive.read("braz2019.html")
        with self.assertRaisesRegex(ValueError, "Hash"):
            verified_supplement_row(2019, raw + b"\n")
        with self.assertRaisesRegex(ValueError, "Hash"):
            verified_supplement_row(2021, raw)

    def test_acceptance_rejects_conflicting_hash_duplicate_or_excluded_edition(self):
        for field, value in (("club_id", "atletico_mg"), ("sha256", "0" * 64),
                             ("year", 1972), ("year", 1987)):
            with self.subTest(field=field, value=value):
                packet = build_packet()
                packet["rows"][0][field] = value
                with patch("igfb_agent.serie_a_runner_up_packet.build_packet", return_value=packet):
                    with self.assertRaisesRegex(ValueError, "diverge"):
                        load_documentary_accepted_runner_ups()
