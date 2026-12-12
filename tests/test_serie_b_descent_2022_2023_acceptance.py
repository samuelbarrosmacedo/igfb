from copy import deepcopy
import json
import unittest

from igfb_agent.serie_b_descent_2022_2023_acceptance import (
    CLUBS, RECEIPT, ROOT, build_pilot, build_registry_audit, load_accepted_b_c_2022_2023, reconcile,
)
from igfb_agent.public_export import build_public_data


class SerieB2022To2023DescentTests(unittest.TestCase):
    def test_exact_eight_events_and_new_read_only_cards(self):
        rows=load_accepted_b_c_2022_2023()
        self.assertEqual(len(rows),8)
        self.assertEqual({(r.year,r.club) for r in rows},{(y,c[0]) for y,cs in CLUBS.items() for c in cs.values()})
        d=build_public_data(current_year=2026)
        c={x["id"]:x for x in d["clubs.json"]["clubs"]}
        for cid,uf,city in (("operario_pr","PR","Ponta Grossa"),("londrina","PR","Londrina"),("sampaio_correa_ma","MA","São Luís")):
            self.assertEqual((c[cid]["state"],c[cid]["city"]), (uf,city))
            self.assertTrue(all(c[cid][k] is None for k in ("crest","score","relegations","participations")))
        self.assertNotIn("sampaio_correa",c)
        self.assertEqual(d["manifest.json"]["approved_results"],54)

    def test_no_inferred_legal_or_historical_merge(self):
        raw=(ROOT/"docs/evidence/rsssf-serie-b-2023-original.bin").read_bytes()
        receipt=json.loads((ROOT/RECEIPT).read_bytes())["seasons"][1]
        p=[x for x in build_pilot(2023) if x["origin"]=="B"]
        r=[x for x in build_registry_audit() if x["year"]==2023 and x["origin"]=="B"]
        c={x[0]:x[1] for x in CLUBS[2023].values()}
        wrong=deepcopy(receipt);wrong["londrina_continuity"]["same_legal_entity_claim"]=True
        with self.assertRaisesRegex(ValueError,"Londrina"):
            reconcile(2023,wrong,raw,p,r,c)
        wrong=deepcopy(receipt);wrong["sampaio_distinction"]["chosen_current_editorial_id"]="sampaio_correa"
        with self.assertRaisesRegex(ValueError,"São Luís"):
            reconcile(2023,wrong,raw,p,r,c)
