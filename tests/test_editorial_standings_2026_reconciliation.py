import unittest

from igfb_agent.editorial_standings import build_standings, load_table_2026
from igfb_agent.public_export import build_public_data

class EditorialStandings2026ReconciliationTests(unittest.TestCase):
    def test_exact_six_goal_difference_changes_and_preserved_order(self):
        rows=load_table_2026()
        self.assertEqual(len(rows),20)
        self.assertEqual({r[2]:r[-1] for r in rows if r[2] in {
            "cruzeiro","fluminense","athletico_pr","santos","corinthians","internacional"
        }},{"cruzeiro":11,"fluminense":13,"athletico_pr":6,"santos":5,"corinthians":3,"internacional":-8})
        self.assertEqual(sum(r[-1] for r in rows),0)
        self.assertEqual([(r[0],r[2],r[3]) for r in rows[14:16]],[(15,"mirassol",44),(16,"gremio",44)])
        self.assertEqual(build_standings()[-1]["rows"],rows)

    def test_none_of_2026_promotes_record_or_ranking(self):
        out=build_public_data(current_year=2026)
        rows=[r for r in out["observatory.json"]["records"] if r["edition_id"]=="brasileirao:2026"]
        self.assertEqual([(r["position"],r["value"]) for r in rows],[(1,82),(2,75),(3,72),(4,63)])
        self.assertEqual(out["manifest.json"]["approved_results"],54)
        self.assertEqual(out["manifest.json"]["scope"]["last_year"],2025)
        self.assertFalse(out["ranking.json"]["publication_authorized"])
        self.assertEqual(out["ranking.json"]["ranking"],[])
