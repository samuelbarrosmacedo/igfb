from copy import deepcopy
import json
import unittest
from zipfile import ZipFile

from igfb_agent.serie_a_module_transition_1999_2001 import (
    ARCHIVE, RECEIPT, ROOT, YEARS, build_context, reconcile, review_2000, review_2001,
)


class ModuleTransition1999Tests(unittest.TestCase):
    def test_marked_clubs_played_distinct_modules_and_returned_to_a(self):
        result = build_context()
        rec = result["records"]
        self.assertEqual({k: v["assigned_module_2000"] for k, v in rec.items()},
                         {"Gama": "Azul", "Juventude": "Azul", "Paraná": "Amarelo", "Botafogo/SP": "Amarelo"})
        self.assertTrue(all(x["played_a_2001"] for x in rec.values()))
        self.assertIs(result["ordinary_a_b_equivalence_inferred"], False)

    def test_module_history_cannot_be_rewritten_as_ordinary_descent(self):
        packet = json.loads((ROOT / RECEIPT).read_bytes())
        with ZipFile(ROOT / ARCHIVE) as ar:
            raw = {y: ar.read(f"br{y}.bin") for y in YEARS}
        blue, a = review_2000(), review_2001(2001)
        wrong = deepcopy(packet)
        wrong["records"]["Botafogo/SP"]["assigned_module_2000"] = "Azul"
        with self.assertRaisesRegex(ValueError, "Recibo troca"):
            reconcile(wrong, raw, blue, a)
        packet["ordinary_a_b_equivalence_inferred"] = True
        with self.assertRaisesRegex(ValueError, "Escopo documental"):
            reconcile(packet, raw, blue, a)
