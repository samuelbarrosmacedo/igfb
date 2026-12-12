import json
import unittest
from collections import Counter

from igfb_agent.serie_a_descent_pilot import build_descent_pilot
from igfb_agent.serie_a_identity_review import build_identity_review
from igfb_agent.serie_a_standings_review import ROOT, build_review


class Presence2010And2011Test(unittest.TestCase):
    def test_schedule_presence_and_transitions_only(self):
        root = ROOT / "docs/evidence"
        d = json.loads((root / "serie-a-2010-2011-presencas-e-transicoes-2012.json").read_text())
        t = {x["year"]:x for x in build_review()["tables"]}
        identity = {(r["year"],r["position"]):r["club_id_candidate"] for r in build_identity_review()["rows"]}
        ids = {y:{identity[y,r["position"]]:r["played"] for r in t[y]["rows"]} for y in (2010,2011,2012)}
        pilot = {t["year"]:t for t in build_descent_pilot()["editions"]}
        for y,pts in ((2010,[71,67,65,63]),(2011,[81,64,63,61])):
            e = d[f"{y}_serie_a_presence"]
            rows=e["club_editions"]
            self.assertEqual({k:e[k] for k in ("edition_id","evidence_id","source_url","sha256")},
                             {k:t[y][k] for k in ("edition_id","evidence_id","source_url","sha256")})
            self.assertEqual(len(rows),20)
            self.assertEqual({r["club_id"]:r["played_in_archived_table"] for r in rows},ids[y])
            self.assertEqual(set(ids[y].values()),{38})
            self.assertEqual(Counter(r["first_round_ref"] for r in rows),{f"{j:03d}":2 for j in range(1,11)})
            self.assertEqual({r["uf_printed_in_fixture"]:r["club_id"] for r in rows if r["schedule_label"]=="Atlético"},
                             {"GO":"atletico_go","MG":"atletico_mg","PR":"athletico_pr"})
            a,dn=d[f"b{y}_to_a{y+1}"],d[f"a{y}_to_b{y+1}"]
            self.assertEqual([r["points"] for r in a],pts)
            self.assertEqual(set(ids[y+1])-set(ids[y]),{r["club_id"] for r in a})
            leaving={r["club_id"]:r["points_in_archive"] for r in dn}
            self.assertEqual(set(ids[y])-set(ids[y+1]),set(leaving))
            self.assertEqual(leaving,{identity[y,r["position"]]:r["points"] for r in t[y]["rows"][-4:]})
            self.assertEqual(set(leaving),{r["club_id_candidate"] for r in pilot[y]["rows"]})
        a12 = json.loads((root / "serie-a-2012-2013-presencas-e-transicoes-2014.json").read_text())
        self.assertEqual({r["club_id"] for r in a12["2012_serie_a_presence"]["club_editions"]
                          if r["prior_division_as_printed_in_annex"]=="B"},
                         {r["club_id"] for r in d["b2011_to_a2012"]})
        self.assertEqual(set(d["b2012_annex_a_origins"]),{r["club_id"] for r in d["a2011_to_b2012"]})
        bot = next(r for r in d["2011_serie_a_presence"]["club_editions"] if r["club_id"]=="botafogo")
        self.assertIsNone(bot["uf_printed_in_fixture"])
        self.assertEqual(bot["additional_uf_evidence"],{"ref":"012","uf":"RJ"})
        bar = next(r for r in d["2010_serie_a_presence"]["club_editions"] if r["club_id"]=="gremio_barueri")
        self.assertEqual(bar["schedule_label"],"Barueri")
        self.assertEqual(d["identity_scope"]["gremio_barueri_2010_archive"],"Grêmio Prudente")
        self.assertIs(d["identity_scope"]["resolver_policy_changed"],False)
        self.assertEqual(d["approved_results"],0)
        self.assertIs(d["ranking_authorized"],False)
        self.assertIs(d["index_eligibility_decided"],False)
