"""Semifinal observations only; never feeds ranking or the public exporter."""
from datetime import date
import json
from pathlib import Path

from .candidates import ROOT
from .copa_do_brasil_final_acceptance import load_documentary_accepted_copa_do_brasil_2021_2025
from .copa_do_brasil_final_review import _is_cbf_url, _score_pair

PATH = "config/copa_do_brasil_semifinal_documentary_2024_2025.json"
EARLIER_PATH = "config/copa_do_brasil_semifinal_documentary_2021_2023.json"
YEARS = (2024, 2025)
EARLIER_YEARS = (2021, 2022, 2023)
SCOPE = "copa_do_brasil_semifinal_documentary_only"


def validate_semifinals(ledger, finals, catalog, *, years=YEARS):
    if (ledger["schema_version"] != 1 or ledger["scope"] != SCOPE
            or type(ledger["approved_results"]) is not int or ledger["approved_results"] != 0
            or ledger["ranking_authorized"] is not False):
        raise ValueError("Semifinais têm escopo somente documental")
    date.fromisoformat(ledger["checked_on"])
    if [row["year"] for row in ledger["editions"]] != list(years):
        raise ValueError("Calendário de semifinais incompleto ou duplicado")
    rows = []
    for edition in ledger["editions"]:
        year = edition["year"]
        eid = f"copa_do_brasil:{year}"
        links = (edition["fixture_url"], edition["result_url"])
        if (edition["edition_id"] != eid or len(set(links)) != 2
                or not all(map(_is_cbf_url, links)) or len(edition["ties"]) != 2):
            raise ValueError("Vínculo das duas chaves, edição ou fontes CBF inválido")
        finalists = [f.club for f in finals if f.edition_id == eid and f.approved is True
                    and f.competition == "copa_do_brasil" and f.outcome in ("champion", "runner_up")]
        seen, winners, eliminations = set(), set(), []
        match_links = set()
        for tie in edition["ties"]:
            scorecards = tie.get("match_urls", [])
            if (not isinstance(scorecards, list) or len(scorecards) != (2 if year == 2023 else 0)
                    or not all(_is_cbf_url(url) and f"/2023/" in url and "/jogos/" in url
                               for url in scorecards)
                    or len(set(scorecards)) != len(scorecards) or match_links & set(scorecards)):
                raise ValueError("Fichas de ida e volta inválidas ou repetidas")
            match_links.update(scorecards)
            w, e = tie["winner"], tie["eliminated"]
            pair = {w, e}
            if len(pair) != 2 or seen & pair or not pair <= catalog:
                raise ValueError("Clube duplicado ou identidade sem catálogo")
            seen |= pair
            winners.add(w)
            legs, penalties = (tie["first_leg"], tie["return_leg"]), tie["penalties"]
            if not all(map(_score_pair, legs)):
                raise ValueError("Placares de ida e volta devem conter os gols dos dois clubes")
            goals_w, goals_e = map(sum, zip(*legs))
            if penalties is None:
                valid = goals_w > goals_e
            else:
                valid = goals_w == goals_e and _score_pair(penalties) and penalties[0] > penalties[1]
            if not valid:
                raise ValueError("Agregado ou pênaltis não demonstram o classificado")
            eliminations.append({**tie, "aggregate": [goals_w, goals_e]})
        if len(finalists) != 2 or winners != set(finalists):
            raise ValueError("Classificados divergem dos finalistas já validados")
        rows.append({**edition, "ties": eliminations})
    return {"scope": SCOPE, "editions": rows, "ties_documented": 2 * len(rows),
            "eliminations_documented": 2 * len(rows), "approved_results": 0,
            "ranking_authorized": False}


def build_semifinal_review(root=ROOT):
    root = Path(root)
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    clubs = {row["id"] for row in catalog["clubs"]}
    finals = load_documentary_accepted_copa_do_brasil_2021_2025(root)
    batches = [
        validate_semifinals(json.loads((root / path).read_text(encoding="utf-8")), finals, clubs, years=years)
        for path, years in ((EARLIER_PATH, EARLIER_YEARS), (PATH, YEARS))
    ]
    return {"scope": SCOPE, "editions": [e for b in batches for e in b["editions"]],
            "ties_documented": sum(b["ties_documented"] for b in batches),
            "eliminations_documented": sum(b["eliminations_documented"] for b in batches),
            "approved_results": 0, "ranking_authorized": False}
