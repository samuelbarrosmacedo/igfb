import json
import unittest
from zipfile import ZipFile
from igfb_agent.serie_a_relegation_exception_1992 import (
    ROOT, ARCHIVE, RECEIPT, build_exception, reconcile, review_1992, review_1993,
)
from igfb_agent.m07_closure_matrix import build_matrix
from igfb_agent.m07_accepted_results_audit import _recognized_outcome
from igfb_agent.scoring import Result

class RelegationException1992Tests(unittest.TestCase):
    def test_documentary_zero_and_matrix(self):
        self.assertEqual(build_exception(),{"year":1992,"retained":20,"added":12,"effective_descents":0})
        # An inferred relegation of either club is not an accepted result.
        for club in ("nautico","paysandu"):
            self.assertFalse(_recognized_outcome(Result(club,1992,"relegation_a_b","relegated","fake",True,"relegation_a_b:1992")))
        matrix=build_matrix()
        row=next(x for x in matrix["families"] if x["id"]=="relegation_a_b")
        self.assertIn("em 1992, 0 descensos efetivos",row["coverage"])
        self.assertFalse(matrix["ranking_authorized"])

    def test_membership_and_sources_guarded(self):
        packet=json.loads((ROOT/RECEIPT).read_bytes())
        x,y=review_1992(1992)["participants"],review_1993()["participants"]
        with ZipFile(ROOT/ARCHIVE) as ar:
            a,b=(ar.read(f"br{yr}.bin") for yr in (1992,1993))
        with self.assertRaisesRegex(ValueError,"participantes"):
            reconcile(packet,a,b,x,[r for r in y if r["match_name"]!="Náutico"])
        packet["sources"]["institutional_retrospective"]="https://example.invalid"
        with self.assertRaisesRegex(ValueError,"Fontes"):
            reconcile(packet,a,b,x,y)
