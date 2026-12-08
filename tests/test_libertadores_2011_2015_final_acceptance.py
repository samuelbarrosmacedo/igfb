import unittest

from igfb_agent.libertadores_2011_2015_final_acceptance import (
    ARCHIVE, ROOT, build_review, decode_archive,
    load_documentary_accepted_libertadores_2011_2015, reconcile_finals,
)


class Libertadores2011To2015AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.raw = (ROOT / ARCHIVE).read_bytes()
        self.finals = decode_archive(self.raw)

    def test_three_brazilian_champions_only(self):
        rows = load_documentary_accepted_libertadores_2011_2015()
        self.assertEqual([(r.year, r.club, r.outcome, r.approved) for r in rows], [
            (2011, "santos", "champion", True),
            (2012, "corinthians", "champion", True),
            (2013, "atletico_mg", "champion", True),
        ])

    def test_rejects_inverted_or_missing_penalty_result(self):
        for note in ("3-4 pen", None):
            with self.subTest(note=note):
                self.finals[2013][1] = (*self.finals[2013][1][:4], note)
                with self.assertRaisesRegex(ValueError, "pênaltis divergentes: 2013"):
                    reconcile_finals(build_review(), self.finals)

    def test_rejects_wrong_identity_even_in_context(self):
        self.finals[2014][0] = ("Nacional", "1", "1", "River Plate", None)
        with self.assertRaisesRegex(ValueError, "Identidade divergente: 2014"):
            reconcile_finals(build_review(), self.finals)

    def test_rejects_archive_tampering(self):
        with self.assertRaisesRegex(ValueError, "Hash"):
            decode_archive(self.raw + b" ")
