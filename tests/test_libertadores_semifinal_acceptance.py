import copy
import json
import unittest
from dataclasses import replace
from zipfile import ZipFile
from igfb_agent.libertadores_semifinal_acceptance import (
    ARCHIVE, RECEIPT, ROOT, EXPECTED, ARCHIVE_YEARS, evidence_id,
    reconcile, load_accepted_libertadores_knockout_eliminations, recognized_knockout_elimination,
)
from igfb_agent.libertadores_semifinal_documentary import build_semifinal_review
from igfb_agent.libertadores_semifinal_archive import replay
from igfb_agent.m07_accepted_results_audit import audit_batch


class LibertadoresSemifinalAcceptanceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_semifinal_review()
        cls.rec = json.loads((ROOT/"docs/evidence"/RECEIPT).read_text())
        with ZipFile(ROOT/"docs/evidence"/ARCHIVE) as z:
            cls.raw = {y:z.read(f"{evidence_id(y)}.bin") for y in ARCHIVE_YEARS}
        cls.ids = {c["id"] for c in json.loads((ROOT/"config/observatory.json").read_text())["clubs"]}

    def test_exact_scope(self):
        rows=load_accepted_libertadores_knockout_eliminations()
        self.assertEqual({(x.year,x.club) for x in rows}, {(y,c) for y,clubs in EXPECTED.items() for c in clubs})
        self.assertEqual(len(rows),19)
        self.assertTrue(all(recognized_knockout_elimination(x) for x in rows))
        self.assertFalse(recognized_knockout_elimination(replace(rows[0],evidence_id="unknown")))
        self.assertFalse(recognized_knockout_elimination(replace(rows[0],club="palmeiras")))

    def test_reject_modified_archive_and_wrong_hash(self):
        raw=dict(self.raw);raw[1989]+=b" "
        with self.assertRaises(ValueError):
            reconcile(self.rec,self.report,raw,self.ids)
        for field in ("sha256","credit","url"):
            with self.subTest(field=field):
                rec=copy.deepcopy(self.rec);rec["sources"][1][field]="wrong"
                with self.assertRaises(ValueError):
                    reconcile(rec,self.report,self.raw,self.ids)

    def test_reject_wrong_score_and_away_goals(self):
        t=next(t for e in self.report["editions"] if e["year"]==2007 for t in e["ties"] if t["eliminated"]=="santos")
        wrong=copy.deepcopy(t);wrong["first_leg"]=[3,0]
        with self.assertRaises(ValueError):
            replay(self.raw[2007],wrong)
        with self.assertRaises(ValueError):
            replay(self.raw[2007].replace(b"*3-3",b"3-3*"),t)

    def test_2023_malformed_tag_preserved_and_penalties_checked(self):
        t=next(t for e in self.report["editions"] if e["year"]==2023 for t in e["ties"] if t["eliminated"]=="palmeiras")
        self.assertEqual(replay(self.raw[2023],t)[2],(4,2))
        wrong=copy.deepcopy(t);wrong["penalties"]=[3,2]
        with self.assertRaises(ValueError):
            replay(self.raw[2023],wrong)

    def test_2025_unknown_is_not_promoted(self):
        r=copy.deepcopy(self.report);r["editions"][-1]["ties"][0]["eliminated"]="palmeiras"
        with self.assertRaises(ValueError):
            reconcile(self.rec,r,self.raw,self.ids)
        with self.assertRaises(ValueError):
            reconcile(self.rec,self.report,self.raw,self.ids-{"gremio"})

    def test_two_brazilian_eliminations_cannot_be_partial(self):
        rows=[x for x in load_accepted_libertadores_knockout_eliminations() if x.year==2018]
        self.assertEqual(audit_batch([],rows,self.ids)["internal_approved"],2)
        with self.assertRaisesRegex(ValueError,"conjunto de eliminados"):
            audit_batch([],rows[:1],self.ids)
