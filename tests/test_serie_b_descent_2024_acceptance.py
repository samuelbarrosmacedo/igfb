from copy import deepcopy
import json
import unittest

from igfb_agent.serie_b_descent_2024_acceptance import (
    ARC, CLUBS, RECEIPT, ROOT, build_pilot, build_registry_audit,
    load_accepted_b_c_2024, reconcile,
)


class SerieB2024DescentTests(unittest.TestCase):
    def test_four_exact_descents(self):
        rows=load_accepted_b_c_2024()
        self.assertEqual(len(rows),4)
        self.assertEqual({(r.club,r.edition_id,r.outcome) for r in rows},
                         {(x[0],"relegation_b_c:2024","relegated") for x in CLUBS.values()})

    def test_fcf_institutional_proof_and_season_boundary(self):
        raw=(ROOT/"docs/evidence"/f"{ARC}.bin").read_bytes()
        receipt=json.loads((ROOT/RECEIPT).read_bytes())
        p=[x for x in build_pilot(2024) if x["origin"]=="B"]
        r=[x for x in build_registry_audit() if x["year"]==2024 and x["origin"]=="B"]
        c={x[0]:x[1] for x in CLUBS.values()}
        wrong=deepcopy(receipt);wrong["registry_exception"]["fcf_pdf_checked"]=False
        with self.assertRaisesRegex(ValueError,"artigos 1 e 2"):
            reconcile(raw,wrong,p,r,c)
        wrong=deepcopy(receipt);wrong["registries"][2]["cbf_end"]=20233
        with self.assertRaisesRegex(ValueError,"Brusque"):
            reconcile(raw,wrong,p,r,c)
