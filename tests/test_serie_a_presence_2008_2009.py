import json
import unittest
from collections import Counter

from igfb_agent.serie_a_descent_pilot import build_descent_pilot
from igfb_agent.serie_a_identity_review import build_identity_review
from igfb_agent.serie_a_standings_review import ROOT, build_review


class Presence2008And2009Test(unittest.TestCase):
    def test_participant_set_and_transitions_without_scoring(self):
        folder = ROOT / "docs/evidence"
        d = json.loads((folder / "serie-a-2008-2009-presencas-e-transicoes-2010.json").read_text())
        next_d = json.loads((folder / "serie-a-2010-2011-presencas-e-transicoes-2012.json").read_text())
        tables = {t["year"]:t for t in build_review()["tables"]}
        identities = {(r["year"],r["position"]):r for r in build_identity_review()["rows"]}
        table_sets = {y:{identities[y,r["position"]]["club_id_candidate"]:r for r in tables[y]["rows"]}
                      for y in (2008,2009,2010)}
        pilot = {r["year"]:r for r in build_descent_pilot()["editions"]}
        for y,points in ((2008,[85,68,67,63]),(2009,[76,69,68,65])):
            with self.subTest(year=y):
                e = d[f"{y}_serie_a_presence"]
                expected = table_sets[y]
                observed = e["club_editions"]
                self.assertEqual(len(observed),20)
                self.assertEqual({k:e[k] for k in ("edition_id","evidence_id","source_url","sha256")},
                                 {k:tables[y][k] for k in ("edition_id","evidence_id","source_url","sha256")})
                self.assertEqual({r["club_id"]:r["played_in_archived_table"] for r in observed},
                                 {i:r["played"] for i,r in expected.items()})
                self.assertEqual({r["played_in_archived_table"] for r in observed},{38})
                self.assertEqual(Counter(r["pair_position_in_source"] for r in observed),
                                 {k:2 for k in range(1,11)})
                self.assertEqual(set(e["identity_candidates_scoped_to_edition"]),
                                 {r["club_id_candidate"] for r in identities.values()
                                  if r["year"] == y and r["status"]=="proposed_identity_candidate"})
                asc = d[f"b{y}_to_a{y+1}"]
                des = {r["club_id"]:(r["position_in_archive"],r["points_in_archive"])
                       for r in d[f"a{y}_to_b{y+1}"]}
                self.assertEqual([r["points_in_archive"] for r in asc], points)
                self.assertEqual(set(table_sets[y+1])-set(expected),{r["club_id"] for r in asc})
                self.assertEqual(des,{i:(r["position"],r["points"]) for i,r in expected.items()
                                      if r["position"] >= 17})
                self.assertEqual(set(des),set(expected)-set(table_sets[y+1]))
                self.assertEqual(set(des),{r["club_id_candidate"] for r in pilot[y]["rows"]})
        self.assertEqual(set(table_sets[2010]),
                         {r["club_id"] for r in next_d["2010_serie_a_presence"]["club_editions"]})
        discrepancy, = d["source_field_discrepancies"]
        self.assertEqual((discrepancy["club_id"],discrepancy["fgf_printed"],
                          discrepancy["fgf_printed_wdl_sum"]),("vasco",18,38))
        self.assertEqual(discrepancy["rsssf_archived"],table_sets[2008]["vasco"]["played"])
        self.assertIs(discrepancy["affects_presence"],False)
        self.assertEqual(d["approved_results"],0)
        self.assertIs(d["ranking_authorized"],False)
        self.assertIs(d["index_eligibility_decided"],False)
        self.assertIs(d["resolver_policy_changed"],False)
