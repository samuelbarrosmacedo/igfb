import unittest

from igfb_agent.libertadores_2006_2010_final_acceptance import (
    ALIASES, ROOT, YEARS, build_review, load_documentary_accepted_libertadores_2006_2010,
)
from igfb_agent.libertadores_2011_2015_final_acceptance import reconcile_finals
from igfb_agent.libertadores_2016_2020_final_acceptance import ARCHIVE, decode_score_rows


class Libertadores2006To2010AcceptanceTests(unittest.TestCase):
    def test_only_six_brazilian_claims(self):
        rows = load_documentary_accepted_libertadores_2006_2010()
        self.assertTrue(all(r.approved for r in rows))
        self.assertEqual(len(rows), 6)
        self.assertEqual({(r.year, r.club, r.outcome) for r in rows}, {
            (2006, "internacional", "champion"), (2006, "sao_paulo", "runner_up"),
            (2007, "gremio", "runner_up"), (2008, "fluminense", "runner_up"),
            (2009, "cruzeiro", "runner_up"), (2010, "internacional", "champion"),
        })

    def test_rejects_inverted_penalties_after_reorienting_hosts(self):
        archive = decode_score_rows((ROOT / ARCHIVE).read_bytes(), YEARS, 2010)
        self.assertEqual(archive[2008][1], ("Fluminense", "3", "1", "LDU (Quito)", "1-3 pen"))
        archive[2008][1] = (*archive[2008][1][:4], "3-1 pen")
        with self.assertRaisesRegex(ValueError, "pênaltis divergentes: 2008"):
            reconcile_finals(build_review(), archive, aliases=ALIASES)

    def test_wrong_alias_does_not_qualify_a_club(self):
        archive = decode_score_rows((ROOT / ARCHIVE).read_bytes(), YEARS, 2010)
        with self.assertRaisesRegex(ValueError, "Identidade divergente: 2010"):
            reconcile_finals(build_review(), archive, aliases={**ALIASES, "Guadalajara": "Tigres UANL"})
