import unittest

from igfb_agent.copa_do_brasil_2001_2003_2006_final_acceptance import (
    load_documentary_accepted_copa_do_brasil_2001_2003_2006,
)


class Copa2001_2003_2006Tests(unittest.TestCase):
    def test_exact_outcomes_without_including_gaps(self):
        rows = load_documentary_accepted_copa_do_brasil_2001_2003_2006()
        self.assertEqual(len(rows), 6)
        self.assertEqual({(r.year, r.club, r.outcome) for r in rows}, {
            (2001, "gremio", "champion"), (2001, "corinthians", "runner_up"),
            (2003, "cruzeiro", "champion"), (2003, "flamengo", "runner_up"),
            (2006, "flamengo", "champion"), (2006, "vasco", "runner_up"),
        })
