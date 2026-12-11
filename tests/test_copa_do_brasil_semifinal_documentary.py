from copy import deepcopy
import json
from unittest import TestCase

from igfb_agent.candidates import ROOT
from igfb_agent.copa_do_brasil_final_acceptance import load_documentary_accepted_copa_do_brasil_2021_2025
from igfb_agent.copa_do_brasil_semifinal_documentary import EARLIER_PATH, EARLIER_YEARS, LEGACY_PATH, LEGACY_YEARS, PATH, build_semifinal_review, validate_semifinals


class SemifinalDocumentaryTest(TestCase):
    def test_1995_and_1996_ties_require_documented_away_goals(self):
        from igfb_agent.copa_do_brasil_1989_1992_1997_final_acceptance import load_documentary_accepted_copa_do_brasil_1989_1992_1997
        from igfb_agent.copa_do_brasil_semifinal_documentary import FOUNDING_PATH, FOUNDING_YEARS

        data = json.loads((ROOT / FOUNDING_PATH).read_text(encoding="utf-8"))
        finals = load_documentary_accepted_copa_do_brasil_1989_1992_1997()
        catalog = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        validate_semifinals(data, finals, catalog, years=FOUNDING_YEARS)
        for year_index in (0, 1):
            for change in ("missing_source", "home_first", "invented_penalties"):
                with self.subTest(year=FOUNDING_YEARS[year_index], change=change):
                    bad = deepcopy(data)
                    e = bad["editions"][year_index]
                    if change == "missing_source":
                        e.pop("tiebreak_evidence_url")
                    elif change == "home_first":
                        e["ties"][0]["winner_home_first"] = True
                    else:
                        e["ties"][0]["penalties"] = [5, 4]
                    with self.assertRaises(ValueError):
                        validate_semifinals(bad, finals, catalog, years=FOUNDING_YEARS)

    def test_inaugural_batches_preserve_penalties_and_isolated_clubs(self):
        from igfb_agent.copa_do_brasil_1989_1992_1997_final_acceptance import load_documentary_accepted_copa_do_brasil_1989_1992_1997
        from igfb_agent.copa_do_brasil_historical_result_overlay import load_overlay
        from igfb_agent.copa_do_brasil_semifinal_documentary import INAUGURAL_PATH, INAUGURAL_YEARS

        ledger = json.loads((ROOT / INAUGURAL_PATH).read_text(encoding="utf-8"))
        finals = load_documentary_accepted_copa_do_brasil_1989_1992_1997()
        catalog = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        overlay = load_overlay()
        variants = (
            lambda d: d["editions"][0]["ties"][0].pop("decision"),
            lambda d: d["editions"][1]["ties"][0].update(penalties=[4, 1]),
            lambda d: d["editions"][1].pop("isolated_identity"),
            lambda d: d["editions"][4]["ties"][1].update(winner_home_first=True),
            lambda d: d["editions"][5]["isolated_identity"].update(id="linhares_fc"),
        )
        for mutate in variants:
            with self.subTest(variant=mutate.__code__.co_firstlineno):
                bad = deepcopy(ledger)
                mutate(bad)
                with self.assertRaises(ValueError):
                    validate_semifinals(bad, finals, catalog, years=INAUGURAL_YEARS, historical_finals=overlay)
        with self.assertRaisesRegex(ValueError, "Finalistas"):
            validate_semifinals(ledger, finals, catalog, years=INAUGURAL_YEARS)

    def test_closes_seventy_four_chaves_without_authorizing_scores(self):
        data = build_semifinal_review()
        self.assertEqual((data["ties_documented"], data["eliminations_documented"]), (74, 74))
        self.assertEqual(data["approved_results"], 0)
        self.assertIs(data["ranking_authorized"], False)
        self.assertEqual(
            [(t["eliminated"], t["aggregate"], t["penalties"])
             for e in data["editions"] for t in e["ties"]],
            [("goias", [2, 2], None), ("flamengo", [8, 3], None),
             ("criciuma", [1, 1], [3, 1]), ("nautico_capibaribe_recife_1990", [5, 2], None),
             ("remo", [3, 0], None), ("coritiba", [2, 1], None),
             ("sport", [3, 2], None), ("palmeiras", [4, 1], None),
             ("vasco", [4, 2], None), ("flamengo", [4, 4], None),
             ("vasco", [2, 1], None), ("linhares_esporte_clube_es_1994", [1, 0], None),
             ("flamengo", [2, 2], None), ("vasco", [6, 0], None),
             ("flamengo", [1, 1], None), ("gremio", [4, 3], None),
             ("corinthians", [3, 2], None), ("palmeiras", [3, 0], None),
             ("santos", [3, 3], None), ("vasco", [2, 0], None),
             ("palmeiras", [2, 2], [4, 2]), ("internacional", [4, 0], None),
             ("santos", [4, 2], None), ("atletico_mg", [6, 3], None),
             ("coritiba", [4, 1], None), ("ponte_preta_campinas_2001", [5, 0], None),
             ("sao_paulo", [3, 2], None), ("atletico_mg", [5, 1], None),
             ("sport", [1, 0], None), ("goias", [5, 3], None),
             ("quinze_novembro_campo_bom_2004", [6, 5], None), ("vitoria", [3, 0], None),
             ("ceara", [6, 3], None), ("cruzeiro", [5, 4], None),
             ("ipatinga_mg_2006", [3, 2], None), ("fluminense", [2, 1], None),
             ("brasiliense", [5, 3], None), ("botafogo", [3, 3], None),
             ("botafogo", [3, 3], [5, 4]), ("vasco", [2, 2], [5, 4]),
             ("vasco", [1, 1], None), ("coritiba", [3, 2], None),
             ("atletico_go", [4, 1], None), ("gremio", [6, 5], None),
             ("ceara", [1, 0], None), ("avai", [3, 1], None),
             ("gremio", [3, 1], None), ("sao_paulo", [2, 1], None),
             ("gremio", [1, 0], None), ("goias", [4, 2], None),
             ("santos", [4, 3], None), ("flamengo", [4, 3], None),
             ("sao_paulo", [6, 2], None), ("fluminense", [3, 3], [4, 1]),
             ("internacional", [4, 3], None), ("cruzeiro", [2, 0], None),
             ("botafogo", [1, 0], None), ("gremio", [1, 1], [3, 2]),
             ("flamengo", [2, 1], None), ("palmeiras", [2, 1], None),
             ("cruzeiro", [4, 0], None), ("gremio", [2, 2], [5, 4]),
             ("sao_paulo", [1, 0], None), ("america_mg", [3, 1], None),
             ("fortaleza", [6, 1], None), ("flamengo", [5, 2], None),
             ("fluminense", [5, 2], None), ("sao_paulo", [4, 1], None),
             ("gremio", [3, 0], None), ("corinthians", [3, 2], None),
             ("vasco", [3, 2], None), ("corinthians", [1, 0], None),
             ("cruzeiro", [2, 2], [5, 4]), ("fluminense", [2, 2], [4, 3])],
        )

    def test_rejects_false_advance_and_duplicate_club(self):
        ledger = json.loads((ROOT / PATH).read_text())
        catalog = json.loads((ROOT / "config/observatory.json").read_text())
        clubs = {c["id"] for c in catalog["clubs"]}
        finals = load_documentary_accepted_copa_do_brasil_2021_2025()
        for replace, match in (
            ({"winner": "fluminense"}, "divergem"),
            ({"eliminated": "flamengo"}, "duplicado"),
            ({"penalties": [4, 5]}, "pênaltis"),
            ({"return_leg": [0, 9]}, "pênaltis"),
        ):
            invalid = deepcopy(ledger)
            tie = invalid["editions"][1 if match == "pênaltis" else 0]["ties"][0]
            tie.update(replace)
            with self.subTest(replace=replace), self.assertRaisesRegex(ValueError, match):
                validate_semifinals(invalid, finals, clubs)


    def test_2023_rejects_one_match_reused_as_both_legs(self):
        ledger = json.loads((ROOT / EARLIER_PATH).read_text())
        links = ledger["editions"][-1]["ties"][0]["match_urls"]
        links[1] = links[0] + ("&" if "?" in links[0] else "?") + "view=escalacao"
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        finals = load_documentary_accepted_copa_do_brasil_2021_2025()
        with self.assertRaisesRegex(ValueError, "Fichas"):
            validate_semifinals(ledger, finals, clubs, years=EARLIER_YEARS)

    def test_legacy_rejects_duplicate_primary_and_inconsistent_away_goals(self):
        from igfb_agent.copa_do_brasil_2016_2020_final_acceptance import load_documentary_accepted_copa_do_brasil_2016_2020
        ledger = json.loads((ROOT / LEGACY_PATH).read_text())
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        finals = load_documentary_accepted_copa_do_brasil_2016_2020()
        for change, diagnostic in (({"first_leg": [1, 2], "return_leg": [3, 2]}, "pênaltis"), ({"primary_urls": ledger["editions"][1]["ties"][0]["primary_urls"]}, "primárias")):
            candidate = deepcopy(ledger)
            tie = candidate["editions"][1]["ties"][1]
            tie.update(change)
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, diagnostic):
                validate_semifinals(candidate, finals, clubs, years=LEGACY_YEARS)

    def test_2015_penalties_reject_away_goal_winner_and_tiebreak_source_swap(self):
        from igfb_agent.copa_do_brasil_2011_2015_final_acceptance import load_documentary_accepted_copa_do_brasil_2011_2015
        from igfb_agent.copa_do_brasil_semifinal_documentary import PRE_LEGACY_PATH, PRE_LEGACY_YEARS
        ledger = json.loads((ROOT / PRE_LEGACY_PATH).read_text())
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        finals = load_documentary_accepted_copa_do_brasil_2011_2015()
        alternative = deepcopy(ledger)
        alternative["editions"][1]["ties"][1]["return_leg"] = [3, 2]
        with self.assertRaisesRegex(ValueError, "pênaltis"):
            validate_semifinals(alternative, finals, clubs, years=PRE_LEGACY_YEARS)
        ledger["editions"][1]["tiebreak_evidence_url"] = ledger["editions"][1]["fixture_url"]
        with self.assertRaisesRegex(ValueError, "desempate"):
            validate_semifinals(ledger, finals, clubs, years=PRE_LEGACY_YEARS)

    def test_2011_archive_requires_phase_confirmation(self):
        from igfb_agent.copa_do_brasil_2011_2015_final_acceptance import load_documentary_accepted_copa_do_brasil_2011_2015
        from igfb_agent.copa_do_brasil_semifinal_documentary import ARCHIVAL_PATH, ARCHIVAL_YEARS
        ledger = json.loads((ROOT / ARCHIVAL_PATH).read_text())
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        finals = load_documentary_accepted_copa_do_brasil_2011_2015()
        del ledger["editions"][0]["phase_confirmation_url"]
        with self.assertRaisesRegex(ValueError, "fase de 2011"):
            validate_semifinals(ledger, finals, clubs, years=ARCHIVAL_YEARS)

    def test_2010_needs_both_phase_sources_when_match_cards_lack_phase(self):
        from igfb_agent.copa_do_brasil_2008_2010_final_acceptance import load_documentary_accepted_copa_do_brasil_2008_2010
        from igfb_agent.copa_do_brasil_semifinal_documentary import ARCHIVAL_2010_PATH
        ledger = json.loads((ROOT / ARCHIVAL_2010_PATH).read_text())
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        finals = load_documentary_accepted_copa_do_brasil_2008_2010()
        del ledger["editions"][0]["phase_participants_url"]
        with self.assertRaisesRegex(ValueError, "fase de 2010"):
            validate_semifinals(ledger, finals, clubs, years=(2010,))


    def test_2009_requires_away_goal_and_official_return_evidence(self):
        from igfb_agent.copa_do_brasil_2008_2010_final_acceptance import load_documentary_accepted_copa_do_brasil_2008_2010
        from igfb_agent.copa_do_brasil_semifinal_documentary import ARCHIVAL_2009_PATH
        ledger = json.loads((ROOT / ARCHIVAL_2009_PATH).read_text())
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        finals = load_documentary_accepted_copa_do_brasil_2008_2010()
        for mutation, error in (
            (lambda e: e.pop("regulation_reproduction_url"), "desempate de 2009"),
            (lambda e: e["ties"][1].pop("return_club_archive_url"), "Fonte oficial do clube"),
            (lambda e: e["ties"][0].update(winner_home_first=True), "não demonstram"),
            (lambda e: e["ties"][0].update(penalties=[5,4]), "não demonstram"),
            (lambda e: e["ties"][0].update(decision="aggregate"), "não demonstram"),
        ):
            copy = deepcopy(ledger)
            mutation(copy["editions"][0])
            with self.assertRaisesRegex(ValueError, error):
                validate_semifinals(copy, finals, clubs, years=(2009,))


    def test_2008_requires_penalty_evidence_and_equal_away_goals(self):
        from igfb_agent.copa_do_brasil_2008_2010_final_acceptance import load_documentary_accepted_copa_do_brasil_2008_2010
        from igfb_agent.copa_do_brasil_semifinal_documentary import ARCHIVAL_2008_PATH
        ledger = json.loads((ROOT / ARCHIVAL_2008_PATH).read_text())
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        finals = load_documentary_accepted_copa_do_brasil_2008_2010()
        for changes, error in (
            ({"penalty_evidence_url": None}, "pênaltis de 2008"),
            ({"penalties": None}, "pênaltis de 2008"),
            ({"penalties": [4, 5]}, "não demonstram"),
            ({"first_leg": [0, 1]}, "não demonstram"),
        ):
            copy = deepcopy(ledger)
            copy["editions"][0]["ties"][0].update(changes)
            with self.assertRaisesRegex(ValueError, error):
                validate_semifinals(copy, finals, clubs, years=(2008,))

    def test_early_historical_retains_finalist_identity_and_isolates_ipatinga(self):
        from igfb_agent.copa_do_brasil_2001_2003_2006_final_acceptance import load_documentary_accepted_copa_do_brasil_2001_2003_2006
        from igfb_agent.copa_do_brasil_historical_result_overlay import load_overlay
        from igfb_agent.copa_do_brasil_semifinal_documentary import EARLY_HISTORICAL_PATH, EARLY_HISTORICAL_YEARS
        ledger = json.loads((ROOT / EARLY_HISTORICAL_PATH).read_text())
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        finals = load_documentary_accepted_copa_do_brasil_2001_2003_2006()
        for mutation, error in (
            (lambda d: d["editions"][1].pop("isolated_identity"), "Ipatinga"),
            (lambda d: d["editions"][2].pop("regulation_reproduction_url"), "desempate de 2007"),
            (lambda d: d["editions"][2]["ties"][1].update(winner_home_first=False), "não demonstram"),
            (lambda d: d["editions"][0]["ties"][1].update(winner="paulista"), "sem catálogo"),
            (lambda d: d["editions"][0]["ties"][0].update(eliminated="ipatinga_mg_2006"), "sem catálogo"),
        ):
            copy = deepcopy(ledger)
            mutation(copy)
            with self.assertRaisesRegex(ValueError, error):
                validate_semifinals(copy, finals, clubs, years=EARLY_HISTORICAL_YEARS, historical_finals=load_overlay())
        with self.assertRaisesRegex(ValueError, "sem vínculo documental"):
            validate_semifinals(ledger, finals, clubs, years=EARLY_HISTORICAL_YEARS)

    def test_older_historical_requires_archives_and_protects_isolated_identity(self):
        from igfb_agent.copa_do_brasil_2001_2003_2006_final_acceptance import load_documentary_accepted_copa_do_brasil_2001_2003_2006
        from igfb_agent.copa_do_brasil_historical_result_overlay import load_overlay
        from igfb_agent.copa_do_brasil_semifinal_documentary import OLDER_HISTORICAL_PATH, OLDER_HISTORICAL_YEARS
        ledger = json.loads((ROOT / OLDER_HISTORICAL_PATH).read_text())
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        finals = load_documentary_accepted_copa_do_brasil_2001_2003_2006()
        for mutation, error in (
            (lambda d: d["editions"][0]["ties"][0].pop("archival_result_urls"), "placar de 2002"),
            (lambda d: d["editions"][0]["ties"][1]["archival_result_urls"].reverse(), "placar de 2002"),
            (lambda d: d["editions"][2]["isolated_identity"].update(locality="Piracicaba"), "15 de Novembro"),
            (lambda d: d["editions"][1]["ties"][1].update(eliminated="quinze_novembro_campo_bom_2004"), "sem catálogo"),
        ):
            copy = deepcopy(ledger)
            mutation(copy)
            with self.assertRaisesRegex(ValueError, error):
                validate_semifinals(copy, finals, clubs, years=OLDER_HISTORICAL_YEARS, historical_finals=load_overlay())

    def test_classic_archive_scopes_away_goal_penalties_and_ponte_identity(self):
        from igfb_agent.copa_do_brasil_1998_2000_final_acceptance import load_documentary_accepted_copa_do_brasil_1998_2000
        from igfb_agent.copa_do_brasil_2001_2003_2006_final_acceptance import load_documentary_accepted_copa_do_brasil_2001_2003_2006
        from igfb_agent.copa_do_brasil_semifinal_documentary import CLASSIC_HISTORICAL_PATH, CLASSIC_HISTORICAL_YEARS
        ledger = json.loads((ROOT / CLASSIC_HISTORICAL_PATH).read_text())
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        finals = [*load_documentary_accepted_copa_do_brasil_1998_2000(), *load_documentary_accepted_copa_do_brasil_2001_2003_2006()]
        for mutation, error in (
            (lambda d: d["editions"][0].pop("tiebreak_evidence_url"), "visitante de 1998"),
            (lambda d: d["editions"][0]["ties"][0].update(winner_home_first=False), "não demonstram"),
            (lambda d: d["editions"][1]["ties"][0].update(penalties=[5, 4]), "Pênaltis de 1998"),
            (lambda d: d["editions"][2]["ties"][1].pop("archival_result_urls"), "placar de 1998"),
            (lambda d: d["editions"][3]["isolated_identity"].update(locality="São Paulo"), "Identidade documental isolada"),
        ):
            copy = deepcopy(ledger)
            mutation(copy)
            with self.assertRaisesRegex(ValueError, error):
                validate_semifinals(copy, finals, clubs, years=CLASSIC_HISTORICAL_YEARS)
