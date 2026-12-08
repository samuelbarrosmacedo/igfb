import unittest

from igfb_agent.libertadores_1991_1995_final_acceptance import (
    ALIASES, ROOT, YEARS, build_review, load_documentary_accepted_libertadores_1991_1995,
)
from igfb_agent.libertadores_2011_2015_final_acceptance import reconcile_finals
from igfb_agent.libertadores_2016_2020_final_acceptance import ARCHIVE, decode_score_rows


class Libertadores1991To1995AcceptanceTests(unittest.TestCase):
    def test_approves_four_brazilian_claims_only(self):
        rows = load_documentary_accepted_libertadores_1991_1995()
        self.assertEqual(len(rows), 4)
        self.assertTrue(all(r.approved for r in rows))
        self.assertEqual({(r.year, r.club, r.outcome) for r in rows}, {
            (1992, "sao_paulo", "champion"), (1993, "sao_paulo", "champion"),
            (1994, "sao_paulo", "runner_up"), (1995, "gremio", "champion"),
        })

    def test_sao_paulo_wins_1992_but_loses_1994_shootout(self):
        raw = (ROOT / ARCHIVE).read_bytes()
        for year, wrong_note in ((1992, "2-3 pen"), (1994, "5-3 pen")):
            with self.subTest(year=year):
                archive = decode_score_rows(raw, YEARS, 1995)
                archive[year][1] = (*archive[year][1][:4], wrong_note)
                with self.assertRaisesRegex(ValueError, f"pênaltis divergentes: {year}"):
                    reconcile_finals(build_review(), archive, aliases=ALIASES)

    def test_rejects_wrong_1993_club_despite_same_score(self):
        archive = decode_score_rows((ROOT / ARCHIVE).read_bytes(), YEARS, 1995)
        with self.assertRaisesRegex(ValueError, "Identidade divergente: 1993"):
            reconcile_finals(build_review(), archive,
                             aliases={**ALIASES, "Univ. Católica": "Universidad de Chile"})
