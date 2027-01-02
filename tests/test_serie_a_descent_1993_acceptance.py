import copy
import json
import unittest
from zipfile import ZipFile

from igfb_agent.m07_accepted_results_audit import audit_batch
from igfb_agent.public_export import build_public_data
from igfb_agent.scoring import Result
from igfb_agent.serie_a_descent_1993_acceptance import (
    AID, ARCHIVE, RECEIPT, ROOT, load_accepted_a_b_1993, reconcile, review_a_1993, review_a_1994,
)


class Relegation1993Tests(unittest.TestCase):
    def test_eight_relegated_and_no_duplicate_suspension(self):
        actual = load_accepted_a_b_1993()
        self.assertEqual(len(actual), 8)
        clubs = {r.club for r in actual}
        self.assertEqual(clubs, {"ceara", "santa_cruz", "goias", "fortaleza", "america_mg", "coritiba",
                                 "athletico_pr", "desportiva_es"})
        self.assertTrue(all((r.year, r.outcome, r.evidence_id, r.approved) == (1993, "relegated", AID, True)
                            for r in actual))
        champion = Result("palmeiras", 1993, "brasileirao", "champion", "ev", True, "brasileirao:1993")
        self.assertEqual(audit_batch([champion], actual, clubs | {"palmeiras"})["internal_approved"], 8)
        with self.assertRaisesRegex(ValueError, "oito clubes"):
            audit_batch([champion], actual[:7], clubs | {"palmeiras"})

    def test_presence_exception_and_protected_clubs_cannot_be_fabricated(self):
        with ZipFile(ROOT / ARCHIVE) as ar:
            a93, a94 = (ar.read(f"br{y}.bin") for y in (1993, 1994))
        b94, b96 = ((ROOT / f"docs/evidence/rsssf-serie-b-{y}-original.bin").read_bytes() for y in (1994, 1996))
        a = review_a_1993()["participants"]
        b = review_a_1994()["participants"]
        c = {x["id"]: x["state"] for x in json.loads((ROOT / "config/observatory.json").read_bytes())["clubs"]}
        packet = json.loads((ROOT / RECEIPT).read_bytes())
        exception = next(x for x in packet["observed"] if x["club"] == "América-MG")
        self.assertEqual((exception["b_1994_group"], exception["b_1996_confirmed"]), (None, True))
        altered = copy.deepcopy(packet)
        next(x for x in altered["observed"] if x["club"] == "América-MG")["b_1994_group"] = "C"
        with self.assertRaisesRegex(ValueError, "Recibo altera"):
            reconcile(altered, a93, a94, b94, b96, a, b, c)
        with self.assertRaisesRegex(ValueError, "elenco da Série A"):
            reconcile(packet, a93, a94, b94, b96, a, b[:-1], c)
        with self.assertRaisesRegex(ValueError, "Acervo"):
            reconcile(packet, a93, a94, b94, b96[:-3], a, b, c)

    def test_desportiva_ficha_editorial_and_public_baseline(self):
        data = build_public_data(generated_at="2026-12-12T19:30:00Z")
        cards = {r["id"]: r for r in data["clubs.json"]["clubs"]}
        new = cards["desportiva_es"]
        self.assertEqual((len(cards), new["state"], new["city"], new["crest"], new["score"], new["relegations"]),
                         (178, "ES", "Cariacica", None, None, None))
        self.assertEqual(data["manifest.json"]["approved_results"], 54)
        self.assertEqual(data["ranking.json"]["ranking"], [])
        self.assertIs(data["ranking.json"]["publication_authorized"], False)
