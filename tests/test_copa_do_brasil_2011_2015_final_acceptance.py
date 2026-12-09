from collections import Counter
import unittest

from igfb_agent.copa_do_brasil_2011_2015_final_acceptance import (
    YEARS, load_documentary_accepted_copa_do_brasil_2011_2015,
)
from igfb_agent.copa_do_brasil_final_review import build_review, _validate_away_goals


class Copa2011To2015Tests(unittest.TestCase):
    def test_results_and_distinct_tiebreaks(self):
        rows = load_documentary_accepted_copa_do_brasil_2011_2015()
        self.assertEqual(Counter(r.year for r in rows), dict.fromkeys(YEARS, 2))
        self.assertEqual({(r.club, r.outcome) for r in rows if r.year == 2011},
                         {("vasco", "champion"), ("coritiba", "runner_up")})
        self.assertEqual({(r.club, r.outcome) for r in rows if r.year == 2015},
                         {("palmeiras", "champion"), ("santos", "runner_up")})

    def test_2011_inverted_mandos_break_acceptance(self):
        row = next(r for r in build_review()["editions"] if r["year"] == 2011)["final"]
        rule = dict(row["away_goals_tiebreak"], home_order=["runner_up", "champion"])
        with self.assertRaisesRegex(ValueError, "Mandos"):
            _validate_away_goals(2011, row["legs"], row["aggregate"], row["penalties"], rule)
