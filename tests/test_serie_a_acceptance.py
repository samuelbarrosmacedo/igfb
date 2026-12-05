import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from igfb_agent.serie_a_acceptance import ARCHIVE, BATCH, REVIEW, ROOT, load_accepted_champions, sensitivity_report
from igfb_agent.public_export import build_public_data, export_public_data, verify_public_data


class SerieAAcceptanceTests(unittest.TestCase):
    def test_ledger_covers_only_reviewed_champions(self):
        results = load_accepted_champions()
        self.assertEqual(len(results), 54)
        self.assertEqual({r.year for r in results}, set(range(1971, 2026)) - {1987})
        self.assertTrue(all(r.approved and r.outcome == "champion" for r in results))
        self.assertEqual(results[-1].club, "flamengo")

    def test_sensitivity_quantifies_scope_and_does_not_resolve_1987(self):
        result = sensitivity_report(load_accepted_champions())
        self.assertEqual(result["weights"], [360, 450, 540])
        self.assertEqual(result["clubs_with_approved_titles"], 16)
        self.assertEqual(result["positions_changed_from_weight_only"], 0)
        self.assertTrue(result["1987_not_counted"])
        self.assertFalse(result["ranking_authorized"])

    def test_tampering_and_duplicate_edition_rejected(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel in (ARCHIVE, REVIEW, BATCH, "config/evidence_inventory.json",
                        "config/historical_source_leads.json", "config/observatory.json"):
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / rel, root / rel)
            self.assertEqual(len(load_accepted_champions(root)), 54)
            batch_path = root / BATCH
            batch = json.loads(batch_path.read_text())
            changed = dict(batch)
            changed["decisions"] = [batch["decisions"][0], *batch["decisions"][:-1]]
            batch_path.write_text(json.dumps(changed))
            with self.assertRaisesRegex(ValueError, "duplicada"):
                load_accepted_champions(root)
            batch_path.write_text(json.dumps(batch))
            (root / REVIEW).write_text("Lista diferente.")
            with self.assertRaisesRegex(ValueError, "não corresponde"):
                load_accepted_champions(root)

    def test_public_count_matches_individual_editions_not_ranking(self):
        data = build_public_data()
        counts = [data[name]["approved_results"] for name in
                  ("manifest.json", "coverage.json", "project-status.json")]
        self.assertEqual(counts, [54] * 3)
        self.assertIsNone(next(x for x in data["editions.json"]["editions"] if x["year"] == 1987)["champion"])
        self.assertEqual(data["ranking.json"]["ranking"], [])
        self.assertFalse(data["ranking.json"]["publication_authorized"])
        with TemporaryDirectory() as tmp:
            export_public_data(tmp)
            self.assertTrue(verify_public_data(tmp))
