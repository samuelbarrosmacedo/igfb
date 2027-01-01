from copy import deepcopy
import json
from pathlib import Path
from runpy import run_path
from unittest import TestCase
E=Path(__file__).resolve().parents[1]/"docs"/"evidence"
V=run_path(str(E/"verificar_c2016_cbf.py"))["validate"]
D=json.loads((E/"serie-c-2016-cbf-replay.json").read_text(encoding="utf-8"))
O=json.loads((E/"serie-b-c-descensos-2016-recibo.json").read_text(encoding="utf-8"))
class TestC2016(TestCase):
    def test_replay(self):
        self.assertTrue(V(D,O))
    def reject(self,f):
        x=deepcopy(D);f(x)
        with self.assertRaises(ValueError):V(x,O)
    def test_wrong_external_identity(self):
        self.reject(lambda x:x["candidate_cbf_ids"].__setitem__("River/PI",20022))
    def test_wrong_placar(self):
        self.reject(lambda x:x["matches"][0].__setitem__(8,99))
    def test_wrong_round(self):
        self.reject(lambda x:x["sources"][0]["match_ids"].clear())
    def test_promotion(self):
        self.reject(lambda x:x.__setitem__("origin_table_verified",True))
    def test_substitution(self):
        self.reject(lambda x:x["withdrawal"].__setitem__("actual_destination_games",6))
