from collections import Counter
import unittest

from igfb_agent.copa_do_brasil_2016_2020_final_acceptance import (
    DIGEST, EVIDENCE_ID, ROOT, YEARS, decode_finals, resolve_2017,
    load_documentary_accepted_copa_do_brasil_2016_2020,
)


class Copa2016To2020Tests(unittest.TestCase):
    def setUp(self):
        self.raw = (ROOT / "docs/evidence" / f"{EVIDENCE_ID}.bin").read_bytes()
        self.finals = decode_finals(self.raw, years=YEARS, digest=DIGEST)

    def test_both_finalists_per_edition(self):
        rows = load_documentary_accepted_copa_do_brasil_2016_2020()
        self.assertEqual(Counter(r.year for r in rows), dict.fromkeys(YEARS, 2))
        self.assertEqual(Counter(r.outcome for r in rows), {"champion": 5, "runner_up": 5})

    def test_dated_source_resolves_reversed_order_and_penalty_orientation(self):
        self.assertEqual(self.finals[2017][1], [[0, 0], [1, 1]])
        fixed = resolve_2017(self.finals, self.raw.decode())[2017]
        self.assertEqual(fixed, (["cruzeiro", "flamengo"], [[1, 1], [0, 0]], [5, 3]))

    def test_disagreement_beyond_order_rejected(self):
        with self.assertRaisesRegex(ValueError, "além da ordem"):
            resolve_2017(self.finals, self.raw.decode().replace("[3-5pen]", "[4-5pen]"))

    def test_undated_source_rejected(self):
        with self.assertRaisesRegex(ValueError, "ausentes ou duplicadas"):
            resolve_2017(self.finals, self.raw.decode().replace("(07/09)", ""))
