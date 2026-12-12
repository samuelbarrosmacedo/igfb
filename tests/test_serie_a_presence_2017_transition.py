import json
import unittest

from igfb_agent.serie_a_descent_pilot import build_descent_pilot
from igfb_agent.serie_a_identity_review import build_identity_review
from igfb_agent.serie_a_standings_review import ROOT, build_review
from igfb_agent.public_export import build_public_data


class Presence2017TransitionTest(unittest.TestCase):
    def test_presence_and_transitions_not_scored(self):
        root = ROOT / "docs/evidence"
        d = json.loads((root / "serie-a-2017-presencas-e-transicao-2018.json").read_text())
        self.assertEqual(d["scope"], "serie_a_presence_2017_and_transition_2018")
        self.assertEqual(d["approved_results"], 0)
        self.assertIs(d["ranking_authorized"], False)
        self.assertIs(d["index_eligibility_decided"], False)
        tab = next(t for t in build_review()["tables"] if t["year"] == 2017)
        identity = {r["position"]:r for r in build_identity_review()["rows"] if r["year"] == 2017}
        expected = {identity[r["position"]]["club_id_candidate"]: r["played"] for r in tab["rows"]}
        self.assertEqual(len(expected), 20)
        self.assertEqual(set(expected.values()), {38})
        self.assertTrue(all(r["status"] == "catalog_candidate" and r["approved"] is False for r in identity.values()))
        evidence = d["2017_serie_a_presence"]
        self.assertEqual({k:evidence[k] for k in ("edition_id","evidence_id","source_url","sha256")},
                         {k:tab[k] for k in ("edition_id","evidence_id","source_url","sha256")})
        self.assertEqual(len(evidence["club_editions"]),20)
        self.assertEqual({x["club_id"] for x in evidence["club_editions"]},set(expected))
        self.assertEqual({r["uf"]:r["club_id"] for r in evidence["club_editions"] if r["source_label"]=="Atlético"},
                         {"GO":"atletico_go","MG":"atletico_mg","PR":"athletico_pr"})
        promoted = d["b2017_promoted"]["observations"]
        self.assertEqual([(r["club_id"],r["position"],r["points"]) for r in promoted],
                         [("america_mg",1,73),("internacional",2,71),("ceara",3,67),("parana",4,64)])
        a18 = next(x for x in json.loads((root / "elencos-regulamentares-serie-a-2018-2025.json").read_text())["editions"]
                   if x["year"] == 2018)
        self.assertEqual({r["club_id"] for r in promoted}, {r["club_id"] for r in a18["clubs"] if r["prior_division"] == "B"})
        self.assertEqual({r["club_id"] for r in a18["clubs"]} - set(expected), {r["club_id"] for r in promoted})
        descent = {r["year"]: r for r in build_descent_pilot()["editions"]}
        b18 = d["b2018_from_a2017"]
        self.assertEqual(b18["annex_a_ids"],b18["a2017_relegation_pilot_ids"])
        self.assertEqual(set(b18["annex_a_ids"]),{r["club_id_candidate"] for r in descent[2017]["rows"]})
        self.assertEqual(set(b18["annex_a_ids"]),set(expected) - {r["club_id"] for r in a18["clubs"]})
        for k, i, annex, rule, article in (("a2017","20170313175547_0.pdf",15,10,13),
                                            ("a2018","20180215120825_0.pdf",14,7,7)):
            e=d["sources"][k]
            self.assertIn(i,e["url"])
            self.assertTrue(e["url"].startswith("https://conteudo.cbf.com.br/"))
            self.assertEqual((e["annex_page"],e["rule_page"]),(annex,rule))
            year=int(k[1:])
            self.assertEqual(descent[year]["regulation"]["document_url"],e["url"]+f"#page={rule}")
            self.assertEqual(descent[year]["regulation"]["article"],article)
        pub=build_public_data(current_year=2026)
        card=next(c for c in pub["clubs.json"]["clubs"] if c["id"] == "ponte_preta")
        self.assertEqual((card["city"],card["state"]),("Campinas","SP"))
        self.assertTrue(all(card[k] is None for k in ("titles","score","participations","relegations","crest")))
        self.assertEqual(pub["manifest.json"]["approved_results"],54)
        self.assertEqual(pub["ranking.json"]["ranking"],[])
        self.assertIs(pub["ranking.json"]["publication_authorized"],False)
