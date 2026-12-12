from copy import deepcopy
import json
import unittest
from igfb_agent.lower_division_descent_pilot import build_pilot
from igfb_agent.lower_division_identity_queue import build_registry_audit
from igfb_agent.serie_b_descent_acceptance import (
    ARCHIVE_ID, RECEIPT, ROOT, load_accepted_b_c_2025, reconcile,
)


class SerieBDescentTests(unittest.TestCase):
    def test_four_exact_descents(self):
        rows = load_accepted_b_c_2025()
        self.assertEqual(len(rows), 4)
        self.assertEqual({r.edition_id for r in rows}, {"relegation_b_c:2025"})
        self.assertEqual({r.club for r in rows}, {"ferroviaria_sp", "amazonas_saf", "volta_redonda", "paysandu"})

    def test_rejects_wrong_stage_or_cbf_identity(self):
        raw = (ROOT / "docs/evidence" / f"{ARCHIVE_ID}.bin").read_bytes()
        receipt = json.loads((ROOT / RECEIPT).read_bytes())
        pilot = [x for x in build_pilot(2025) if x["origin"]=="B"]
        registry = [x for x in build_registry_audit() if x["year"]==2025 and x["origin"]=="B"]
        catalog = {"ferroviaria_sp":"SP", "amazonas_saf":"AM", "volta_redonda":"RJ", "paysandu":"PA"}
        invalid = deepcopy(receipt)
        invalid["phase"] = "segunda_fase"
        with self.assertRaisesRegex(ValueError, "Fase"):
            reconcile(raw, invalid, pilot, registry, catalog)
        invalid = deepcopy(receipt)
        invalid["registry"][1]["cbf_end"] = "20038"
        with self.assertRaisesRegex(ValueError, "Série C"):
            reconcile(raw, invalid, pilot, registry, catalog)
        invalid = deepcopy(receipt)
        invalid["rows"][1][2] = 35
        with self.assertRaisesRegex(ValueError, "divergem"):
            reconcile(raw, invalid, pilot, registry, catalog)
        invalid = deepcopy(receipt)
        invalid["rsssf"]["derived_from"] = "independent"
        with self.assertRaisesRegex(ValueError, "regra"):
            reconcile(raw, invalid, pilot, registry, catalog)
