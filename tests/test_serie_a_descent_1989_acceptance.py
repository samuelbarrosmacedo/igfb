import copy
from dataclasses import replace
import json
import unittest
from zipfile import ZipFile

from igfb_agent.m07_accepted_results_audit import audit_batch
from igfb_agent.scoring import Result
from igfb_agent.serie_a_descent_1989_acceptance import (
    AID_ADMINISTRATIVE, AID_SPORTING, ARCHIVE, RECEIPT, ROOT, load_accepted_a_b_1989, reconcile,
)


class Relegation1989Tests(unittest.TestCase):
    def test_coritiba_remains_administrative_and_distinct(self):
        accepted = load_accepted_a_b_1989()
        rows = {r.club: r.evidence_id for r in accepted}
        self.assertEqual(rows, dict(athletico_pr=AID_SPORTING, guarani=AID_SPORTING, sport=AID_SPORTING,
                                    coritiba=AID_ADMINISTRATIVE))
        champion = Result("vasco", 1989, "brasileirao", "champion", "ev", True, "brasileirao:1989")
        self.assertEqual(audit_batch([champion], accepted, set(rows) | {"vasco"})["internal_approved"], 4)
        with self.assertRaisesRegex(ValueError, "fora do aceite"):
            audit_batch([champion], [replace(r, evidence_id=AID_SPORTING) for r in accepted], set(rows) | {"vasco"})
        with self.assertRaisesRegex(ValueError, "quatro clubes"):
            audit_batch([champion], accepted[:3], set(rows) | {"vasco"})

    def test_pentagonal_and_destination_are_replayed(self):
        with ZipFile(ROOT / ARCHIVE) as ar:
            a = ar.read("br1989.bin")
        b = (ROOT / "docs/evidence/rsssf-serie-b-1990-original.bin").read_bytes()
        p = json.loads((ROOT / RECEIPT).read_bytes())
        clubs = {x["id"]: x["state"] for x in json.loads((ROOT / "config/observatory.json").read_bytes())["clubs"]}
        rows = reconcile(p, a, b, clubs)
        self.assertEqual([r["b_1990_group"] for r in rows], ["A", "B", "D", "A"])
        self.assertEqual([r["position_in_group"] for r in rows], [3, 4, 5, None])
        forged = copy.deepcopy(p)
        forged["observed"][-1]["position_in_group"] = 6
        with self.assertRaisesRegex(ValueError, "altera o pentagonal"):
            reconcile(forged, a, b, clubs)
        with self.assertRaisesRegex(ValueError, "Acervos"):
            reconcile(p, a, b[:-1], clubs)
