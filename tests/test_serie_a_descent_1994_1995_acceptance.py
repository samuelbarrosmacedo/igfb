from dataclasses import replace
from zipfile import ZipFile
import json
import unittest

from igfb_agent.m07_accepted_results_audit import _recognized_outcome
from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_descent_1994_1995_acceptance import ARCHIVE, RECEIPT, ROOT, load_accepted_a_b_1994_1995, reconcile

class HistoricalDescent1994And1995Tests(unittest.TestCase):
    def test_exact_pairs_of_distinct_formats(self):
        rows=load_accepted_a_b_1994_1995()
        self.assertEqual([(r.year,r.club) for r in rows],[
            (1994,"remo"),(1994,"nautico"),(1995,"paysandu"),(1995,"uniao_sao_joao_araras"),
        ])
        self.assertTrue(all(_recognized_outcome(r) for r in rows))
        self.assertFalse(_recognized_outcome(replace(rows[0],year=1996,edition_id="relegation_a_b:1996")))

    def test_rejects_swapping_repescagem_and_regular_season(self):
        with ZipFile(ROOT/ARCHIVE) as z: a=z.read("br1994.bin")
        b=(ROOT/"docs/evidence/rsssf-serie-b-1995-original.bin").read_bytes()
        c={x["id"]:x["state"] for x in json.loads((ROOT/"config/observatory.json").read_text())["clubs"]}
        d=json.loads((ROOT/RECEIPT).read_text())["seasons"][0]
        d["phase"]="duas_etapas_fase_inicial"
        with self.assertRaisesRegex(ValueError,"fase"):
            reconcile(d,a,b,c)

    def test_preserves_catalog_and_score_gate(self):
        data=build_public_data(current_year=2026)
        self.assertEqual(len(data["clubs.json"]["clubs"]),130)
        self.assertEqual(data["manifest.json"]["approved_results"],54)
        self.assertFalse(data["ranking.json"]["publication_authorized"])
        self.assertEqual(data["ranking.json"]["ranking"],[])
