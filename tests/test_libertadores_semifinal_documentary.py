from copy import deepcopy
import json
from unittest import TestCase

from igfb_agent.candidates import ROOT
from igfb_agent.libertadores_final_acceptance import load_documentary_accepted_libertadores_finals
from igfb_agent.libertadores_final_review import build_review
from igfb_agent.libertadores_semifinal_documentary import (EARLIER_PATH, EARLIER_YEARS, PATH,
                                                           build_semifinal_review, validate_semifinals)


class LibertadoresSemifinalDocumentaryTest(TestCase):
    def test_context_separates_foreign_clubs_without_promotion(self):
        data = build_semifinal_review()
        self.assertEqual((data["ties_documented"], data["external_context_ties"],
                          data["brazilian_eliminations_documented"]), (76, 67, 19))
        self.assertEqual(data["approved_results"], 0)
        self.assertIs(data["ranking_authorized"], False)
        self.assertEqual(
            [(e["year"], [t["eliminated"] for t in e["ties"] if isinstance(t["eliminated"], str)])
             for e in data["editions"]],
            [(1988, []), (1989, ["internacional"]), (1990, []), (1991, []), (1992, []), (1993, []), (1994, []), (1995, []), (1996, ["gremio"]), (1997, []), (1998, []), (1999, []), (2000, ["corinthians"]), (2001, ["palmeiras"]), (2002, ["gremio"]),
             (2003, []), (2004, ["sao_paulo"]), (2005, []), (2006, []),
             (2007, ["santos"]), (2008, []), (2009, ["gremio"]), (2010, ["sao_paulo"]),
             (2011, []), (2012, ["santos"]), (2013, []), (2014, []), (2015, ["internacional"]), (2016, ["sao_paulo"]), (2017, []), (2018, ["gremio", "palmeiras"]), (2019, ["gremio"]), (2020, []), (2021, ["atletico_mg"]), (2022, ["palmeiras"]),
             (2023, ["internacional", "palmeiras"]), (2024, []), (2025, [])])
        historic = {e["year"]: e["ties"] for e in data["editions"]}
        self.assertEqual(historic[2011][1]["aggregate"], [2, 2])
        self.assertEqual(historic[2011][1]["away_goals_tiebreak"]["winner_home_leg"], 1)
        self.assertEqual(historic[2013][0]["penalties"], [3, 2])
        self.assertEqual(historic[2014][1]["winner"], {"name": "Nacional", "country": "PY"})
        self.assertEqual(historic[2023][1]["penalties"], [4, 2])

    def test_1995_1998_finalists_and_shootouts(self):
        historic = {e["year"]: e["ties"] for e in build_semifinal_review()["editions"]}
        for year, index, aggregate, penalties in (
                (1995, 1, [1, 1], [8, 7]), (1997, 0, [3, 3], [4, 1]),
                (1998, 1, [2, 2], [4, 3])):
            self.assertEqual(historic[year][index]["aggregate"], aggregate)
            self.assertEqual(historic[year][index]["penalties"], penalties)
        self.assertEqual(historic[1998][1]["winner"], {"name": "Barcelona SC", "country": "EC"})
        self.assertEqual(historic[2017][1]["eliminated"],
                         {"name": "Barcelona de Guayaquil", "country": "EC"})

    def test_1991_1994_finalists_and_shootouts(self):
        historic = {e["year"]: e["ties"] for e in build_semifinal_review()["editions"]}
        for year, index, aggregate, penalties in (
                (1992, 1, [2, 2], [11, 10]), (1994, 0, [2, 2], [4, 3]),
                (1994, 1, [3, 3], [5, 4])):
            self.assertEqual(historic[year][index]["aggregate"], aggregate)
            self.assertEqual(historic[year][index]["penalties"], penalties)
        self.assertEqual(historic[1991][0]["winner"], {"name": "Colo-Colo", "country": "CL"})
        self.assertEqual(historic[1992][0]["eliminated"], {"name": "Barcelona SC", "country": "EC"})

    def test_knockout_coverage_starts_in_1988_and_pins_three_shootouts(self):
        historic = {e["year"]: e["ties"] for e in build_semifinal_review()["editions"]}
        self.assertEqual(list(historic), list(range(1988, 2026)))
        for year, index, aggregate, penalties in (
                (1989, 1, [3, 3], [5, 3]), (1990, 0, [4, 4], [2, 1]),
                (1990, 1, [1, 1], [4, 3])):
            self.assertEqual(historic[year][index]["aggregate"], aggregate)
            self.assertEqual(historic[year][index]["penalties"], penalties)
        self.assertEqual(historic[1988][0]["winner"], {"name": "Nacional", "country": "UY"})
        self.assertEqual(historic[2014][1]["winner"], {"name": "Nacional", "country": "PY"})

    def test_rejects_fake_identity_advance_duplicates_and_wrong_penalty(self):
        ledger = json.loads((ROOT / PATH).read_text())
        finals = load_documentary_accepted_libertadores_finals()
        review = {e["edition_id"]: e["final"] for e in build_review()["editions"]}
        catalog = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        for replacement, reason in (
            ({"winner": {"name": "Boca Juniors", "country": "BR"}}, "contexto"),
            ({"winner": "vasco"}, "divergem"),
            ({"winner": "fluminense"}, "repetido"),
            ({"penalties": [2, 4]}, "pênaltis"),
            ({"source_urls": ["https://example.com/libertadores/2023"]}, "Fonte"),
        ):
            edited = deepcopy(ledger)
            edited["editions"][0]["ties"][1].update(replacement)
            with self.subTest(replacement=replacement), self.assertRaisesRegex(ValueError, reason):
                validate_semifinals(edited, finals, review, catalog)


    def test_away_goals_require_the_correct_edition_and_home_leg(self):
        ledger = json.loads((ROOT / EARLIER_PATH).read_text())
        finals = load_documentary_accepted_libertadores_finals()
        review = {e["edition_id"]: e["final"] for e in build_review()["editions"]}
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        for change in ("reverse_home", "unpin_rule", "apply_2022"):
            edited = deepcopy(ledger)
            tie = edited["editions"][0]["ties"][0]
            rule = tie["away_goals_tiebreak"]
            if change == "reverse_home":
                rule["winner_home_leg"] = 2
            elif change == "unpin_rule":
                rule["rule_url"] = "https://example.org/manual"
            else:
                edited["editions"][1]["ties"][0]["away_goals_tiebreak"] = rule
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "Gols fora"):
                validate_semifinals(edited, finals, review, clubs, years=EARLIER_YEARS)

    def test_prior_sources_and_edition_are_pinned(self):
        from igfb_agent.libertadores_2016_2020_final_acceptance import load_documentary_accepted_libertadores_2016_2020
        from igfb_agent.libertadores_2016_2020_final_review import build_review as prior_review
        from igfb_agent.libertadores_semifinal_documentary import PRIOR_PATH

        cfg = json.loads((ROOT / PRIOR_PATH).read_text())
        finals = load_documentary_accepted_libertadores_2016_2020()
        review = {e["edition_id"]: e["final"] for e in prior_review()["editions"]}
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        for mutate in (
            lambda d: d["editions"][0].update(independent_sha256="0" * 64),
            lambda d: d["editions"][1].update(edition_id="libertadores:2021"),
            lambda d: d["editions"][1]["ties"][1].update(return_leg=[4, 0]),
            lambda d: d["editions"][0]["ties"][0].update(source_urls=["https://www.youtube.com/watch?v=CfiS92UpaGQ"]),
        ):
            changed = deepcopy(cfg)
            mutate(changed)
            with self.subTest(change=mutate.__code__.co_firstlineno), self.assertRaises(ValueError):
                validate_semifinals(changed, finals, review, clubs, years=(2019, 2020))


    def test_2018_away_goal_rule_and_2017_identity(self):
        from igfb_agent.libertadores_2016_2020_final_acceptance import load_documentary_accepted_libertadores_2016_2020
        from igfb_agent.libertadores_2016_2020_final_review import build_review as prior_review
        from igfb_agent.libertadores_semifinal_documentary import OLDER_PATH, OLDER_YEARS

        cfg = json.loads((ROOT / OLDER_PATH).read_text())
        finals = load_documentary_accepted_libertadores_2016_2020()
        review = {e["edition_id"]: e["final"] for e in prior_review()["editions"]}
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        checked = validate_semifinals(cfg, finals, review, clubs, years=OLDER_YEARS)
        self.assertEqual(checked["editions"][1]["ties"][0]["aggregate"], [2, 2])
        for mutation in (
            lambda d: d["editions"][1]["ties"][0]["away_goals_tiebreak"].update(winner_home_leg=2),
            lambda d: d["editions"][1]["ties"][0].pop("away_goals_tiebreak"),
            lambda d: d["editions"][0]["ties"][0]["winner"].update(country="BR"),
        ):
            edited = deepcopy(cfg)
            mutation(edited)
            with self.assertRaises(ValueError):
                validate_semifinals(edited, finals, review, clubs, years=OLDER_YEARS)


    def test_2015_2016_have_foreign_finalists_and_pin_the_match_reports(self):
        from igfb_agent.libertadores_2011_2015_final_review import build_review as review_2015
        from igfb_agent.libertadores_2016_2020_final_review import build_review as review_2016
        from igfb_agent.libertadores_semifinal_documentary import FIRST_PATH, FIRST_YEARS

        cfg = json.loads((ROOT / FIRST_PATH).read_text())
        review = {e["edition_id"]: e["final"] for r in (review_2015(), review_2016()) for e in r["editions"]}
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        checked = validate_semifinals(cfg, [], review, clubs, years=FIRST_YEARS)
        self.assertEqual([t["aggregate"] for e in checked["editions"] for t in e["ties"]],
                         [[3, 1], [4, 3], [4, 1], [5, 3]])
        edited = deepcopy(cfg)
        edited["editions"][0]["ties"][1]["source_urls"].reverse()
        with self.assertRaisesRegex(ValueError, "Fonte"):
            validate_semifinals(edited, [], review, clubs, years=FIRST_YEARS)


    def test_historic_penalties_sources_and_countries_must_reconcile(self):
        from igfb_agent.libertadores_2011_2015_final_acceptance import load_documentary_accepted_libertadores_2011_2015
        from igfb_agent.libertadores_2011_2015_final_review import build_review as historic_review
        from igfb_agent.libertadores_semifinal_documentary import HISTORIC_PATH, HISTORIC_YEARS

        cfg = json.loads((ROOT / HISTORIC_PATH).read_text())
        finals = load_documentary_accepted_libertadores_2011_2015()
        review = {e["edition_id"]: e["final"] for e in historic_review()["editions"]}
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        for edit in (
            lambda d: d["editions"][0]["ties"][1]["away_goals_tiebreak"].update(winner_home_leg=2),
            lambda d: d["editions"][2]["ties"][0].update(penalties=[4, 3]),
            lambda d: d["editions"][3]["ties"][1]["winner"].update(country="UY"),
        ):
            changed = deepcopy(cfg)
            edit(changed)
            with self.assertRaises(ValueError):
                validate_semifinals(changed, finals, review, clubs, years=HISTORIC_YEARS)


    def test_pre_2011_rules_pin_home_leg_and_do_not_merge_homonyms(self):
        from igfb_agent.libertadores_2006_2010_final_acceptance import load_documentary_accepted_libertadores_2006_2010
        from igfb_agent.libertadores_2006_2010_final_review import build_review as early_review
        from igfb_agent.libertadores_semifinal_documentary import PRE_2011_PATH, PRE_2011_YEARS

        cfg = json.loads((ROOT / PRE_2011_PATH).read_text())
        finals = load_documentary_accepted_libertadores_2006_2010()
        review = {e["edition_id"]: e["final"] for e in early_review()["editions"]}
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        results = validate_semifinals(cfg, finals, review, clubs, years=PRE_2011_YEARS)
        self.assertEqual(results["editions"][1]["ties"][0]["aggregate"], [1, 1])
        self.assertEqual(results["editions"][1]["ties"][0]["away_goals_tiebreak"]["winner_home_leg"], 2)
        for edit in (
            lambda d: d["editions"][0].update(independent_url="https://www.rsssf.org/sacups/copa2007.html"),
            lambda d: d["editions"][1]["ties"][0]["away_goals_tiebreak"].update(winner_home_leg=1),
            lambda d: d["editions"][1]["ties"][0]["eliminated"].update(country="CO"),
            lambda d: d["editions"][2]["ties"][1].update(eliminated={"name": "Nacional", "country": "PY"}),
            lambda d: d["editions"][3]["ties"][1].pop("away_goals_tiebreak"),
        ):
            edited = deepcopy(cfg)
            edit(edited)
            with self.assertRaises(ValueError):
                validate_semifinals(edited, finals, review, clubs, years=PRE_2011_YEARS)


    def test_2003_2006_pin_shootout_and_colombian_identity(self):
        from igfb_agent.libertadores_2001_2005_final_acceptance import load_documentary_accepted_libertadores_2001_2005
        from igfb_agent.libertadores_2001_2005_final_review import build_review as review_2001
        from igfb_agent.libertadores_2006_2010_final_acceptance import load_documentary_accepted_libertadores_2006_2010
        from igfb_agent.libertadores_2006_2010_final_review import build_review as review_2006
        from igfb_agent.libertadores_semifinal_documentary import PRE_2007_PATH, PRE_2007_YEARS

        cfg = json.loads((ROOT / PRE_2007_PATH).read_text())
        finals = (*load_documentary_accepted_libertadores_2001_2005(), *load_documentary_accepted_libertadores_2006_2010())
        review = {e["edition_id"]: e["final"] for r in (review_2001(), review_2006()) for e in r["editions"]}
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        data = validate_semifinals(cfg, finals, review, clubs, years=PRE_2007_YEARS)
        tie = data["editions"][1]["ties"][1]
        self.assertEqual((tie["aggregate"], tie["penalties"]), ([2, 2], [5, 4]))
        for edit in (
            lambda d: d["editions"][0]["ties"][1].update(eliminated={"name": "Club América", "country": "MX"}),
            lambda d: d["editions"][1]["ties"][1].update(penalties=None),
            lambda d: d["editions"][1]["ties"][1].update(penalties=[4, 3]),
            lambda d: d["editions"][3]["ties"][1].update(source_urls=["https://example.com/1"]),
        ):
            row = deepcopy(cfg)
            edit(row)
            with self.assertRaises(ValueError):
                validate_semifinals(row, finals, review, clubs, years=PRE_2007_YEARS)


    def test_1999_2002_score_conflict_and_penalties_stay_separate(self):
        from igfb_agent.libertadores_1996_2000_final_acceptance import load_documentary_accepted_libertadores_1996_2000
        from igfb_agent.libertadores_1996_2000_final_review import build_review as review_1996
        from igfb_agent.libertadores_2001_2005_final_acceptance import load_documentary_accepted_libertadores_2001_2005
        from igfb_agent.libertadores_2001_2005_final_review import build_review as review_2001
        from igfb_agent.libertadores_semifinal_documentary import PRE_2003_PATH, PRE_2003_YEARS

        cfg = json.loads((ROOT / PRE_2003_PATH).read_text())
        finals = (*load_documentary_accepted_libertadores_1996_2000(), *load_documentary_accepted_libertadores_2001_2005())
        review = {e["edition_id"]: e["final"] for r in (review_1996(), review_2001()) for e in r["editions"]}
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        data = validate_semifinals(cfg, finals, review, clubs, years=PRE_2003_YEARS)
        self.assertEqual(data["editions"][0]["ties"][1]["aggregate"], [6, 3])
        self.assertEqual(data["editions"][1]["ties"][0]["aggregate"], [6, 6])
        self.assertEqual(data["editions"][1]["ties"][0]["penalties"], [5, 4])
        self.assertEqual(data["editions"][2]["ties"][1]["penalties"], [3, 2])
        self.assertEqual(data["editions"][3]["ties"][1]["penalties"], [5, 4])
        for edit in (
            lambda d: d["editions"][0]["ties"][1].update(return_leg=[2, 4]),
            lambda d: d["editions"][1]["ties"][0].update(penalties=[4, 2]),
            lambda d: d["editions"][3]["ties"][1].update(penalties=[4, 2]),
        ):
            altered = deepcopy(cfg)
            edit(altered)
            with self.assertRaises(ValueError):
                validate_semifinals(altered, finals, review, clubs, years=PRE_2003_YEARS)
