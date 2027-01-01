from dataclasses import replace
from zipfile import ZipFile
import json
import unittest

from igfb_agent.m07_accepted_results_audit import _recognized_outcome
from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_descent_1997_acceptance import ARCHIVE, RECEIPT, ROOT, load_accepted_a_b_1997, replay

class HistoricalDescent1997Tests(unittest.TestCase):
    def test_exact_four_and_prior_cancellation_stays_separate(self):
        rows=load_accepted_a_b_1997()
        self.assertEqual([r.club for r in rows],["bahia","criciuma","fluminense","uniao_sao_joao_araras"])
        self.assertTrue(all(r.edition_id=="relegation_a_b:1997" and _recognized_outcome(r) for r in rows))
        self.assertFalse(_recognized_outcome(replace(rows[0],year=1996,edition_id="relegation_a_b:1996")))

    def test_tie_and_destination_cannot_be_changed(self):
        with ZipFile(ROOT/ARCHIVE) as z: a=z.read("br1997.bin")
        b=(ROOT/"docs/evidence/rsssf-serie-b-1998-original.bin").read_bytes()
        cat={x["id"]:x["state"] for x in json.loads((ROOT/"config/observatory.json").read_text())["clubs"]}
        d=json.loads((ROOT/RECEIPT).read_text());d["cases"][0]["wins_A"]=6
        with self.assertRaisesRegex(ValueError,"números reproduzidos"):
            replay(d,a,b,cat)
        d=json.loads((ROOT/RECEIPT).read_text());d["origin_rule_original_recovered"]=True
        with self.assertRaisesRegex(ValueError,"REC original"):
            replay(d,a,b,cat)

    def test_editorial_card_has_no_points_or_crest(self):
        data=build_public_data(current_year=2026)
        cards={x["id"]:x for x in data["clubs.json"]["clubs"]}
        uniao=cards["uniao_sao_joao_araras"]
        self.assertEqual((len(cards),uniao["state"],uniao["city"],uniao["crest"],uniao["score"]),(101, "SP","Araras",None,None))
        self.assertEqual(data["manifest.json"]["approved_results"],54)
        self.assertFalse(data["ranking.json"]["publication_authorized"])
        self.assertEqual(data["ranking.json"]["ranking"],[])
