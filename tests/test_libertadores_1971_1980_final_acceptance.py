import unittest

from igfb_agent.libertadores_1971_1980_final_acceptance import (
    ALIASES, BRAZILIAN_YEARS, ROOT, VENUES, build_review,
    load_documentary_accepted_libertadores_1971_1980,
)
from igfb_agent.libertadores_1981_1990_final_acceptance import reconcile_playoff_finals
from igfb_agent.libertadores_2016_2020_final_acceptance import ARCHIVE, decode_score_rows


class Libertadores1971To1980AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.review = build_review()
        self.archive = decode_score_rows((ROOT / ARCHIVE).read_bytes(), BRAZILIAN_YEARS, 1980,
                                         playoff_years=tuple(VENUES))

    def reconcile(self):
        return reconcile_playoff_finals(self.review, self.archive, years=BRAZILIAN_YEARS,
                                        venues=VENUES, aliases=ALIASES, checked_at="2026-12-08T22:00:00Z")

    def test_only_four_brazilian_claims(self):
        rows = load_documentary_accepted_libertadores_1971_1980()
        self.assertEqual(len(rows), 4)
        self.assertTrue(all(r.approved for r in rows))
        self.assertEqual({(r.year, r.club, r.outcome) for r in rows}, {
            (1974, "sao_paulo", "runner_up"), (1976, "cruzeiro", "champion"),
            (1977, "cruzeiro", "runner_up"), (1980, "internacional", "runner_up"),
        })

    def test_1976_has_required_third_game(self):
        self.archive[1976].pop()
        with self.assertRaisesRegex(ValueError, "Desempate obrigatório ausente: 1976"):
            self.reconcile()

    def test_1977_penalties_cannot_be_reversed_or_removed(self):
        for note in ("4-5 pen (in Montevideo)", "(in Montevideo)"):
            with self.subTest(note=note):
                self.archive[1977][2] = (*self.archive[1977][2][:4], note)
                with self.assertRaisesRegex(ValueError, "pênaltis divergentes: 1977"):
                    self.reconcile()

    def test_wrong_neutral_site_rejected(self):
        self.archive[1974][2] = (*self.archive[1974][2][:4], "(in Montevideo)")
        with self.assertRaisesRegex(ValueError, "Local neutro não comprovado: 1974"):
            self.reconcile()
