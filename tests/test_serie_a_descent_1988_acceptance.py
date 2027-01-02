import copy
import json
import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_descent_1988_acceptance import (
    AID, ARCHIVE, RECEIPT, ROOT, load_accepted_a_b_1988, reconcile,
)


class Relegation1988Tests(unittest.TestCase):
    def test_four_effective_descents_only(self):
        rows = load_accepted_a_b_1988()
        self.assertEqual(len(rows), 4)
        self.assertEqual({r.club for r in rows}, {"bangu", "santa_cruz", "criciuma", "america_gb"})
        self.assertTrue(all((r.year, r.outcome, r.evidence_id, r.approved) == (1988, "relegated", AID, True)
                            for r in rows))

    def test_receipt_and_homonyms(self):
        with ZipFile(ROOT / ARCHIVE) as ar:
            a = ar.read("br1988.bin")
        b = (ROOT / "docs/evidence/rsssf-serie-b-1989-original.bin").read_bytes()
        p = json.loads((ROOT / RECEIPT).read_bytes())
        catalogue = {x["id"]: x["state"] for x in json.loads((ROOT / "config/observatory.json").read_bytes())["clubs"]}
        self.assertEqual([x["second_level_group"] for x in p["observed"]], ["L", "F", "Q", "L"])
        fake = copy.deepcopy(p)
        fake["observed"][-1]["club_id"] = "america_mg"
        with self.assertRaisesRegex(ValueError, "Recibo altera"):
            reconcile(fake, a, b, catalogue)
        with self.assertRaisesRegex(ValueError, "Acervos"):
            reconcile(p, a, b[:-1], catalogue)
        wrong_state = catalogue | {"america_gb": "MG"}
        with self.assertRaisesRegex(ValueError, "Identidade estadual"):
            reconcile(p, a, b, wrong_state)

    def test_america_rj_card_not_a_public_result(self):
        d = build_public_data(generated_at="2026-12-12T19:36:00Z")
        cards = {r["id"]: r for r in d["clubs.json"]["clubs"]}
        card = cards["america_gb"]
        self.assertEqual((len(cards), card["state"], card["city"], card["crest"], card["score"], card["relegations"]),
                         (156, "RJ", "Rio de Janeiro", None, None, None))
        self.assertIn("america_mg", cards)
        self.assertEqual(d["manifest.json"]["approved_results"], 54)
        self.assertEqual(d["ranking.json"]["ranking"], [])
        self.assertIs(d["ranking.json"]["publication_authorized"], False)
