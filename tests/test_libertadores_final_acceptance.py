import unittest
from igfb_agent.libertadores_final_acceptance import (
    ARCHIVE, ROOT, decode_finals, load_documentary_accepted_libertadores_finals, reconcile_finals,
)
from igfb_agent.libertadores_final_review import build_review


class LibertadoresFinalAcceptanceTests(unittest.TestCase):
    def test_five_champions_four_brazilian_runners_up(self):
        results = load_documentary_accepted_libertadores_finals()
        self.assertEqual(len(results), 9)
        self.assertTrue(all(r.approved for r in results))
        self.assertEqual([(r.year, r.club) for r in results if r.outcome == "champion"],
                         [(2021, "palmeiras"), (2022, "flamengo"), (2023, "fluminense"),
                          (2024, "botafogo"), (2025, "flamengo")])
        self.assertEqual({r.year for r in results if r.outcome == "runner_up"}, {2021, 2022, 2024, 2025})

    def test_rejects_changed_archive(self):
        with self.assertRaisesRegex(ValueError, "Hash"):
            decode_finals((ROOT / ARCHIVE).read_bytes() + b"\n")

    def test_rejects_conflicting_final(self):
        rows = decode_finals((ROOT / ARCHIVE).read_bytes())
        rows[2022] = ("Flamengo", [2, 0], "Athletico-PR", False)
        with self.assertRaisesRegex(ValueError, "divergem: 2022"):
            reconcile_finals(build_review(), rows)
