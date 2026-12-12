import json
from collections import Counter
import unittest
from copy import deepcopy

from igfb_agent.serie_a_descent_acceptance import EARLIER_RECEIPT, RECEIPT, ROOT, load_accepted_recent_descents, reconcile
from igfb_agent.serie_a_descent_pilot import build_descent_pilot
from igfb_agent.serie_a_standings_review import build_review


class DescentAcceptanceTests(unittest.TestCase):
    def test_seven_complete_editions_stay_in_separate_a_b_editions(self):
        rows = load_accepted_recent_descents()
        self.assertEqual(Counter(r.year for r in rows), {y:4 for y in range(2019, 2026)})
        self.assertEqual({r.edition_id for r in rows}, {f"relegation_a_b:{y}" for y in range(2019,2026)})
        self.assertEqual({r.club for r in rows if r.year == 2025}, {"ceara","fortaleza","juventude","sport"})
        self.assertEqual({r.outcome for r in rows}, {"relegated"})

    def test_rejects_wrong_phase_rule_or_club(self):
        receipt = json.loads((ROOT / RECEIPT).read_bytes())
        earlier = json.loads((ROOT / EARLIER_RECEIPT).read_bytes())
        receipt["seasons"] = earlier["seasons"] + receipt["seasons"]
        pilot = build_descent_pilot()
        tables = {t["year"]:t for t in build_review()["tables"]}
        catalogue = {x["id"]:x["state"] for x in json.loads((ROOT / "config/observatory.json").read_bytes())["clubs"]}
        invalid = deepcopy(receipt)
        invalid["seasons"][-1]["b"]["phase"] = "playoff"
        with self.assertRaisesRegex(ValueError, "fase seguinte"):
            reconcile(pilot, invalid, tables, catalogue)
        invalid = deepcopy(receipt)
        invalid["seasons"][-1]["rule"]["target_year"] = 2025
        with self.assertRaisesRegex(ValueError, "regulamento"):
            reconcile(pilot, invalid, tables, catalogue)
        invalid = deepcopy(receipt)
        invalid["seasons"][-1]["b"]["positions"][0][1] = "Athletico Paranaense"
        with self.assertRaisesRegex(ValueError, "mesmos quatro"):
            reconcile(pilot, invalid, tables, catalogue)

        invalid = deepcopy(receipt)
        next(e for e in invalid["seasons"] if e["year"] == 2022)["identity_match"]["cbf_registry"] = "00000"
        with self.assertRaisesRegex(ValueError, "mesmo código"):
            reconcile(pilot, invalid, tables, catalogue)
