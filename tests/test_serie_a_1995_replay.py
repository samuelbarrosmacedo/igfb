"""Replay da evidência arquivada de 1995 e rejeição de alterações."""
import json
from pathlib import Path
from runpy import run_path
from unittest import TestCase
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs" / "evidence"
VERIFY = run_path(str(EVIDENCE / "verificar_totais_1995.py"))["verify"]
with ZipFile(EVIDENCE / "rsssf-serie-a-1971-2025.zip") as archive:
    RAW = archive.read("br1995.bin")


class TestSerieA1995Replay(TestCase):
    def test_replay_matches_receipt(self):
        expected = json.loads((EVIDENCE / "serie-a-1995-campanha-recibo.json").read_text(encoding="utf-8"))
        actual = json.loads(json.dumps(VERIFY(RAW)))
        self.assertEqual(actual, expected)
        self.assertEqual(actual["unique_matches"], 49)
        self.assertFalse(actual["organizer_classification_verified"])

    def test_tampered_original(self):
        with self.assertRaises(ValueError):
            VERIFY(RAW + b" ")

    def test_wrong_identity(self):
        with self.assertRaises(ValueError):
            VERIFY(RAW, {"Cruzeiro": ("RS", 3), "Fluminense": ("RJ", 4)})

    def test_missing_identity(self):
        with self.assertRaises(ValueError):
            VERIFY(RAW, {"Cruzeiro": ("MG", 3)})
