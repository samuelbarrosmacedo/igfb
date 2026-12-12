import json
import unittest
from copy import deepcopy

from igfb_agent.serie_a_descent_acceptance import RECEIPT, ROOT, load_accepted_recent_descents, reconcile
from igfb_agent.serie_a_descent_pilot import build_descent_pilot
from igfb_agent.serie_a_standings_review import build_review


class DescentAcceptanceTests(unittest.TestCase):
    def test_eight_results_stay_in_separate_a_b_editions(self):
        rows = load_accepted_recent_descents()
        self.assertEqual(len(rows), 8)
        self.assertEqual({r.edition_id for r in rows}, {"relegation_a_b:2024", "relegation_a_b:2025"})
        self.assertEqual({r.club for r in rows if r.year == 2025}, {"ceara","fortaleza","juventude","sport"})
        self.assertEqual({r.outcome for r in rows}, {"relegated"})

    def test_rejects_wrong_phase_rule_or_club(self):
        receipt = json.loads((ROOT / RECEIPT).read_bytes())
        pilot = build_descent_pilot()
        tables = {t["year"]:t for t in build_review()["tables"]}
        catalogue = {x["id"]:x["state"] for x in json.loads((ROOT / "config/observatory.json").read_bytes())["clubs"]}
        invalid = deepcopy(receipt)
        invalid["seasons"][1]["b"]["phase"] = "playoff"
        with self.assertRaisesRegex(ValueError, "fase seguinte"):
            reconcile(pilot, invalid, tables, catalogue)
        invalid = deepcopy(receipt)
        invalid["seasons"][1]["rule"]["target_year"] = 2025
        with self.assertRaisesRegex(ValueError, "regulamento"):
            reconcile(pilot, invalid, tables, catalogue)
        invalid = deepcopy(receipt)
        invalid["seasons"][1]["b"]["positions"][0][1] = "Athletico Paranaense"
        with self.assertRaisesRegex(ValueError, "mesmos quatro"):
            reconcile(pilot, invalid, tables, catalogue)
