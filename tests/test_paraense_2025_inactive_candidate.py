"""An internal candidate must not affect the live catalogue or exports."""
import json
import re
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from igfb_agent import public_export as public

FILE = public.ROOT / "docs/evidence/estadual-paraense-2025-candidato-inativo.json"
CAT = public.ROOT / "config/observatory.json"

class Paraense2025Inactive(TestCase):
    def test_clubs_and_competition_conflict(self):
        d = json.loads(FILE.read_bytes())
        catalogue = json.loads(CAT.read_bytes())
        self.assertIs(d["approved"], False)
        self.assertIs(d["publication_authorized"], False)
        candidate = d["competition_candidate"]
        self.assertIsNone(candidate["scoring_category"])
        for competition in catalogue["competitions"]:
            self.assertNotEqual(competition["id"], candidate["id"])
            self.assertFalse(competition.get("jurisdiction") == "state" and competition.get("state") == "PA")
        for edition in catalogue["editions"]:
            self.assertNotEqual(edition.get("competition_id"), candidate["id"])
        ids = {club["id"]: club["state"] for club in catalogue["clubs"]}
        self.assertEqual([ids[k] for k in ("remo","paysandu")], ["PA","PA"])

    def test_tiebreak_and_source_versions(self):
        d = json.loads(FILE.read_bytes())
        f = d["final"]
        a,b = f["games"]
        self.assertEqual([a["number"], b["number"]], [55,56])
        self.assertEqual([a["away"], a["home"]], f["aggregate_order"])
        self.assertEqual([b["home"], b["away"]], f["aggregate_order"])
        self.assertGreater(a["score"][1], a["score"][0])
        self.assertGreater(b["score"][1], b["score"][0])
        self.assertEqual([a["score"][1] + b["score"][0],a["score"][0] + b["score"][1]], f["aggregate"])
        self.assertEqual(f["aggregate"], [3,3])
        self.assertIsNone(a["penalties"])
        self.assertEqual(b["penalties"], [6,5])
        self.assertEqual([f["winner"], f["runner_up"], f["decision"]], ["remo","paysandu","penalties"])
        self.assertEqual(d["sources"]["regulation"]["article"], "26-II")
        for key in ("ida","volta","regulation"):
            self.assertRegex(d["sources"][key]["sha256"], r"^[0-9a-f]{64}$")

    def test_exports_unchanged_without_candidate(self):
        kw = dict(commit_sha="f688a6fceb994f7e095ed41172a382ebd3c173db",
                  generated_at="2026-12-13T09:30:00Z",current_year=2026)
        a = public.build_public_data(**kw)
        real_open = Path.open
        def hide(path,*args,**kwargs):
            if path == FILE:
                raise FileNotFoundError(path)
            return real_open(path,*args,**kwargs)
        with patch.object(Path,"open",hide):
            b = public.build_public_data(**kw)
        self.assertEqual(set(a),set(b))
        self.assertEqual(len(a),11)
        for name in a:
            self.assertEqual(public.encode(a[name]),public.encode(b[name]),name)
        self.assertEqual(a["ranking.json"]["ranking"],[])
        self.assertIs(a["ranking.json"]["publication_authorized"],False)
