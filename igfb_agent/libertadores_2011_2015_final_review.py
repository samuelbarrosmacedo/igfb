"""Revisão documental isolada das finais da Libertadores de 2011–2015."""
from datetime import date
import json
from pathlib import Path
from urllib.parse import urlparse

from .candidates import ROOT

PATH = ROOT / "config/libertadores_2011_2015_final_candidates.json"
COMPETITION = "libertadores"
YEARS = (2011, 2012, 2013, 2014, 2015)
ROLES = ("champion", "runner_up")
EXPECTED_BR = {2011: (("champion", "santos"),),
               2012: (("champion", "corinthians"),),
               2013: (("champion", "atletico_mg"),),
               2014: (), 2015: ()}
DATES = {
    2011: ("2011-06-15", "2011-06-22"), 2012: ("2012-06-27", "2012-07-04"),
    2013: ("2013-07-17", "2013-07-24"), 2014: ("2014-08-06", "2014-08-13"),
    2015: ("2015-07-29", "2015-08-05"),
}
PUBLISHER_DOMAINS = {
    "Santos": {"www.santosfc.com.br"}, "Atlético-MG": {"atletico.com.br"},
    "AFA": {"www.afa.com.ar"}, "San Lorenzo": {"sanlorenzo.com.ar"},
    "FIFA": {"inside.fifa.com"}, "CONMEBOL": {"gol.conmebol.com"},
}


def _score(value):
    return isinstance(value, list) and len(value) == 2 and all(type(n) is int and n >= 0 for n in value)


def _source(source):
    if set(source) != {"publisher", "url", "legs"} or not isinstance(source["url"], str):
        return False
    url = urlparse(source["url"])
    legs = source["legs"]
    return (url.scheme == "https" and bool(url.path.strip("/"))
            and url.netloc in PUBLISHER_DOMAINS.get(source["publisher"], set())
            and legs in ([1], [2], [1, 2]) and all(type(leg) is int for leg in legs))


def validate_ledger(ledger, catalog_ids):
    if (ledger["schema_version"] != 1 or ledger["competition"] != COMPETITION
            or ledger["score_order"] != list(ROLES) or ledger["ranking_authorized"] is not False
            or tuple(r["year"] for r in ledger["editions"]) != YEARS):
        raise ValueError("Escopo ou autorização divergente")
    candidates = []
    for row in ledger["editions"]:
        year, evidence, final = row["year"], row["evidence"], row["final"]
        eid, sources = evidence["evidence_id"], evidence["sources"]
        if (row["edition_id"] != f"{COMPETITION}:{year}" or eid != f"libertadores-final-{year}"
                or evidence["source_archived"] is not False
                or set(evidence) != {"evidence_id", "checked_on", "source_archived", "sources"}
                or not isinstance(sources, list) or not sources or not all(_source(s) for s in sources)
                or len({s["url"] for s in sources}) != len(sources)
                or {leg for s in sources for leg in s["legs"]} != {1, 2}):
            raise ValueError("Evidência primária de ida ou volta ausente ou inválida")
        date.fromisoformat(evidence["checked_on"])
        matches = final["matches"]
        if tuple(m["played_on"] for m in matches) != DATES[year] or final["format"] != "two_legs":
            raise ValueError("Datas de realização ou formato divergentes da edição")
        for i, m in enumerate(matches):
            normal, total = m["score_90"], m["score_final"]
            extension, pens = m["extra_time_goals"], m["penalties"]
            decider = year == 2013 and i == 1
            if (not _score(normal) or not _score(total) or m["extra_time"] is not decider
                    or (decider and (not _score(extension) or extension != [0, 0]
                                     or not _score(pens) or pens != [4, 3]))
                    or (not decider and (extension is not None or pens is not None))
                    or total != [a + b for a, b in zip(normal, extension if decider else [0, 0], strict=True)]):
                raise ValueError("Placar, prorrogação ou pênaltis divergentes")
        regulation = [sum(m["score_90"][i] for m in matches) for i in range(2)]
        aggregate = [sum(m["score_final"][i] for m in matches) for i in range(2)]
        if (not _score(final["aggregate"]) or final["aggregate"] != aggregate
                or (year == 2013 and (regulation != [2, 2] or aggregate != [2, 2]
                                     or [m["score_90"] for m in matches] != [[0, 2], [2, 0]]))
                or (year != 2013 and aggregate[0] <= aggregate[1])):
            raise ValueError("Agregado ou critério de decisão divergente")
        br = []
        for role in ROLES:
            side = final[role]
            if side.get("country") == "BR":
                if set(side) != {"country", "club_id"} or side["club_id"] not in catalog_ids:
                    raise ValueError("Finalista brasileiro sem referência canônica")
                br.append((role, side["club_id"]))
            elif (set(side) != {"country", "name"} or side["country"] not in {"AR", "MX", "PY", "UY"}
                  or not isinstance(side["name"], str) or not side["name"].strip()):
                raise ValueError("Finalista externo é contexto sem ID")
        if tuple(br) != EXPECTED_BR[year] or [
                (c["outcome_claim"], c["club_id"]) for c in row["claims"]] != br:
            raise ValueError("Somente os finalistas brasileiros documentados geram alegações")
        for claim in row["claims"]:
            if (set(claim) != {"outcome_claim", "club_id", "evidence_id", "approved", "status"}
                    or claim["evidence_id"] != eid or claim["approved"] is not False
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
