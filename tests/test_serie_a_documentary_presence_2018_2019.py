"""Presence is sourced by club, never reconciled by placement."""
import json
import unittest

from igfb_agent.serie_a_identity_review import build_identity_review
from igfb_agent.serie_a_standings_review import ROOT, build_review


class DocumentaryPresence2018To2019Tests(unittest.TestCase):
    def test_presence_without_eligibility(self):
        path = ROOT / "docs/evidence/presencas-documentais-serie-a-2018-2019.json"
        packet = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(packet["scope"], "serie_a_documentary_presence_2018_2019")
        self.assertEqual((packet["total"], packet["approved_results"]), (40, 0))
        self.assertIs(packet["eligibility_decided"], False)
        self.assertIs(packet["ranking_authorized"], False)
        self.assertTrue((path.parent / packet["divergence_note"]).is_file())
        self.assertEqual([d["year"] for d in packet["editions"]], [2018, 2019])
        tables = {t["year"]: t for t in build_review()["tables"]}
        id_rows = build_identity_review()["rows"]
        for edition in packet["editions"]:
            year = edition["year"]
            tab = tables[year]
            self.assertEqual(edition["edition_id"], tab["edition_id"])
            self.assertEqual(edition["reference_source"], {
                "url": tab["source_url"], "evidence_id": tab["evidence_id"],
                "sha256": tab["sha256"], "digest_scope": tab["digest_scope"],
            })
            ids = {r["position"]: r for r in id_rows if r["year"] == year}
            self.assertEqual(len(ids), 20)
            self.assertTrue(all(r["status"] == "catalog_candidate" and r["approved"] is False for r in ids.values()))
            expected = {ids[r["position"]]["club_id_candidate"]: r["played"] for r in tab["rows"]}
            peer = edition["corroborating_source"]
            self.assertEqual(peer["source_kind"], "normalized_name_and_games_only")
            self.assertEqual(peer["url"], {
                2018: "https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2018",
                2019: "https://www.rsssf.org/tablesb/braz2019.html",
            }[year])
            self.assertNotEqual(peer["url"], edition["reference_source"]["url"])
            self.assertEqual(len(peer["rows"]), 20)
            ids_again = {cid: matches for cid, name, matches in peer["rows"] if name.strip()}
            self.assertEqual(len(ids_again), 20)
            self.assertEqual(expected, ids_again)
            self.assertEqual(set(ids_again.values()), {38})
            self.assertEqual(edition["club_ids"], sorted(expected))
            self.assertIn({2018: ("parana", "Paraná", 38), 2019: ("csa", "CSA", 38)}[year],
                          {tuple(r) for r in peer["rows"]})
            if year == 2019:
                self.assertEqual(peer["observed_source_sha256"],
                                 "e7fb8c47aec9940215fa0fa37824fe8ffdf3b45ee55eb686309b5e0fd209b751")
