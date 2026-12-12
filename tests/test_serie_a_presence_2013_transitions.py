import json
import unittest

from igfb_agent.serie_a_admin_2013 import build_administrative_review
from igfb_agent.serie_a_descent_pilot import build_descent_pilot
from igfb_agent.serie_a_identity_review import build_identity_review
from igfb_agent.serie_a_standings_review import ROOT, build_review


class Presence2013TransitionsTest(unittest.TestCase):
    def test_presence_with_administrative_case_kept_separate(self):
        root = ROOT / "docs/evidence"
        d = json.loads((root / "serie-a-2012-2013-presencas-e-transicoes-2014.json").read_text())
        evidence = d["2013_serie_a_presence"]
        tables = {x["year"]:x for x in build_review()["tables"]}
        identities = {(r["year"],r["position"]):r for r in build_identity_review()["rows"]}
        def club(year, position):
            return identities[year,position]["club_id_candidate"]
        observed = {r["club_id"]:r["played_in_archived_table"] for r in evidence["club_editions"]}
        self.assertEqual(len(evidence["club_editions"]),20)
        self.assertEqual(observed, {club(2013,r["position"]):r["played"] for r in tables[2013]["rows"]})
        self.assertEqual(set(observed.values()), {38})
        self.assertEqual({k:evidence[k] for k in ("edition_id","evidence_id","source_url","sha256")},
                         {k:tables[2013][k] for k in ("edition_id","evidence_id","source_url","sha256")})
        e12 = d["2012_serie_a_presence"]
        self.assertEqual({k:e12[k] for k in ("edition_id","evidence_id","source_url","sha256")},
                         {k:tables[2012][k] for k in ("edition_id","evidence_id","source_url","sha256")})
        self.assertEqual(len(e12["club_editions"]),20)
        archived12 = {club(2012,r["position"]):r["played"] for r in tables[2012]["rows"]}
        self.assertEqual({r["club_id"]:r["played_in_archived_table"] for r in e12["club_editions"]},archived12)
        self.assertEqual(set(archived12.values()),{38})
        self.assertEqual({r["club_id_candidate"] for r in identities.values()
                          if r["year"]==2012 and r["status"]=="proposed_identity_candidate"},
                         set(d["identity_scope"]["documentary_only_2012"]))
        present12 = set(archived12)
        doc14 = json.loads((root / "serie-a-2014-presencas-e-transicao-2015.json").read_text())
        clubs14 = doc14["2014_serie_a_presence"]["club_editions"]
        present14 = {r["club_id"] for r in clubs14}
        for earlier,later,event,points in (
            (present12,set(observed),"b2012_to_a2013",[78,73,71,71]),
            (set(observed),present14,"b2013_to_a2014",[79,72,63,60]),
        ):
            self.assertEqual(later-earlier,{r["club_id"] for r in d[event]})
            self.assertEqual([r["points_in_observed_table"] for r in d[event]],points)
            self.assertEqual([r["position_in_observed_table"] for r in d[event]],[1,2,3,4])
            self.assertEqual({r["played"] for r in d[event]},{38})
        for rows,key in ((evidence["club_editions"],"b2012_to_a2013"),(clubs14,"b2013_to_a2014")):
            self.assertEqual({r["club_id"] for r in rows if r["prior_division_as_printed_in_annex"]=="B"},
                             {r["club_id"] for r in d[key]})
        pilot = {r["year"]:r for r in build_descent_pilot()["editions"]}
        for year,before,after in ((2012,present12,set(observed)),(2013,set(observed),present14)):
            xs = d[f"a{year}_to_b{year+1}"]
            self.assertEqual(before-after,{r["club_id"] for r in xs})
            self.assertEqual(before-after,{r["club_id_candidate"] for r in pilot[year]["rows"]})
            self.assertEqual({r["club_id"] for r in xs if r["classification"]=="division_observed_administrative_review"},
                             {"portuguesa"} if year==2013 else set())
        admin = build_administrative_review()
        self.assertIsNone(admin["counterfactual_standings"])
        self.assertEqual(admin["relegation_decisions"],[])
        self.assertEqual(admin["observed_2014_divisions"]["Portuguesa"]["division"],"Série B")
        self.assertEqual(admin["observed_2014_divisions"]["Fluminense"]["division"],"Série A")
        self.assertIsNone(d["administrative_scope"]["scoring_relegation"])
        self.assertIsNone(d["administrative_scope"]["counterfactual_standings"])
        self.assertFalse(d["identity_scope"]["resolver_policy_changed"])
        self.assertEqual({r["club_id_candidate"] for r in identities.values()
                          if r["year"]==2013 and r["status"]=="proposed_identity_candidate"},
                         set(d["identity_scope"]["documentary_edition_only"]))
        self.assertEqual(d["approved_results"],0)
        self.assertIs(d["ranking_authorized"],False)
        self.assertIs(d["index_eligibility_decided"],False)
