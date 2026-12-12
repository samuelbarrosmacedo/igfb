from copy import deepcopy
import json
import unittest
from igfb_agent.lower_division_descent_pilot import build_pilot
from igfb_agent.lower_division_identity_queue import build_registry_audit
from igfb_agent.serie_c_descent_acceptance import (
    ARCHIVE_ID, RECEIPT, ROOT, load_accepted_c_d_2025, reconcile,
)


class SerieCDescentTests(unittest.TestCase):
    def test_four_exact_descents(self):
        rows = load_accepted_c_d_2025()
        self.assertEqual(len(rows), 4)
        self.assertEqual({r.edition_id for r in rows}, {"relegation_c_d:2025"})
        self.assertEqual({r.club for r in rows}, {"abc_rn", "csa", "retro_pe", "tombense"})

    def test_rejects_wrong_stage_or_cbf_identity(self):
        raw = (ROOT / "docs/evidence" / f"{ARCHIVE_ID}.bin").read_bytes()
        receipt = json.loads((ROOT / RECEIPT).read_bytes())
        pilot = [x for x in build_pilot(2025) if x["origin"]=="C"]
        registry = [x for x in build_registry_audit() if x["year"]==2025 and x["origin"]=="C"]
        catalog = {"csa":"AL", "abc_rn":"RN", "retro_pe":"PE", "tombense":"MG"}
        invalid = deepcopy(receipt)
        invalid["phase"] = "segunda_fase"
        with self.assertRaisesRegex(ValueError, "Fase"):
            reconcile(raw, invalid, pilot, registry, catalog)
        invalid = deepcopy(receipt)
        invalid["registry"][1]["cbf_end"] = "20045"
        with self.assertRaisesRegex(ValueError, "Série D"):
            reconcile(raw, invalid, pilot, registry, catalog)
