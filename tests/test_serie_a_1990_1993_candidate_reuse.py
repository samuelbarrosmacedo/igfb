"""Revalidate candidate receipts from PRs 299–301 against the current catalog."""
import json
from pathlib import Path
from runpy import run_path
from unittest import TestCase
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/evidence"
YEARS = (1990, 1991, 1993)
CATALOG = {c["id"]: c["state"] for c in json.loads(
    (ROOT / "config/observatory.json").read_text(encoding="utf8"))["clubs"]}


class CandidateReuseTests(TestCase):
    def test_receipts_against_current_catalog(self):
        for year in YEARS:
            with self.subTest(year=year):
                replay = run_path(str(EVIDENCE / f"verificar_colocacoes_{year}.py"))["replay"]
                with ZipFile(EVIDENCE / "rsssf-serie-a-1971-2025.zip") as archive:
                    raw = archive.read(f"br{year}.bin")
                expected = json.loads((EVIDENCE / f"serie-a-colocacoes-{year}-recibo.json").read_text(encoding="utf8"))
                actual = json.loads(json.dumps(replay(raw, CATALOG)))
                self.assertEqual(actual, expected)
                self.assertEqual(actual["scope"], "candidate_only")
                self.assertFalse(actual["ranking_authorized"])
                self.assertEqual(actual["approved_results"], 0)
                self.assertEqual([c["position"] for c in actual["candidates"]], [3, 4])

    def test_tampering_and_missing_identities(self):
        for year in YEARS:
            with self.subTest(year=year):
                replay = run_path(str(EVIDENCE / f"verificar_colocacoes_{year}.py"))["replay"]
                with ZipFile(EVIDENCE / "rsssf-serie-a-1971-2025.zip") as archive:
                    raw = archive.read(f"br{year}.bin")
                with self.assertRaises(ValueError):
                    replay(raw + b" ", CATALOG)
                with self.assertRaises(ValueError):
                    replay(raw, {})
