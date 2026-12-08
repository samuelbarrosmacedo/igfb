import unittest

from igfb_agent.libertadores_1996_2000_final_acceptance import (
    ALIASES, ROOT, YEARS, build_review, load_documentary_accepted_libertadores_1996_2000,
)
from igfb_agent.libertadores_2011_2015_final_acceptance import reconcile_finals
from igfb_agent.libertadores_2016_2020_final_acceptance import ARCHIVE, decode_score_rows


class Libertadores1996To2000AcceptanceTests(unittest.TestCase):
    def test_approves_four_brazilian_claims_only(self):
        rows = load_documentary_accepted_libertadores_1996_2000()
        self.assertEqual(len(rows), 4)
        self.assertTrue(all(r.approved for r in rows))
        self.assertEqual({(r.year, r.club, r.outcome) for r in rows}, {
            (1997, "cruzeiro", "champion"), (1998, "vasco", "champion"),
            (1999, "palmeiras", "champion"), (2000, "palmeiras", "runner_up"),
        })

    def test_compares_penalties_even_when_brazilian_club_hosts_both_deciders(self):
        raw = (ROOT / ARCHIVE).read_bytes()
        for year, wrong_note in ((1999, "3-4 pen"), (2000, "4-2 pen")):
            with self.subTest(year=year):
                archive = decode_score_rows(raw, YEARS, 2000)
                archive[year][1] = (*archive[year][1][:4], wrong_note)
                with self.assertRaisesRegex(ValueError, f"pênaltis divergentes: {year}"):
                    reconcile_finals(build_review(), archive, aliases=ALIASES)

    def test_does_not_confuse_barcelona_identity(self):
        archive = decode_score_rows((ROOT / ARCHIVE).read_bytes(), YEARS, 2000)
        with self.assertRaisesRegex(ValueError, "Identidade divergente: 1998"):
            reconcile_finals(build_review(), archive, aliases={**ALIASES, "Barcelona": "Barcelona FC"})
