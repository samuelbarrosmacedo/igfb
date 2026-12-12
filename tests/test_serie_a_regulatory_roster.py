import json
import unittest

from igfb_agent.serie_a_standings_review import ROOT


class SerieARegulatoryRosterTest(unittest.TestCase):
    def test_all_rosters_join_by_club_and_edition_without_scoring(self):
        folder = ROOT / "docs/evidence"
        d = json.loads((folder / "elencos-regulamentares-serie-a-2018-2025.json").read_text())
        observed = {}
        for name in ("2018-2019", "2020-2025"):
            packet = json.loads((folder / f"presencas-documentais-serie-a-{name}.json").read_text())
            self.assertEqual(packet["approved_results"], 0)
            self.assertIs(packet["ranking_authorized"], False)
            for ed in packet["editions"]:
                self.assertNotIn(ed["year"], observed)
                observed[ed["year"]] = set(ed["club_ids"])
        catalogue = {x["id"]: x for x in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        self.assertEqual(d["scope"], "serie_a_regulatory_roster_2018_2025")
        self.assertEqual((d["total_club_editions"], d["approved_results"]), (160, 0))
        self.assertIs(d["ranking_authorized"], False)
        self.assertIs(d["index_eligibility_decided"], False)
        self.assertEqual([x["year"] for x in d["editions"]], list(range(2018, 2026)))
        self.assertEqual([x["regulation"]["annex_page"] for x in d["editions"]], [14,14,16,14,13,13,17,17])
        prior = None
        conflicts = {}
        source_ufs = {}
        for e in d["editions"]:
            year = e["year"]
            with self.subTest(year=year):
                self.assertEqual(e["edition_id"], f"brasileirao:{year}")
                source = e["regulation"]
                self.assertEqual((source["publisher"], source["hosting"]), ("CBF", "third_party_copy"))
                self.assertRegex(source["observed_pdf_sha256"], r"^[a-f0-9]{64}$")
                self.assertTrue(source["url"].endswith(f"#page={source['annex_page']}"))
                self.assertEqual(len(e["clubs"]), 20)
                roster = {r["club_id"]: r for r in e["clubs"]}
                self.assertEqual(set(roster), observed[year])
                for k, r in roster.items():
                    self.assertTrue(r["source_label"].strip())
                    self.assertRegex(r["uf"], r"^[A-Z]{2}$")
                    self.assertIn(r["prior_division"], ("A", "B"))
                    self.assertEqual(source_ufs.setdefault(k, r["uf"]), r["uf"])
                    if catalogue[k]["state"] is not None:
                        self.assertEqual(catalogue[k]["state"], r["uf"])
                by_source = {k for k, r in roster.items() if r["prior_division"] == "B"}
                if prior is not None:
                    new = set(roster) - prior
                    self.assertEqual(len(new), 4)
                    self.assertFalse(new - by_source)
                    if by_source - new:
                        conflicts[year] = by_source - new
                else:
                    self.assertEqual(len(by_source), 4)
                if year == 2020:
                    self.assertEqual(roster["athletico_pr"]["source_label"], "Athelico")
                prior = set(roster)
        self.assertEqual({k: source_ufs[k] for k in ("atletico_mg", "atletico_go", "athletico_pr")},
                         {"atletico_mg": "MG", "atletico_go": "GO", "athletico_pr": "PR"})
        self.assertEqual(conflicts, {2023: {"botafogo", "goias"}})
        self.assertEqual(len(d["origin_conflicts"]), 1)
        conflict = d["origin_conflicts"][0]
        self.assertEqual(set(conflict["clubs"]), conflicts[2023])
        self.assertEqual((conflict["year"], conflict["printed_prior_division"],
                          conflict["corroborated_prior_division"]), (2023, "B", "A"))
        self.assertEqual(conflict["source_urls"], [
            "https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2022",
            "https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-b/2022",
        ])
