import unittest

from igfb_agent.libertadores_2016_2020_final_acceptance import (
    ARCHIVE, ROOT, build_review, decode_archive,
    load_documentary_accepted_libertadores_2016_2020, reconcile_finals,
)


class Libertadores2016To2020AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.raw = (ROOT / ARCHIVE).read_bytes()
        self.finals = decode_archive(self.raw)

    def test_accepts_four_brazilian_results_only(self):
        rows = load_documentary_accepted_libertadores_2016_2020()
        self.assertTrue(all(r.approved for r in rows))
        self.assertEqual({(r.year, r.club, r.outcome) for r in rows}, {
            (2017, "gremio", "champion"), (2019, "flamengo", "champion"),
            (2020, "palmeiras", "champion"), (2020, "santos", "runner_up"),
        })
        self.assertEqual(len(rows), 4)

    def test_changed_archive_rejected(self):
        with self.assertRaisesRegex(ValueError, "Hash"):
            decode_archive(self.raw + b"0")

    def test_reverse_away_score_and_validate_extra_time(self):
        self.assertEqual(self.finals[2017][1], ("Lanús", 1, 2, "gremio", False))
        self.assertEqual(self.finals[2018][1], ("River Plate", 3, 1, "Boca Juniors", True))
        self.finals[2017][1] = ("Lanús", 2, 1, "gremio", False)
        with self.assertRaisesRegex(ValueError, "divergente: 2017"):
            reconcile_finals(build_review(), self.finals)

    def test_same_score_wrong_club_still_fails(self):
        self.finals[2020][0] = ("palmeiras", 1, 0, "flamengo", False)
        with self.assertRaisesRegex(ValueError, "Identidade divergente: 2020"):
            reconcile_finals(build_review(), self.finals)

    def test_extra_time_marker_cannot_be_ignored_even_in_context(self):
        self.finals[2018][1] = ("River Plate", 3, 1, "Boca Juniors", False)
        with self.assertRaisesRegex(ValueError, "prorrogação divergente: 2018"):
            reconcile_finals(build_review(), self.finals)
