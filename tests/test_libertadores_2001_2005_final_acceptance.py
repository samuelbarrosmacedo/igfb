import unittest

from igfb_agent.libertadores_2001_2005_final_acceptance import (
    ALIASES, ROOT, YEARS, build_review, load_documentary_accepted_libertadores_2001_2005,
)
from igfb_agent.libertadores_2011_2015_final_acceptance import reconcile_finals
from igfb_agent.libertadores_2016_2020_final_acceptance import ARCHIVE, decode_score_rows


class Libertadores2001To2005AcceptanceTests(unittest.TestCase):
    def test_approves_four_brazilian_claims_only(self):
        rows = load_documentary_accepted_libertadores_2001_2005()
        self.assertEqual(len(rows), 4)
        self.assertTrue(all(r.approved for r in rows))
        self.assertEqual({(r.year, r.club, r.outcome) for r in rows}, {
            (2002, "sao_caetano", "runner_up"), (2003, "santos", "runner_up"),
            (2005, "sao_paulo", "champion"), (2005, "athletico_pr", "runner_up"),
        })

    def test_all_three_shootouts_are_checked(self):
        raw = (ROOT / ARCHIVE).read_bytes()
        for year in (2001, 2002, 2004):
            with self.subTest(year=year):
                archive = decode_score_rows(raw, YEARS, 2005)
                self.assertTrue(archive[year][1][-1].strip().endswith("pen"))
                archive[year][1] = (*archive[year][1][:4], None)
                with self.assertRaisesRegex(ValueError, f"pênaltis divergentes: {year}"):
                    reconcile_finals(build_review(), archive, aliases=ALIASES)

    def test_rejects_mistaken_atletico_identity(self):
        archive = decode_score_rows((ROOT / ARCHIVE).read_bytes(), YEARS, 2005)
        with self.assertRaisesRegex(ValueError, "Identidade divergente: 2005"):
            reconcile_finals(build_review(), archive,
                             aliases={**ALIASES, "Atlético-PR": "atletico_mg"})
