from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from igfb_agent.recopa_final_acceptance import ARCHIVE, ROOT, load_accepted_recopa_finals, reconcile
from igfb_agent.recopa_finals_documentary import build_recopa_finals
from igfb_agent.recopa_historical_documentary import build_historical_recopa


class RecopaFinalAcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.raw = (ROOT / ARCHIVE).read_bytes()
        self.historical, self.modern = build_historical_recopa(), build_recopa_finals()
        self.catalog = json.loads((ROOT / "config/observatory.json").read_text())

    def test_edition_scope_and_brazilian_roles(self):
        rows = load_accepted_recopa_finals()
        saved = {(r.year, r.club, r.outcome) for r in rows}
        self.assertEqual(len(saved), 25)
        self.assertEqual(len({r.edition_id for r in rows}), 21)
        self.assertEqual(sum(r.outcome == "champion" for r in rows), 13)
        self.assertIn((1998, "cruzeiro", "champion"), saved)
        self.assertIn((2013, "sao_paulo", "runner_up"), saved)
        self.assertIn((2022, "athletico_pr", "runner_up"), saved)
        self.assertNotIn(1991, {r.year for r in rows})
        self.assertNotIn(2026, {r.year for r in rows})
        self.assertTrue(all(r.approved and r.competition == "recopa" for r in rows))

    def test_rejects_altered_snapshot_and_penalties(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / ARCHIVE
            path.parent.mkdir(parents=True)
            path.write_bytes(self.raw + b" ")
            with self.assertRaisesRegex(ValueError, "Hash"):
                load_accepted_recopa_finals(tmp)
        altered = deepcopy(self.modern)
        next(e for e in altered["editions"] if e["year"] == 2021)["penalties"] = (3, 4)
        with self.assertRaisesRegex(ValueError, "divergem"):
            reconcile(self.raw, self.historical, altered, self.catalog)

    def test_rejects_invented_match_and_mislabeled_shared_games(self):
        altered = deepcopy(self.historical)
        altered["awarded_edition"]["runner_up"] = "Cruzeiro"
        with self.assertRaisesRegex(ValueError, "1991"):
            reconcile(self.raw, altered, self.modern, self.catalog)
        altered = deepcopy(self.historical)
        next(e for e in altered["played_editions"] if e["afa_label"] == 1998)["played_year"] = 1998
        with self.assertRaisesRegex(ValueError, "1998"):
            reconcile(self.raw, altered, self.modern, self.catalog)
