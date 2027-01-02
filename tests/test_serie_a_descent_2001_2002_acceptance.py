from dataclasses import replace
from zipfile import ZipFile
import json
import unittest

from igfb_agent.m07_accepted_results_audit import _recognized_outcome
from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_descent_2001_2002_acceptance import ARCHIVE, RECEIPT, ROOT, load_accepted_a_b_2001_2002, reconcile

class HistoricalDescent2001And2002Tests(unittest.TestCase):
    def test_pair_of_years_keeps_the_two_botafogos_distinct(self):
        rows=load_accepted_a_b_2001_2002()
        self.assertEqual([(r.year,r.club) for r in rows],[
            (2001,"santa_cruz"),(2001,"america_mg"),(2001,"botafogo_sp"),(2001,"sport"),
            (2002,"portuguesa"),(2002,"palmeiras"),(2002,"gama_df"),(2002,"botafogo"),
        ])
        self.assertTrue(all(_recognized_outcome(r) for r in rows))
        self.assertFalse(_recognized_outcome(replace(rows[0],year=2000,edition_id="relegation_a_b:2000")))

    def test_rejects_erasing_the_known_disagreement(self):
        with ZipFile(ROOT/ARCHIVE) as ar: a=ar.read("br2001.bin")
        b=(ROOT/"docs/evidence/rsssf-serie-b-2002-original.bin").read_bytes()
        d=json.loads((ROOT/RECEIPT).read_text())["seasons"][0]
        d["rows"][0]["other_differences"]={}
        c={x["id"]:x["state"] for x in json.loads((ROOT/"config/observatory.json").read_text())["clubs"]}
        with self.assertRaisesRegex(ValueError,"divergência"):
            reconcile(2001,d,a,b,c)

    def test_only_new_editorial_identity_and_no_public_approval(self):
        data=build_public_data(current_year=2026)
        cards={x["id"]:x for x in data["clubs.json"]["clubs"]}
        gama=cards["gama_df"]
        self.assertEqual((len(cards),gama["state"],gama["city"],gama["crest"],gama["score"]),(172, "DF","Gama",None,None))
        self.assertEqual(data["manifest.json"]["approved_results"],54)
        self.assertFalse(data["ranking.json"]["publication_authorized"])
        self.assertEqual(data["ranking.json"]["ranking"],[])
