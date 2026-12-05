"""Revisão documental isolada das finais da Libertadores de 2016–2020."""
from datetime import date
import json
from pathlib import Path
from urllib.parse import urlparse

from .candidates import ROOT

PATH = ROOT / "config/libertadores_2016_2020_final_candidates.json"
COMPETITION = "libertadores"
YEARS = (2016, 2017, 2018, 2019, 2020)
ROLES = ("champion", "runner_up")
EXPECTED_BR = {2016: (), 2017: (("champion", "gremio"),), 2018: (),
               2019: (("champion", "flamengo"),),
               2020: (("champion", "palmeiras"), ("runner_up", "santos"))}
DATES = {
    2016: ("2016-07-20", "2016-07-27"), 2017: ("2017-11-22", "2017-11-29"),
    2018: ("2018-11-11", "2018-12-09"), 2019: ("2019-11-23",), 2020: ("2021-01-30",),
}
PUBLISHER_DOMAINS = {
    "Atlético Nacional": {"atlnacional.com.co"}, "Grêmio": {"gremio.net"},
    "FIFA": {"inside.fifa.com"}, "CONMEBOL": {"gol.conmebol.com", "cdn.conmebol.com"},
    "Palmeiras": {"www.palmeiras.com.br"},
}


def _score(value):
    return isinstance(value, list) and len(value) == 2 and all(type(n) is int and n >= 0 for n in value)


def _source(source):
    if set(source) != {"publisher", "url"} or not isinstance(source["url"], str):
        return False
    url = urlparse(source["url"])
    return (url.scheme == "https" and bool(url.path.strip("/"))
            and url.netloc in PUBLISHER_DOMAINS.get(source["publisher"], set()))


def validate_ledger(ledger, catalog_ids):
    if (ledger["schema_version"] != 1 or ledger["competition"] != COMPETITION
            or ledger["score_order"] != list(ROLES) or ledger["ranking_authorized"] is not False
            or tuple(r["year"] for r in ledger["editions"]) != YEARS):
        raise ValueError("Escopo ou autorização divergente")
    candidates = []
    for row in ledger["editions"]:
        year, evidence, final = row["year"], row["evidence"], row["final"]
        eid = evidence["evidence_id"]
        sources = evidence["sources"]
        if (row["edition_id"] != f"{COMPETITION}:{year}" or eid != f"libertadores-final-{year}"
                or evidence["source_archived"] is not False
                or set(evidence) != {"evidence_id", "checked_on", "source_archived", "sources"}
                or not isinstance(sources, list) or not sources or not all(_source(s) for s in sources)
                or len({s["url"] for s in sources}) != len(sources)):
            raise ValueError("Evidência primária ou coordenada inválida")
        date.fromisoformat(evidence["checked_on"])
        matches = final["matches"]
        if (tuple(m["played_on"] for m in matches) != DATES[year]
                or final["format"] != ("two_legs" if year <= 2018 else "single_match")):
            raise ValueError("Datas de realização ou formato divergentes da edição")
        for i, m in enumerate(matches):
            a, b = m["score_90"], m["score_final"]
            if (not _score(a) or not _score(b) or m["penalties"] is not None
                    or m["extra_time"] is not (year == 2018 and i == 1)):
                raise ValueError("Placar ou marca de prorrogação inválidos")
            if m["extra_time"]:
                if a[0] != a[1] or any(x > y for x, y in zip(a, b, strict=True)) or a == b:
                    raise ValueError("Prorrogação exige placar regulamentar empatado e evolução")
            elif a != b:
                raise ValueError("Placares sem prorrogação devem coincidir")
        normal = [sum(m["score_90"][i] for m in matches) for i in range(2)]
        if year == 2018 and normal[0] != normal[1]:
            raise ValueError("Agregado regulamentar não justifica a prorrogação")
        score = [sum(m["score_final"][i] for m in matches) for i in range(2)]
        if final["aggregate"] != (score if len(matches) == 2 else None) or score[0] <= score[1]:
            raise ValueError("Agregado ou vencedor divergente")
        br = []
        for role in ROLES:
            side = final[role]
            if side.get("country") == "BR":
                if set(side) != {"country", "club_id"} or side["club_id"] not in catalog_ids:
                    raise ValueError("Finalista brasileiro sem referência canônica")
                br.append((role, side["club_id"]))
            elif (set(side) != {"country", "name"} or side["country"] not in {"AR", "CO", "EC"}
                  or not isinstance(side["name"], str) or not side["name"].strip()):
                raise ValueError("Finalista externo é contexto sem ID")
        if tuple(br) != EXPECTED_BR[year] or [
                (c["outcome_claim"], c["club_id"]) for c in row["claims"]] != br:
            raise ValueError("Somente os finalistas brasileiros documentados geram alegações")
        for claim in row["claims"]:
            if (claim["evidence_id"] != eid or claim["approved"] is not False
                    or claim["status"] != "candidate_requires_review"):
                raise ValueError("Alegação aprovada ou sem evidência desta edição")
            candidates.append({**claim, "competition": COMPETITION, "year": year, "edition_id": row["edition_id"],
                               "source_id": eid, "source_url": sources[0]["url"],
                               "source_page_checked": True, "source_archived": False, "claim_verification": "unverified"})
    return {"schema_version": 1, "competition": COMPETITION, "editions": ledger["editions"],
            "candidates": candidates, "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    if COMPETITION not in {c["id"] for c in catalog["competitions"]}:
        raise ValueError("Competição ausente do catálogo")
    ledger = json.loads((root / PATH.relative_to(ROOT)).read_text(encoding="utf-8"))
    return validate_ledger(ledger, {c["id"] for c in catalog["clubs"]})


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
