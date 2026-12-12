import json
import unittest

from igfb_agent.serie_a_descent_pilot import build_descent_pilot
from igfb_agent.serie_a_identity_review import build_identity_review
from igfb_agent.serie_a_standings_review import ROOT, build_review

ROOT_EVIDENCE = ROOT / "docs/evidence"


def read(year):
    return json.loads(
        (ROOT_EVIDENCE / f"serie-a-{year}-presencas-e-transicao-{year+1}.json").read_text()
    )


class SeriesA2014To2016Test(unittest.TestCase):
    def test_presences_and_transitions_only(self):
        tables = {t["year"]:t for t in build_review()["tables"]}
        ids = {(r["year"],r["position"]):r for r in build_identity_review()["rows"]}
        pilot = {t["year"]:t for t in build_descent_pilot()["editions"]}
        dossiers = {y:read(y) for y in (2014,2015,2016)}
        cats = {
            y:{r["club_id"]:r for r in dossiers[y][f"{y}_serie_a_presence"]["club_editions"]}
            for y in dossiers
        }
        for y in (2014,2015):
            with self.subTest(year=y):
                d = dossiers[y]
                self.assertEqual(d["approved_results"], 0)
                self.assertIs(d["ranking_authorized"], False)
                self.assertIs(d["index_eligibility_decided"], False)
                t = tables[y]
                rows = t["rows"]
                a = d[f"{y}_serie_a_presence"]
                self.assertEqual(len(a["club_editions"]), 20)
                self.assertEqual({k:a[k] for k in ("edition_id","evidence_id","source_url","sha256")},
                                 {k:t[k] for k in ("edition_id","evidence_id","source_url","sha256")})
                self.assertEqual({i:r["played_in_archived_table"] for i,r in cats[y].items()},
                                 {ids[y,r["position"]]["club_id_candidate"]:r["played"] for r in rows})
                self.assertEqual({r["played_in_archived_table"] for r in cats[y].values()}, {38})
                outgoing = {r["club_id"]:r["points_in_archive"] for r in d[f"a{y}_to_b{y+1}"]}
                self.assertEqual(outgoing, {ids[y,r["position"]]["club_id_candidate"]:r["points"]
                                            for r in rows if r["position"]>=17})
                self.assertEqual(set(outgoing), set(cats[y])-set(cats[y+1]))
                self.assertEqual(set(outgoing), {r["club_id_candidate"] for r in pilot[y]["rows"]})
                self.assertFalse(d["identity_scope"]["resolver_policy_changed"])
        promoted14 = set(dossiers[2014]["b2014_promoted_unranked_ids"])
        self.assertEqual(promoted14, set(cats[2015])-set(cats[2014]))
        self.assertEqual(promoted14, {i for i,r in cats[2015].items()
                                      if r["prior_division_as_printed_in_annex"] == "B"})
        promoted15 = dossiers[2015]["b2015_promoted"]
        ids15 = {r["club_id"] for r in promoted15}
        self.assertEqual([r["points"] for r in promoted15], [72,67,66,65])
        self.assertEqual(ids15, set(cats[2016])-set(cats[2015]))
        self.assertEqual(ids15, set(dossiers[2016]["origin_cross_check"]["promoted_from_b_confirmed_by_cbf"]))
        self.assertEqual(dossiers[2015]["a2016_annex_provenance_disagreements"],
                         dossiers[2016]["origin_cross_check"]["disagreements_in_annex"])
        self.assertEqual(dossiers[2014]["criciuma_admin_points"]["archived_table"],32)
