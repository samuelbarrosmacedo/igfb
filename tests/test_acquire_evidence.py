import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from igfb_agent.acquire_evidence import ROOT, archive_source, MAX_BYTES
from igfb_agent.evidence_reconciliation import reconcile_evidence

URL = "https://www.cbf.com.br/noticias/fixture"
DATA = b"<html><body>Fixture sintetica</body></html>"
NOW = datetime(2026, 12, 4, tzinfo=timezone.utc)


def candidates():
    return [{"source_id": "fixture", "source_url": URL,
             "year": year, "edition_id": f"brasileirao:{year}",
             "status": "candidate_requires_review", "approved": False}
            for year in (1971, 2025)]


def fetch(url):
    return DATA, "text/html", url


class AcquireEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def collect(self, **kwargs):
        return archive_source("fixture", self.root, **{
            "allow_local_copy": True, "candidates": candidates(),
            "fetch": fetch, "now": NOW, **kwargs})

    def test_archive_real_bytes_and_reconcile(self):
        result = self.collect()
        self.assertEqual(result["new_entries"], 2)
        self.assertEqual(result["unique_documents"], 1)
        self.assertEqual(result["seasons_with_archives"], 2)
        self.assertEqual(result["approved_results"], 0)
        inventory = json.loads((self.root / "evidence_inventory.json").read_text())
        self.assertEqual(len(list((self.root / "documents").iterdir())), 1)
        self.assertEqual((self.root / inventory["evidence"][0]["file"]).read_bytes(), DATA)
        self.assertTrue(all(e["approved"] is False for e in inventory["evidence"]))
        result = reconcile_evidence(candidates=candidates(), root=self.root,
                                    inventory_path=self.root / "evidence_inventory.json")
        self.assertEqual(result["archived_candidate_count"], 2)
        self.assertEqual(result["approved_results"], 0)

    def test_repeat_is_idempotent(self):
        self.collect()
        before = (self.root / "evidence_inventory.json").read_bytes()
        self.assertEqual(self.collect()["new_entries"], 0)
        self.assertEqual((self.root / "evidence_inventory.json").read_bytes(), before)

    def test_new_bytes_preserve_old_version(self):
        self.collect()
        result = self.collect(fetch=lambda url: (DATA + b" ", "text/html", url))
        self.assertEqual(result["unique_documents"], 2)
        self.assertEqual(result["verified_archives"], 4)

    def test_without_permission(self):
        with self.assertRaises(ValueError):
            self.collect(allow_local_copy=False)
        self.assertFalse((self.root / "evidence_inventory.json").exists())

    def test_checkout_is_rejected(self):
        with self.assertRaises(ValueError):
            archive_source("fixture", ROOT, allow_local_copy=True, candidates=candidates(), fetch=fetch)

    def test_unknown_source(self):
        with self.assertRaises(ValueError):
            archive_source("absent", self.root, allow_local_copy=True, candidates=candidates(), fetch=fetch)

    def test_wrong_destination(self):
        with self.assertRaises(ValueError):
            self.collect(fetch=lambda url: (DATA, "text/html", "https://example.com/noticias/fixture"))

    def test_invalid_body_and_type(self):
        for payload in [(b"", "text/html", URL), (b"x" * (MAX_BYTES + 1), "text/html", URL),
                        (b"not html", "text/html", URL), (DATA, "image/png", URL),
                        (DATA, "application/pdf", URL)]:
            with self.subTest(media=payload[1], size=len(payload[0])):
                with self.assertRaises(ValueError):
                    self.collect(fetch=lambda url: payload)
        self.assertFalse((self.root / "evidence_inventory.json").exists())

    def test_tampered_existing_document(self):
        self.collect()
        next((self.root / "documents").iterdir()).write_bytes(b"tampered")
        with self.assertRaises(ValueError):
            self.collect()

    def test_naive_timestamp_is_rejected(self):
        with self.assertRaises(ValueError):
            self.collect(now=NOW.replace(tzinfo=None))


if __name__ == "__main__":
    unittest.main()
