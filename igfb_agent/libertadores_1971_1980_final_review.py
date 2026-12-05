"""Geo-historical proof only; no approvals, scoring or public export."""
from datetime import date
import json
from pathlib import Path

from .candidates import ROOT

PATH = ROOT / "config/libertadores_1971_1980_final_candidates.json"
COMPETITION = "libertadores"
ROLES = ("champion", "runner_up")
YEARS = tuple(range(1971, 1981))
STAGES = ("first_leg", "second_leg", "playoff")
EXPECTED = {
    1971: [["UY","Nacional"],["AR","Estudiantes de La Plata"],"playoff",[["05-26",0,1],["06-02",1,0],["06-09",2,0]]],
    1972: [["AR","Independiente"],["PE","Universitario"],"two_legs",[["05-17",0,0],["05-24",2,1]]],
    1973: [["AR","Independiente"],["CL","Colo-Colo"],"playoff",[["05-22",1,1],["05-29",0,0],["06-06",1,1,[1,0]]]],
    1974: [["AR","Independiente"],["BR","sao_paulo"],"playoff",[["10-12",1,2],["10-16",2,0],["10-19",1,0]]],
    1975: [["AR","Independiente"],["CL","Unión Española"],"playoff",[["06-18",0,1],["06-25",3,1],["06-29",2,0]]],
    1976: [["BR","cruzeiro"],["AR","River Plate"],"playoff",[["07-21",4,1],["07-28",1,2],["07-30",3,2]]],
    1977: [["AR","Boca Juniors"],["BR","cruzeiro"],"playoff",[["09-06",1,0],["09-11",0,1],["09-14",0,0,[0,0],[5,4]]]],
    1978: [["AR","Boca Juniors"],["CO","Deportivo Cali"],"two_legs",[["11-23",0,0],["11-28",4,0]]],
    1979: [["PY","Olimpia"],["AR","Boca Juniors"],"two_legs",[["07-22",2,0],["07-27",0,0]]],
    1980: [["UY","Nacional"],["BR","internacional"],"two_legs",[["07-30",0,0],["08-06",1,0]]],
}
SOURCES = {
    1971: [["AUF","https://www.auf.org.uy/nacional-campe-oacute-n-libertadores-1971/","institutional",[1,2,3]],["RSSSF","https://www.rsssf.org/sacups/copa71.html","supplementary_date",[1,2]]],
    1972: [["AFA","https://www.afa.com.ar/4444/posts/campeones-argentinos-de-america","institutional",[1,2]]],
    1973: [["AFA","https://www.afa.com.ar/4444/posts/campeones-argentinos-de-america","institutional",[1,2,3]],["Independiente","https://clubaindependiente.com.ar/futbol/noticias/1686060404_a-50-anos-de-ser-el-mas-grande-del-continente","institutional",[1,2,3]]],
    1974: [["AFA","https://www.afa.com.ar/4444/posts/campeones-argentinos-de-america","institutional",[1,2,3]],["São Paulo FC","https://www.saopaulofc.net/almanaque-relacao-de-jogos-do-masculino/","institutional",[1,2,3]]],
    1975: [["AFA","https://www.afa.com.ar/4444/posts/campeones-argentinos-de-america","institutional",[1,2,3]]],
    1976: [["CONMEBOL","https://gol.conmebol.com/libertadores/es/news/cruzeiro-en-la-conmebol-libertadores-2026-resultados-plantel-y-calendario","institutional",[1,2,3]],["RSSSF","https://www.rsssf.org/sacups/copa76.html","supplementary_date",[1,2,3]]],
    1977: [["AFA","https://www.afa.com.ar/Sitio/posts/la-primera-copa-libertadores-de-boca","institutional",[1,2,3]],["AFA","https://www.afa.com.ar/4444/posts/campeones-argentinos-de-america","institutional",[1,2,3]]],
    1978: [["AFA","https://www.afa.com.ar/4444/posts/campeones-argentinos-de-america","institutional",[1,2]],["Boca Juniors","https://www.bocajuniors.com.ar/copas/copa-libertadores","institutional",[1,2]]],
    1979: [["Olimpia","https://www.clubolimpia.com.py/historia","institutional",[1,2]],["RSSSF","https://www.rsssf.org/sacups/copa79.html","supplementary_date",[1]]],
    1980: [["AUF","https://www.auf.org.uy/copa-libertadores-1980/","institutional",[1,2]],["Nacional","https://nacional.uy/noticias/la-demostracion-mas-grande-de-una-hinchada","institutional",[1]],["AUF","https://www.auf.org.uy/nacional-campeon-de-la-copa-libertadores-1980/","institutional",[2]]],
}
PRIMARY = {"institutional", "federation_facsimile"}


