import unittest
from unittest.mock import patch

from igfb_agent.copa_do_brasil_1989_1992_1997_final_acceptance import (
    load_documentary_accepted_copa_do_brasil_1989_1992_1997,
)
from igfb_agent.copa_do_brasil_documentary_coverage import summarize_coverage


class CopaCoverageTests(unittest.TestCase):
    def test_away_goals_finals_and_inaugural(self):
        rows = load_documentary_accepted_copa_do_brasil_1989_1992_1997()
        titles = {r.year: r.club for r in rows if r.outcome == "champion"}
        self.assertEqual(titles, {1989: "gremio", 1992: "internacional", 1993: "cruzeiro",
                                  1994: "gremio", 1995: "corinthians", 1996: "cruzeiro",
                                  1997: "gremio"})

    def test_canonical_coverage_and_identity_gaps(self):
        self.assertEqual(summarize_coverage(), {
            "validated_finals": 31,
            "validated_results": {"champion": 31, "runner_up": 31},
            "pending_identity_editions": [1990, 1991, 2002, 2004, 2005, 2007],
            "ranking_authorized": False,
        })

    def test_missing_window_is_not_reported_as_complete(self):
        with patch("igfb_agent.copa_do_brasil_documentary_coverage.LOADERS", ()):
            with self.assertRaisesRegex(ValueError, "Lacuna"):
                summarize_coverage()
