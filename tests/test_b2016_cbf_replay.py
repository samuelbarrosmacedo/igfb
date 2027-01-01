from copy import deepcopy
import json
from pathlib import Path
from runpy import run_path
from unittest import TestCase
E=Path(__file__).resolve().parents[1]/"docs"/"evidence"
V=run_path(str(E/"verificar_b2016_cbf.py"))["validate"]
D=json.loads((E/"serie-b-2016-cbf-replay.json").read_text(encoding="utf-8"))
class TestB2016(TestCase):
    def test_replay(self):
        self.assertTrue(V(D))
    def reject(self,f):
        x=deepcopy(D);f(x)
        with self.assertRaises(ValueError):V(x)
    def test_duplicate(self):
        self.reject(lambda x:x["matches"].__setitem__(0,x["matches"][1]))
    def test_tamper(self):
        self.reject(lambda x:x["matches"][0].__setitem__(7,99))
    def test_omitted_fgf_conflict(self):
        self.reject(lambda x:x["standings"][-2].__setitem__("fgf",x["standings"][-2]["values"]))
    def test_total_conflict(self):
        self.reject(lambda x:x.__setitem__("fgf_reported_total_goals",894))
    def test_promotion(self):
        self.reject(lambda x:x.__setitem__("accepted_results",4))
    def test_wrong_round(self):
        self.reject(lambda x:x["sources"][0]["match_ids"].clear())
    def test_wrong_identity(self):
        self.reject(lambda x:x["standings"][-2].__setitem__("cbf_id",20012))
