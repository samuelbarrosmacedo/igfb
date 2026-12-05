"""Revisão documental isolada das finais da Libertadores de 1991–1995."""
from datetime import date
import json
from pathlib import Path
from urllib.parse import urlparse

from .candidates import ROOT

PATH = ROOT / "config/libertadores_1991_1995_final_candidates.json"
COMPETITION = "libertadores"
YEARS = (1991, 1992, 1993, 1994, 1995)
ROLES = ("champion", "runner_up")
EXPECTED_BR = {
    1991: (), 1992: (("champion", "sao_paulo"),), 1993: (("champion", "sao_paulo"),),
    1994: (("runner_up", "sao_paulo"),), 1995: (("champion", "gremio"),),
}
EXPECTED_EXTERNAL = {
    1991: {"champion": ("CL", "Colo-Colo"), "runner_up": ("PY", "Olimpia")},
    1992: {"runner_up": ("AR", "Newell’s Old Boys")}, 1993: {"runner_up": ("CL", "Universidad Católica")},
    1994: {"champion": ("AR", "Vélez Sarsfield")}, 1995: {"runner_up": ("CO", "Atlético Nacional")},
}
DATES = {
    1991: ("1991-05-29", "1991-06-05"),
    1992: ("1992-06-10", "1992-06-17"),
    1993: ("1993-05-19", "1993-05-26"),
    1994: ("1994-08-24", "1994-08-31"),
    1995: ("1995-08-23", "1995-08-30"),
}
SCORES = {
    1991: ([0,0], [3,0]),
    1992: ([0,1], [1,0]),
    1993: ([5,1], [0,2]),
    1994: ([1,0], [0,1]),
    1995: ([3,1], [1,1]),
}
PENALTIES = {1992: [3, 2], 1994: [5, 3]}
TIME_FORMAT_SUPPORT = {
    1992: "https://www.saopaulofc.net/minuto-a-minuto-do-jogo-em-que-a-america-foi-conquistada/",
    1994: "https://velez.com.ar/homenajes/notas/2018/08/30/152407_velez-campeon-de-america-1994",
}
PUBLISHER_DOMAINS = {
    "São Paulo": {"www.saopaulofc.net"}, "Vélez": {"velez.com.ar"}, "Grêmio": {"gremio.net"},
    "TVN (registro contemporâneo)": {"www.tvn.cl"},
    "La Época (fac-símile contemporâneo no acervo Colo-Colo)": {"memoriacolocolina.cl"},
}
LA_EPOCA = "https://memoriacolocolina.cl/wp-content/uploads/2021/05/la-epoca-cc-campeon.pdf#page=9"


def _score(value):
    return isinstance(value, list) and len(value) == 2 and all(type(n) is int and n >= 0 for n in value)


def _source(source):
    if set(source) != {"publisher", "url", "legs"} or not isinstance(source["url"], str):
        return False
    url = urlparse(source["url"])
    legs = source["legs"]
    return (url.scheme == "https" and bool(url.path.strip("/"))
            and url.netloc in PUBLISHER_DOMAINS.get(source["publisher"], set())
            and (source["publisher"] != "La Época (fac-símile contemporâneo no acervo Colo-Colo)"
                 or source["url"] == LA_EPOCA)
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
                or set(evidence) != {
                    "evidence_id", "checked_on", "source_archived", "sources", "time_format_support"}
                or not isinstance(sources, list) or not sources or not all(_source(s) for s in sources)
                or len({s["url"] for s in sources}) != len(sources)
                or {leg for s in sources for leg in s["legs"]} != {1, 2}):
            raise ValueError("Evidência primária de ida ou volta ausente ou inválida")
        time_source = TIME_FORMAT_SUPPORT.get(year)
        if evidence["time_format_support"] != ({"kind": "primary_club_chronology", "url": time_source}
                                                if time_source is not None else None) or (
                time_source is not None and not any(s["url"] == time_source and 2 in s["legs"] for s in sources)):
            raise ValueError("Evidência de formato dos pênaltis divergente")
        date.fromisoformat(evidence["checked_on"])
        matches = final["matches"]
        if tuple(m["played_on"] for m in matches) != DATES[year] or final["format"] != "two_legs":
            raise ValueError("Datas de realização ou formato divergentes da edição")
        for i, m in enumerate(matches):
            normal, total = m["score_90"], m["score_final"]
            extension, pens = m["extra_time_goals"], m["penalties"]
            expected_pens = PENALTIES.get(year) if i == 1 else None
            if (not _score(normal) or not _score(total) or m["extra_time"] is not False
                    or extension is not None or total != normal or pens != expected_pens
                    or (pens is not None and not _score(pens))):
                raise ValueError("Placar, prorrogação ou pênaltis divergentes")
        if tuple(m["score_90"] for m in matches) != SCORES[year]:
            raise ValueError("Placares regulares divergentes da edição")
        aggregate = [sum(m["score_final"][i] for m in matches) for i in range(2)]
        if (not _score(final["aggregate"]) or final["aggregate"] != aggregate
                or (year in PENALTIES and aggregate[0] != aggregate[1])
                or (year not in PENALTIES and aggregate[0] <= aggregate[1])):
            raise ValueError("Agregado ou critério de decisão divergente")
        br = []
        for role in ROLES:
            side = final[role]
            if side.get("country") == "BR":
                if (set(side) != {"country", "club_id"} or side["club_id"] not in catalog_ids
                        or role in EXPECTED_EXTERNAL.get(year, {})):
                    raise ValueError("Finalista brasileiro sem referência canônica")
                br.append((role, side["club_id"]))
            elif (set(side) != {"country", "name"} or (side["country"], side["name"])
                  != EXPECTED_EXTERNAL.get(year, {}).get(role)):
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
