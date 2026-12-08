import unittest

from igfb_agent.libertadores_1981_1990_final_acceptance import (
    ARCHIVE, BRAZILIAN_YEARS, ROOT, build_review, decode_score_rows,
    load_documentary_accepted_libertadores_1981_1990, reconcile_brazilian_finals,
)


class Libertadores1981To1990AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.review = build_review()
        self.archive = decode_score_rows((ROOT / ARCHIVE).read_bytes(), BRAZILIAN_YEARS, 1984,
                                         playoff_years=(1981,))

    def test_only_three_brazilian_claims(self):
        rows = load_documentary_accepted_libertadores_1981_1990()
        self.assertEqual(len(rows), 3)
        self.assertTrue(all(r.approved for r in rows))
        self.assertEqual({(r.year, r.club, r.outcome) for r in rows}, {
            (1981, "flamengo", "champion"), (1983, "gremio", "champion"),
            (1984, "gremio", "runner_up"),
        })

    def test_1981_third_match_is_required(self):
        self.archive[1981].pop()
        with self.assertRaisesRegex(ValueError, "Desempate obrigatório ausente"):
            reconcile_brazilian_finals(self.review, self.archive)

    def test_1981_wrong_neutral_site_or_result_rejected(self):
        self.archive[1981][2] = ("Flamengo", "2", "0", "Cobreloa", "(in Santiago)")
        with self.assertRaisesRegex(ValueError, "Local neutro não comprovado"):
            reconcile_brazilian_finals(self.review, self.archive)
        self.archive[1981][2] = ("Flamengo", "0", "2", "Cobreloa", "(in Montevideo)")
        with self.assertRaisesRegex(ValueError, "divergentes: 1981"):
            reconcile_brazilian_finals(self.review, self.archive)
