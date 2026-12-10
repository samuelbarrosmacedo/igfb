"""Finite Libertadores semifinals. Foreign clubs have no IGFB IDs or results."""
from datetime import date
import json
from pathlib import Path
from urllib.parse import urlparse

from .candidates import ROOT
from .copa_do_brasil_final_review import _score_pair
from .libertadores_final_acceptance import load_documentary_accepted_libertadores_finals
from .libertadores_final_review import build_review as build_final_review

PATH = "config/libertadores_semifinal_documentary_2023_2025.json"
YEARS = (2023, 2024, 2025)
SCOPE = "libertadores_semifinal_documentary_only"
EXTERNAL = {"Boca Juniors": "AR", "River Plate": "AR", "Peñarol": "UY",
            "Racing Club": "AR", "LDU Quito": "EC"}


def _club_key(club, catalog):
    if isinstance(club, str) and club in catalog:
        return ("BR", club)
    if isinstance(club, dict) and set(club) == {"name", "country"}:
        name, country = club["name"], club["country"]
        if isinstance(name, str) and name in EXTERNAL and EXTERNAL[name] == country:
            return (country, name)
    raise ValueError("Clube sem identidade ou contexto externo inválido")


def _conmebol_url(value):
    if not isinstance(value, str):
        return False
    url = urlparse(value)
    # The Boca historical retrospective is on a second CONMEBOL portal,
    # but explicitly identifies the matches as the 2023 Libertadores.
    return (url.scheme == "https" and url.netloc == "gol.conmebol.com" and not url.fragment
            and (url.path.startswith("/libertadores/")
                 or url.path == "/sudamericana/en/news/home-brazil-boca-add-another-chapter-their-legend-brazilian-soil"))


def validate_semifinals(ledger, finals, final_review, catalog):
    if (ledger["schema_version"] != 1 or ledger["scope"] != SCOPE
            or type(ledger["approved_results"]) is not int or ledger["approved_results"] != 0
            or ledger["ranking_authorized"] is not False):
        raise ValueError("Semifinais exigem modo documental sem ranking")
    date.fromisoformat(ledger["checked_on"])
    if [e["year"] for e in ledger["editions"]] != list(YEARS):
        raise ValueError("Lote de semifinais incompleto ou duplicado")
    rows, external_ties, brazilian_eliminations = [], 0, 0
    for e in ledger["editions"]:
        year, eid = e["year"], e["edition_id"]
        if eid != f"libertadores:{year}" or len(e["ties"]) != 2:
            raise ValueError("O calendário exige duas chaves por edição")
        final = final_review[eid]
        expected_winners = {
            _club_key(r.club, catalog) for r in finals
            if r.edition_id == eid and r.competition == "libertadores" and r.approved is True
            and r.outcome in ("champion", "runner_up")
        }
        external_finalist = final.get("external_runner_up")
        if external_finalist is not None:
            expected_winners.add(_club_key(external_finalist, catalog))
        seen, winners, sources, ties = set(), set(), set(), []
        for tie in e["ties"]:
            w, other = (_club_key(tie[k], catalog) for k in ("winner", "eliminated"))
            if w == other or seen & {w, other}:
                raise ValueError("Clube repetido nas semifinais")
            seen.update((w, other))
            winners.add(w)
            links = tie["source_urls"]
            if (not isinstance(links, list) or not 1 <= len(links) <= 2
                    or not all(map(_conmebol_url, links)) or len(set(links)) != len(links)
                    or sources & set(links)):
                raise ValueError("Fonte CONMEBOL inválida ou reutilizada entre chaves")
            sources.update(links)
            legs, p = (tie["first_leg"], tie["return_leg"]), tie["penalties"]
            if not all(map(_score_pair, legs)):
                raise ValueError("Placar inválido")
            a, b = map(sum, zip(*legs))
            if ((p is None and a <= b)
                    or (p is not None and (a != b or not _score_pair(p) or p[0] <= p[1]))):
                raise ValueError("Agregado ou pênaltis não sustentam o vencedor")
            brazilian_eliminations += other[0] == "BR"
            external_ties += any(c[0] != "BR" for c in (w, other))
            ties.append({**tie, "aggregate": [a, b]})
        if len(expected_winners) != 2 or winners != expected_winners:
            raise ValueError("Classificados divergem da final documental")
        rows.append({**e, "ties": ties})
    return {"scope": SCOPE, "editions": rows, "ties_documented": 2 * len(rows),
            "external_context_ties": external_ties,
            "brazilian_eliminations_documented": brazilian_eliminations,
            "approved_results": 0, "ranking_authorized": False}


def build_semifinal_review(root=ROOT):
    root = Path(root)
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    ledger = json.loads((root / PATH).read_text(encoding="utf-8"))
    final_review = {e["edition_id"]: e["final"] for e in build_final_review(root=root)["editions"]}
    return validate_semifinals(ledger, load_documentary_accepted_libertadores_finals(root),
                              final_review, {c["id"] for c in catalog["clubs"]})