def _score(value):
    return isinstance(value, list) and len(value) == 2 and all(type(n) is int and n >= 0 for n in value)


def validate_ledger(ledger, catalog_ids):
    if (ledger["schema_version"] != 1 or ledger["competition"] != COMPETITION
            or ledger["score_order"] != list(ROLES) or ledger["ranking_authorized"] is not False
            or tuple(e["year"] for e in ledger["editions"]) != YEARS):
        raise ValueError("Escopo ou autorização divergente")
    candidates = []
    for row in ledger["editions"]:
        year, ev, final = row["year"], row["evidence"], row["final"]
        edition_id, eid = f"{COMPETITION}:{year}", f"libertadores-final-{year}"
        if (row["edition_id"] != edition_id or ev["evidence_id"] != eid
                or set(ev) != {"evidence_id", "source_archived", "checked_on", "sources"}
                or ev["source_archived"] is not False):
            raise ValueError("Evidência ausente ou inválida")
        date.fromisoformat(ev["checked_on"])
        sides = EXPECTED[year][:2]
        expected_format, expected_matches = EXPECTED[year][2:]
        sources = ev["sources"]
        if (not isinstance(sources, list) or not sources
                or any(set(s) != {"publisher", "url", "kind", "matches"} for s in sources)
                or [[s["publisher"], s["url"], s["kind"], s["matches"]] for s in sources] != SOURCES[year]
                or len({s["url"] for s in sources}) != len(sources)
                or {m for s in sources if s["kind"] in PRIMARY for m in s["matches"]}
                != set(range(1, len(expected_matches) + 1))):
            raise ValueError("Evidência primária de partida ausente ou divergente")
        if (set(final) != {"format", "champion", "runner_up", "matches"}
                or final["format"] != expected_format or len(final["matches"]) != len(expected_matches)):
            raise ValueError("Formato ou quantidade de partidas divergente")
        for i, (match, exp) in enumerate(zip(final["matches"], expected_matches, strict=True)):
            md, a, b, *extra = exp
            et, pens = (extra + [None, None])[:2]
            total = [a + et[0], b + et[1]] if et is not None else [a, b]
            if (set(match) != {"number", "stage", "played_on", "score_90", "extra_time",
                               "extra_time_goals", "score_final", "penalties"}
                    or type(match["number"]) is not int or match["number"] != i + 1
                    or match["stage"] != STAGES[i] or match["played_on"] != f"{year}-{md}"
                    or not _score(match["score_90"]) or match["score_90"] != [a, b]
                    or match["extra_time"] is not (et is not None)
                    or match["extra_time_goals"] != et or (et is not None and not _score(match["extra_time_goals"]))
                    or not _score(match["score_final"]) or match["score_final"] != total
                    or match["penalties"] != pens or (pens is not None and not _score(match["penalties"]))):
                raise ValueError("Partida, prorrogação ou pênaltis divergentes")
        expected_claims = []
        for role, (country, identity) in zip(ROLES, sides, strict=True):
            if country == "BR":
                if final[role] != {"country": country, "club_id": identity} or identity not in catalog_ids:
                    raise ValueError("Finalista brasileiro sem referência canônica")
                expected_claims.append({"outcome_claim": role, "club_id": identity, "evidence_id": eid,
                                        "approved": False, "status": "candidate_requires_review"})
            elif final[role] != {"country": country, "name": identity}:
                raise ValueError("Finalista externo é contexto sem ID")
        if row["claims"] != expected_claims or any(c["approved"] is not False for c in row["claims"]):
            raise ValueError("Alegação divergente ou aprovada")
        for claim in row["claims"]:
            candidates.append({**claim, "competition": COMPETITION, "year": year, "edition_id": edition_id,
                               "source_id": eid, "source_url": sources[0]["url"], "source_page_checked": True,
                               "source_archived": False, "claim_verification": "unverified"})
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
