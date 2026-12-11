from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from igfb_agent.world_champion_acceptance import ROWS, load_accepted_world_titles


class WorldChampionAcceptanceTest(unittest.TestCase):
    def test_finite_two_format_batch(self):
        rows = load_accepted_world_titles()
        self.assertEqual(Counter(r["competition"] for r in rows),
                         {"world_classic": 4, "world_fifa_annual": 4})
        self.assertTrue(all(r["state"] == "accepted_documentary_internal" for r in rows))
        self.assertNotIn("intercontinental:2000", {r["edition_id"] for r in rows})
        row = next(r for r in rows if r["edition_id"] == "mundial_fifa:2000")
        self.assertEqual((row["club_id"], row["opponent"], row["score"], row["penalties"]),
                         ("corinthians", "Vasco da Gama", (0, 0), (4, 3)))

    def test_duplicate_wrong_identity_and_missing_are_rejected(self):
        for rows in (ROWS + ROWS[:1], ROWS[:-1], (("intercontinental:1981", "gremio", *ROWS[0][2:]), *ROWS[1:])):
            with self.subTest(rows=len(rows)), self.assertRaises(ValueError):
                load_accepted_world_titles(rows=rows)

    def test_two_copies_of_one_source_do_not_pass(self):
        row = (*ROWS[0][:6], ROWS[0][5], *ROWS[0][7:])
        with self.assertRaisesRegex(ValueError, "arquivo independente"):
            load_accepted_world_titles(rows=(row, *ROWS[1:]))

    def test_tampered_source_bytes_do_not_pass(self):
        with TemporaryDirectory() as tmp:
            (Path(tmp) / "rsssf").write_bytes(b"mistaken snapshot")
            with self.assertRaisesRegex(ValueError, "Hash da fonte divergente"):
                load_accepted_world_titles(source_dir=tmp)
