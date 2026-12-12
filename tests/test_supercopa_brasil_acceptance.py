from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from igfb_agent.supercopa_brasil_acceptance import ARCHIVE, ARCHIVE_2025, ROOT, load_accepted_supercopa_brasil, read_archive


class SupercopaBrasilAcceptanceTests(unittest.TestCase):
    def test_canonical_pair_and_scope(self):
        rows = load_accepted_supercopa_brasil()
        results = {(r.year, r.outcome): r.club for r in rows}
        self.assertEqual(len(results), 16)
        self.assertEqual(results[1990, "champion"], "gremio")
        self.assertEqual(results[1990, "runner_up"], "vasco")
        self.assertEqual(results[2024, "champion"], "sao_paulo")
        self.assertEqual(results[2024, "runner_up"], "palmeiras")
        self.assertTrue(all(r.approved and r.edition_id == f"supercopa:{r.year}" for r in rows))
        self.assertEqual(results[2025, "champion"], "flamengo")
        self.assertEqual(results[2025, "runner_up"], "botafogo")
        self.assertFalse(any(r.year >= 2026 for r in rows))
        self.assertEqual({r.evidence_id for r in rows if r.year == 2025}, {Path(ARCHIVE_2025).stem})

    def test_original_uses_league_first_not_champion_first(self):
        rows = read_archive((ROOT / ARCHIVE).read_bytes())
        self.assertEqual(rows[1990][2], ((2, 0), (0, 0)))
        self.assertEqual(rows[2024][3], (4, 2))

    def test_modified_original_fails_even_when_rows_are_unchanged(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            (root / ARCHIVE).parent.mkdir(parents=True)
            (root / ARCHIVE).write_bytes((ROOT / ARCHIVE).read_bytes() + b"\n")
            (root / ARCHIVE_2025).write_bytes((ROOT / ARCHIVE_2025).read_bytes())
            (root / "config").mkdir()
            (root / "config/observatory.json").write_bytes((ROOT / "config/observatory.json").read_bytes())
            with self.assertRaisesRegex(ValueError, "hash divergente"):
                load_accepted_supercopa_brasil(root)

    def test_independent_archive_comparison_rejects_changed_documentary_result(self):
        from igfb_agent.supercopa_brasil_documentary import build_supercopa_brasil
        data = build_supercopa_brasil()
        data["editions"][0]["legs"] = ((3, 0), (0, 0))
        with patch("igfb_agent.supercopa_brasil_acceptance.build_supercopa_brasil", return_value=data):
            with self.assertRaisesRegex(ValueError, "divergem"):
                load_accepted_supercopa_brasil()
