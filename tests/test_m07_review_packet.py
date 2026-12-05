import re
import unittest
from pathlib import Path

from igfb_agent.m07_documentary_summary import build_summary
from igfb_agent.m07_review_packet import render_packet


class M07ReviewPacketTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = build_summary()

    def test_checked_in_packet_matches_summary_and_links_exist(self):
        packet = Path(__file__).resolve().parents[1] / "docs/evidence/DOSSIE_REVISAO_M07.md"
        text = render_packet(self.summary)
        self.assertEqual(text, packet.read_text(encoding="utf-8"))
        for link in re.findall(r"\]\(([^)]+\.md)\)", text):
            with self.subTest(link=link):
                self.assertTrue((packet.parent / link).is_file())

    def test_only_documentary_state_with_no_ranking_can_render(self):
        with self.assertRaises(ValueError):
            render_packet({**self.summary, "scope": "production_scoring"})
        for key, value in (("ranking_authorized", True), ("ranked_entries", 1)):
            public = {**self.summary["public_baseline"], key: value}
            with self.subTest(key=key), self.assertRaises(ValueError):
                render_packet({**self.summary, "public_baseline": public})


if __name__ == "__main__":
    unittest.main()
