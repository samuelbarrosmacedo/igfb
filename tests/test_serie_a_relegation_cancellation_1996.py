from dataclasses import replace
import json
import unittest
from zipfile import ZipFile

from igfb_agent.m07_accepted_results_audit import _recognized_outcome
from igfb_agent.scoring import Result
from igfb_agent.serie_a_relegation_cancellation_1996 import (
    ARCHIVE, RECEIPT, ROOT, build_exception, reconcile, review_1996, review_1997,
)


class Cancellation1996Tests(unittest.TestCase):
    def test_two_cancelled_not_counted_or_confused_with_1997(self):
        doc = build_exception()
        self.assertEqual((doc["year"], doc["retained"], doc["effective_descents"]), (1996, 24, 0))
        self.assertEqual(set(doc["records"]), {"Fluminense", "Bragantino"})
        result_1997 = Result("fluminense", 1997, "relegation_a_b", "relegated",
                             "serie-a-descenso-1997-fato-documental", True, "relegation_a_b:1997")
        self.assertFalse(_recognized_outcome(replace(result_1997, year=1996, edition_id="relegation_a_b:1996")))

    def test_changed_membership_and_modified_receipt_are_detected(self):
        p = json.loads((ROOT / RECEIPT).read_bytes())
        x, y = review_1996(1996)["participants"], review_1997(1997)["participants"]
        with ZipFile(ROOT / ARCHIVE) as ar:
            a96, a97 = (ar.read(f"br{year}.bin") for year in (1996, 1997))
        b97 = (ROOT / "docs/evidence/rsssf-serie-b-1997-original.bin").read_bytes()
        with self.assertRaisesRegex(ValueError, "conjunto da Série A"):
            reconcile(p, a96, a97, b97, x, y[:-1])
        p["records"]["Fluminense"]["in_b_1997"] = True
        with self.assertRaisesRegex(ValueError, "natureza do caso"):
            reconcile(p, a96, a97, b97, x, y)
