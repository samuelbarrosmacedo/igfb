import copy
import json
import sys
import unittest
from pathlib import Path

BASE=Path(__file__).resolve().parents[1]/'docs'/'evidence'
sys.path.insert(0,str(BASE))
from verificar_classificacoes_cbf_2015_2017 import verify

class ArchiveEvidenceTest(unittest.TestCase):
    def setUp(self):
        self.receipt=json.loads((BASE/'classificacoes-cbf-2015-2017-recibo.json').read_text())
        self.candidates=json.loads((BASE/'descensos-b-c-c-d-2015-candidatos.json').read_text())
    def test_six_original_classifications_and_destinations(self):
        self.assertTrue(verify(self.receipt,self.candidates))
    def test_wrong_candidate(self):
        self.candidates['rows'][0]['club']='Other'
        with self.assertRaises(ValueError):verify(self.receipt,self.candidates)
    def test_missing_group(self):
        self.receipt['standings']['c2015'][0]['group']='B'
        with self.assertRaises(ValueError):verify(self.receipt,self.candidates)
    def test_duplicated_candidate(self):
        self.receipt['prior_candidates_2016_2017'][1]=copy.deepcopy(self.receipt['prior_candidates_2016_2017'][0])
        with self.assertRaises(ValueError):verify(self.receipt,self.candidates)
    def test_false_points_without_sanction(self):
        self.receipt['standings']['c2016'][16]['values'][0]=22
        with self.assertRaises(ValueError):verify(self.receipt,self.candidates)
    def test_source_changed(self):
        self.receipt['sources']['b2015a']['sha256']='0'*64
        with self.assertRaises(ValueError):verify(self.receipt,self.candidates)
    def test_incomplete_destination(self):
        self.receipt['d2016_destination_matches'].pop()
        with self.assertRaises(ValueError):verify(self.receipt,self.candidates)
    def test_false_acceptance(self):
        self.receipt['accepted_results']=24
        with self.assertRaises(ValueError):verify(self.receipt,self.candidates)
