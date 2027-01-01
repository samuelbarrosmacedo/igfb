"""Verifica a consistência de recibos normalizados; o replay de bytes exige as fontes."""
from copy import deepcopy
from pathlib import Path
from runpy import run_path
from unittest import TestCase
import json

ROOT=Path(__file__).resolve().parents[1]
EVIDENCE=ROOT/"docs"/"evidence"
VALIDATE=run_path(str(EVIDENCE/"verificar_descensos_2016.py"))["validate_receipt"]
RECEIPT=json.loads((EVIDENCE/"serie-b-c-descensos-2016-recibo.json").read_text(encoding="utf-8"))

class TestSerie2016Replay(TestCase):
    def test_replay(self):
        self.assertTrue(VALIDATE(RECEIPT))

    def verify_rejected(self, mutator):
        d=deepcopy(RECEIPT)
        mutator(d)
        with self.assertRaises(ValueError):
            VALIDATE(d)

    def test_duplicate_match(self):
        self.verify_rejected(lambda d:d["c_2016_matches"].__setitem__(0,d["c_2016_matches"][1]))

    def test_missing_catalogue(self):
        self.verify_rejected(lambda d:d["missing_catalogue_ids"].clear())

    def test_false_acceptance(self):
        self.verify_rejected(lambda d:d.__setitem__("accepted_results",8))

    def test_invented_fgf_agreement(self):
        self.verify_rejected(lambda d:d["b_to_c"][2].__setitem__("fgf",d["b_to_c"][2]["rsssf"]))

    def test_substitute_is_not_relegated(self):
        self.verify_rejected(lambda d:d["c_to_d"][3].__setitem__("club","Ituano/SP"))

    def test_withdrawal_not_actual_participation(self):
        self.verify_rejected(lambda d:d["c_to_d"][3].__setitem__("destination_matches",6))

    def test_changed_penalty(self):
        self.verify_rejected(lambda d:d["mogi_points"].__setitem__("reported_after_penalty",14))
