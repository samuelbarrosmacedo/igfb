"""Reprodução dos dados normalizados e limites documentais de 2017."""
from copy import deepcopy
from pathlib import Path
from runpy import run_path
from unittest import TestCase
import json
EVIDENCE=Path(__file__).resolve().parents[1]/"docs"/"evidence"
VERIFY=run_path(str(EVIDENCE/"verificar_descensos_2017.py"))["validate"]
DATA=json.loads((EVIDENCE/"serie-c-descensos-2017-recibo.json").read_text(encoding="utf-8"))
class T(TestCase):
    def test_replay(self):
        self.assertTrue(VERIFY(DATA))
    def reject(self,f):
        d=deepcopy(DATA)
        f(d)
        with self.assertRaises(ValueError): VERIFY(d)
    def test_duplicate_match(self):
        self.reject(lambda d:d["matches"].__setitem__(0,d["matches"][1]))
    def test_wrong_wo(self):
        self.reject(lambda d:d["matches"][next(i for i,r in enumerate(d["matches"]) if r[0]==809397)].__setitem__(8,0))
    def test_wrong_group_position(self):
        self.reject(lambda d:d["standings"]["B"][8].__setitem__("position",8))
    def test_invented_full_match(self):
        self.reject(lambda d:d.__setitem__("rsssf_played_matches_agree",180))
    def test_false_acceptance(self):
        self.reject(lambda d:d.__setitem__("accepted_results",4))
    def test_source_mismatch(self):
        self.reject(lambda d:d["source_file_hashes"].clear())
    def test_false_destination(self):
        self.reject(lambda d:d["c_to_d"][0].__setitem__("destination_matches",0))
