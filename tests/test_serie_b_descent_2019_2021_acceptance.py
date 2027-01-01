from copy import deepcopy
import json
import unittest

from igfb_agent.serie_b_descent_2019_2021_acceptance import (
    CLUBS, RECEIPT, ROOT, build_pilot, load_accepted_b_c_2019_2021, reconcile,
)
from igfb_agent.public_export import build_public_data


class SerieB2019To2021DescentTests(unittest.TestCase):
    def test_exact_twelve_and_editorial_only_cards(self):
        rows=load_accepted_b_c_2019_2021()
        self.assertEqual(len(rows),12)
        self.assertEqual({(r.year,r.club) for r in rows},{(y,c[0]) for y,cs in CLUBS.items() for c in cs.values()})
        data=build_public_data(current_year=2026)
        cat={x["id"]:x for x in data["clubs.json"]["clubs"]}
        self.assertEqual(len(cat),105)
        self.assertEqual((cat["botafogo_sp"]["state"],cat["botafogo_sp"]["city"]),("SP","Ribeirão Preto"))
        self.assertIsNone(cat["oeste_sp"]["city"])
        self.assertEqual(data["manifest.json"]["approved_results"],54)
        self.assertEqual(data["ranking.json"]["ranking"],[])

    def test_rejects_inferred_legal_equivalence_or_wrong_botafogo(self):
        raw=(ROOT/"docs/evidence/rsssf-serie-b-2020-original.bin").read_bytes()
        receipt=json.loads((ROOT/RECEIPT).read_bytes())["seasons"][1]
        p=[x for x in build_pilot(2020) if x["origin"]=="B"]
        c={x[0]:x[1] for x in CLUBS[2020].values()}
        wrong=deepcopy(receipt);wrong["figueirense_sporting_scope"]["legal_equivalence"]=True
        with self.assertRaisesRegex(ValueError,"Figueirense"):
            reconcile(2020,wrong,raw,p,c)
        wrong=deepcopy(receipt);wrong["registries"][2]["end"]=20063
        with self.assertRaisesRegex(ValueError,"Botafogo/SP"):
            reconcile(2020,wrong,raw,p,c)
