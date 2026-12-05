import io
import unittest
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZipFile

from igfb_agent.serie_a_admin_2013 import (
    ARCHIVE, CORRECTION_KEY, MEMBER, ORIGINAL_SHA256, ROOT,
    _apply_verified_correction, _read_fixtures, build_administrative_review,
)
from igfb_agent.serie_a_standings_review import parse_table


class SerieAAdministrative2013Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with ZipFile(ROOT / ARCHIVE) as bundle:
            cls.raw = bundle.read(MEMBER)
        cls.clubs = {r.source_club for r in parse_table(cls.raw, 2013)}

    def test_real_documentary_reconciliation(self):
        report = build_administrative_review()
        self.assertEqual(report["archive_sha256"], ORIGINAL_SHA256)
        self.assertEqual((report["matches_reconciled"], report["clubs_reconciled"]), (380, 20))
        self.assertEqual(report["archive_raw_mismatches"], ["Flamengo", "Fluminense"])
        self.assertEqual(report["in_memory_correction"]["archive_score"], [3, 2])
        self.assertEqual(report["in_memory_correction"]["cbf_score"], [2, 3])
        self.assertEqual(report["in_memory_correction"]["cbf_match_number"], 122)
        points = {r["club"]: (r["points_from_match_results"], r["points_in_archived_final_table"],
                               r["documented_deduction"]) for r in report["points_views"]}
        self.assertEqual(points, {"Flamengo": (49, 45, -4), "Portuguesa": (48, 44, -4),
                                  "Fluminense": (46, 46, 0)})

    def test_2014_divisions_do_not_produce_scoring_or_counterfactual_placement(self):
        report = build_administrative_review()
        self.assertEqual({c: e["division"] for c, e in report["observed_2014_divisions"].items()},
                         {"Portuguesa": "Série B", "Fluminense": "Série A"})
        self.assertIsNone(report["counterfactual_standings"])
        self.assertEqual(report["relegation_decisions"], [])
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)

    def test_correction_rejects_other_round_score_or_duplicate_and_preserves_input(self):
        good = (*CORRECTION_KEY, 3, 2)
        matches = [good, (32, "Flamengo", "Fluminense", 1, 0)]
        revised = _apply_verified_correction(matches)
        self.assertEqual(matches[0], good)
        self.assertEqual(revised, [(*CORRECTION_KEY, 2, 3), matches[1]])
        for bad in [[(14, *good[1:])], [(*CORRECTION_KEY, 2, 3)], [good, good]]:
            with self.assertRaises(ValueError):
                _apply_verified_correction(bad)

    def test_incomplete_calendar_and_hash_drift_are_rejected(self):
        with self.assertRaises(ValueError):
            _read_fixtures(self.raw.replace(b"Round 13", b"Round 14", 1), self.clubs)
        memory = io.BytesIO()
        with ZipFile(memory, "w", ZIP_DEFLATED) as writer:
            writer.writestr(MEMBER, self.raw + b"\n")
        with ZipFile(memory) as changed:
            with patch("igfb_agent.serie_a_admin_2013.ZipFile", return_value=changed):
                with self.assertRaisesRegex(ValueError, "SHA-256"):
                    build_administrative_review()
