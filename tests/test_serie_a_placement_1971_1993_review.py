import unittest
from zipfile import ZipFile

from igfb_agent.serie_a_standings_review import ARCHIVE, ROOT
from igfb_agent.serie_a_participation_1971_1972 import _archive_lines
from igfb_agent.serie_a_placement_1971_1993_review import (
    verify_receipt, parse_final_table, final_group,
)


class HistoricalPlacementCandidates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.review=verify_receipt()
        cls.rows={e["year"]:e for e in cls.review["editions"]}

    def test_scope_and_no_approval(self):
        self.assertEqual(set(self.rows), set(range(1971,1994))-{1987})
        self.assertEqual(sum(bool(e["archive_rows"]) for e in self.rows.values()),21)
        self.assertEqual(self.review["approved_results"],0)
        self.assertFalse(self.review["ranking_authorized"])
        self.assertTrue(all(e["status"]=="candidate_only" for e in self.rows.values()))

    def test_missing_table_does_not_infer_order(self):
        e=self.rows[1975]
        self.assertEqual(e["archive_rows"],[])
        self.assertEqual(set(e["archive_semifinal_losers"]),{"fluminense","santa_cruz"})
        self.assertEqual(e["retrospective_candidate_order"],["fluminense","santa_cruz"])

    def test_final_groups(self):
        self.assertEqual(self.rows[1971]["final_group"]["points"],{"atletico_mg":4,"sao_paulo":2,"botafogo":0})
        for year, third, fourth in [(1973,"cruzeiro","internacional"),(1974,"santos","internacional")]:
            g=self.rows[year]["final_group"]
            self.assertEqual(len(g["matches"]),6)
            self.assertEqual(g["points"][third],g["points"][fourth])
            self.assertIn("desempate",self.rows[year]["blocker"])

    def test_disambiguate_historical_identities(self):
        self.assertEqual(self.rows[1977]["archive_rows"][2]["club_candidate"],"operario_campo_grande")
        self.assertFalse(self.rows[1977]["archive_rows"][2]["catalog_present"])
        self.assertEqual(self.rows[1985]["archive_rows"][2]["club_candidate"],"brasil_pelotas")
        self.assertEqual(self.rows[1986]["archive_rows"][3]["club_candidate"],"america_gb")

    def test_ambiguous_and_duplicate_rows_fail(self):
        with ZipFile(ROOT/ARCHIVE) as z:
            lines=_archive_lines(z.read("br1971.bin"))
        pos=lines.index("Final Table")
        with self.assertRaises(ValueError):
            parse_final_table(lines+["Final Table"])
        bad=lines.copy()
        bad[pos+4]=bad[pos+3].replace("3.","4.",1)
        with self.assertRaises(ValueError):
            parse_final_table(bad)

    def test_changed_match_fails(self):
        with ZipFile(ROOT/ARCHIVE) as z:
            lines=_archive_lines(z.read("br1971.bin"))
        start=lines.index("Final Playoff")
        i=next(i for i in range(start+1,len(lines)) if lines[i].startswith("Atlético-MG"))
        lines[i]=lines[i].replace("1-0","0-0")
        with self.assertRaises(ValueError):
            final_group(lines,"Final Playoff",("Atlético-MG","São Paulo","Botafogo"),
                        {"Atlético-MG":4,"São Paulo":2,"Botafogo":0})
