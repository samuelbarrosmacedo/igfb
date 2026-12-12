from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from igfb_agent.public_export import build_public_data
from igfb_agent.world_champion_registry_acceptance import (
    INSTITUTIONAL, ROOT, _verified_receipt, capture_institutional_receipt, load_canonical_world_titles,
)


class WorldChampionRegistryAcceptanceTest(unittest.TestCase):
    def test_replay_preserves_form_and_publication(self):
        opts = {"current_year": 2026, "commit_sha": "a"*40, "generated_at": "2026-12-12T12:30:00Z"}
        before = build_public_data(**opts)
        rows = load_canonical_world_titles()
        self.assertEqual(Counter(r.competition for r in rows), {"world_classic": 4, "world_fifa_annual": 4})
        self.assertEqual(len({r.edition_id for r in rows}), 8)
        self.assertTrue(all(r.approved and r.outcome == "champion" for r in rows))
        self.assertEqual([r.edition_id for r in rows if r.year == 2000], ["mundial_fifa:2000"])
        self.assertEqual(sum(len(r["fact_sha256"]) for r in _verified_receipt(ROOT).values()), 8)
        self.assertEqual(before, build_public_data(**opts))
        self.assertIs(before["ranking.json"]["publication_authorized"], False)

    def test_nonconfirmation_in_a_new_capture_is_rejected(self):
        with TemporaryDirectory() as t:
            for key in INSTITUTIONAL:
                (Path(t) / key).write_text("<p>documento sem os fatos</p>")
            with self.assertRaisesRegex(ValueError, "Trecho de fato não confirmado"):
                capture_institutional_receipt(t)
