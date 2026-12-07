"""Pesquisa de títulos mundiais: separa formatos e nunca homologa."""
import json
from datetime import date
from pathlib import Path
from urllib.parse import urlparse
from .candidates import ROOT
from .scoring import WEIGHTS

PATH = "config/world_champion_candidates.json"
EXPECTED = {
    ("world_classic", 1981): "flamengo",
    ("world_classic", 1983): "gremio",
    ("world_classic", 1992): "sao_paulo",
    ("world_classic", 1993): "sao_paulo",
    ("world_fifa_annual", 2000): "corinthians",
    ("world_fifa_annual", 2005): "sao_paulo",
    ("world_fifa_annual", 2006): "internacional",
    ("world_fifa_annual", 2012): "corinthians",
}
COVERAGE = {
    "classic_intercontinental": sorted(set(range(1971, 2005)) - {1975, 1978}),
    "fifa_club_world_cup_annual": [2000, *range(2005, 2024)],
    "fifa_intercontinental_modern": [2024, 2025],
    "fifa_club_world_cup_expanded": [2025],
}
PREFIX = {"world_classic": "intercontinental", "world_fifa_annual": "mundial_fifa"}
CONTEXT = {
    ("classic_intercontinental", 2000): "Boca Juniors",
    ("fifa_intercontinental_modern", 2024): "Real Madrid",
    ("fifa_intercontinental_modern", 2025): "Paris Saint-Germain",
    ("fifa_club_world_cup_expanded", 2025): "Chelsea",
}

def validate_review(data, catalog):
    if (data.get("schema_version"), data.get("scope")) != (1, "world_champions_1971_2025"):
        raise ValueError("Escopo inválido")
    if type(data.get("approved_results")) is not int or data["approved_results"] != 0 or data.get("ranking_authorized") is not False:
        raise ValueError("Pesquisa não pode homologar nem autorizar ranking")
    date.fromisoformat(data["checked_on"])
    sources = data["sources"]
    for s in sources.values():
        u = urlparse(s["url"])
        if u.scheme != "https" or u.hostname not in {"www.rsssf.org", "www.fifa.com", "inside.fifa.com", "media.fifa.com"} or u.username or u.password:
            raise ValueError("Fonte inválida")
        if (s["publisher"], s["kind"]) not in {("RSSSF", "historical_reference"), ("FIFA", "institutional")}:
            raise ValueError("Procedência inválida")
    def check_sources(ids):
        if not ids or len(ids) != len(set(ids)) or any(i not in sources for i in ids):
            raise ValueError("Referência documental ausente ou duplicada")
    observed = {}
    for row in data["coverage"]:
        series = row["series"]
        if series in observed or row["years"] != COVERAGE.get(series):
            raise ValueError("Cobertura divergente")
        if row["not_held"] != ([1975, 1978] if series == "classic_intercontinental" else []):
            raise ValueError("Edições não realizadas divergentes")
        check_sources(row["sources"])
        observed[series] = len(row["years"])
    if set(observed) != set(COVERAGE):
        raise ValueError("Formato ausente")
    ids = {c["id"] for c in catalog["clubs"]}
    categories = {c["id"]: c["scoring_category"] for c in catalog["competitions"]}
    seen = {}
    for row in data["candidates"]:
        key = (row["competition"], row["year"])
        if key in seen or EXPECTED.get(key) != row["club_id"] or row["club_id"] not in ids:
            raise ValueError("Título duplicado, identidade ou edição divergente")
        if row["edition_id"] != f"{PREFIX[key[0]]}:{key[1]}" or categories.get(PREFIX[key[0]]) != key[0]:
            raise ValueError("Formato ou categoria divergente")
        if "champion" not in WEIGHTS[key[0]] or row["outcome_claim"] != "champion":
            raise ValueError("Resultado não elegível")
        if row["approved"] is not False or row["source_archived"] is not False or row["status"] != "candidate_requires_review":
            raise ValueError("Estado documental inválido")
        check_sources(row["source_ids"])
        if not any(sources[i]["kind"] == "institutional" for i in row["source_ids"]):
            raise ValueError("Confronto institucional obrigatório")
        seen[key] = row["club_id"]
    if seen != EXPECTED:
        raise ValueError("Lote incompleto")
    context = {}
    for row in data["external_champions_context"]:
        key = (row["series"], row["year"])
        if key in context or CONTEXT.get(key) != row["name"]:
            raise ValueError("Contexto externo divergente")
        check_sources([row["source_id"]])
        context[key] = row["name"]
    if context != CONTEXT:
        raise ValueError("Contexto externo incompleto")
    return {"schema_version":1, "scope":data["scope"],
            "editions_checked_by_series": observed,
            "editions_checked": sum(observed.values()),
            "candidates": data["candidates"],
            "external_champions_context": data["external_champions_context"],
            "approved_results":0, "ranking_authorized":False}

def build_review(root=ROOT):
    root = Path(root)
    return validate_review(json.loads((root / PATH).read_text(encoding="utf-8")),
                           json.loads((root / "config/observatory.json").read_text(encoding="utf-8")))

if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
