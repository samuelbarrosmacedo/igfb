from copy import deepcopy
import json
import unittest

from igfb_agent.serie_c_descent_2024_acceptance import (
    ARC, CLUBS, RECEIPT, ROOT, build_pilot, build_registry_audit, load_accepted_c_d_2024, reconcile,
)


class SerieC2024DescentTests(unittest.TestCase):
    def test_exact_cards_distinct_from_b_c(self):
        rows=load_accepted_c_d_2024()
        self.assertEqual(len(rows),4)
        self.assertEqual({(r.club,r.edition_id) for r in rows},
                         {(x[0],"relegation_c_d:2024") for x in CLUBS.values()})
        self.assertNotIn("ferroviaria_sp",{r.club for r in rows})
        self.assertNotIn("operario_pr",{r.club for r in rows})

    def test_keeps_first_phase_and_exact_destination_group(self):
        raw=(ROOT/"docs/evidence"/f"{ARC}.bin").read_bytes()
        data=json.loads((ROOT/RECEIPT).read_bytes())
        pilot=[r for r in build_pilot(2024) if r["origin"]=="C"]
        reg=[r for r in build_registry_audit() if r["year"]==2024 and r["origin"]=="C"]
        cat={c[0]:c[1] for c in CLUBS.values()}
        bad=deepcopy(data);bad["source_phase"]="fase_final"
        with self.assertRaisesRegex(ValueError,"fase"):
            reconcile(raw,bad,pilot,reg,cat)
        bad=deepcopy(data);bad["registries"][2]["destination_group"]="A2"
        with self.assertRaisesRegex(ValueError,"grupo"):
            reconcile(raw,bad,pilot,reg,cat)
