"""Geo-historical proof only; no approvals, scoring or public export."""
from datetime import date
import json
from pathlib import Path

from .candidates import ROOT

PATH = ROOT / "config/libertadores_1981_1990_final_candidates.json"
COMPETITION = "libertadores"
ROLES = ("champion", "runner_up")
YEARS = tuple(range(1981, 1991))
STAGES = ("first_leg", "second_leg", "playoff")
EXPECTED = {
    1981: (["BR","flamengo"], ["CL","Cobreloa"], "playoff", [["11-13",2,1],["11-20",0,1],["11-23",2,0]]),
    1982: (["UY","Peñarol"], ["CL","Cobreloa"], "two_legs", [["11-26",0,0],["11-30",1,0]]),
    1983: (["BR","gremio"], ["UY","Peñarol"], "two_legs", [["07-22",1,1],["07-28",2,1]]),
    1984: (["AR","Independiente"], ["BR","gremio"], "two_legs", [["07-24",1,0],["07-27",0,0]]),
    1985: (["AR","Argentinos Juniors"], ["CO","América de Cali"], "playoff", [["10-17",1,0],["10-22",0,1],["10-24",1,1,[0,0],[5,4]]]),
    1986: (["AR","River Plate"], ["CO","América de Cali"], "two_legs", [["10-22",2,1],["10-29",1,0]]),
    1987: (["UY","Peñarol"], ["CO","América de Cali"], "playoff", [["10-21",0,2],["10-28",2,1],["10-31",0,0,[1,0]]]),
    1988: (["UY","Nacional"], ["AR","Newell’s Old Boys"], "two_legs", [["10-19",0,1],["10-26",3,0,[0,0]]]),
    1989: (["CO","Atlético Nacional"], ["PY","Olimpia"], "two_legs", [["05-24",0,2],["05-31",2,0,None,[5,4]]]),
    1990: (["PY","Olimpia"], ["EC","Barcelona SC"], "two_legs", [["10-03",2,0],["10-10",1,1]]),
}
SOURCES = {
    1981: [
        ["CONMEBOL","https://gol.conmebol.com/libertadores/pt-br/news/la-conmebol-libertadores-1981-el-flamengo-de-zico-rumbo-la-gloria","institutional",[1,2,3]],
        ["Revista CONMEBOL","https://www.spfcpedia.com.br/ebooks/2021-04-29_revista-conmebol_026.pdf#page=47","federation_facsimile",[1,2,3]],
    ],
    1982: [
        ["AUF","https://www.auf.org.uy/pe-ntilde-arol-campe-oacute-n-de-am-eacute-rica-1982/","institutional",[1,2]],
    ],
    1983: [
        ["Grêmio","https://gremio.net/titulos/titulo/41","institutional",[1,2]],
    ],
    1984: [
        ["AFA","https://www.afa.com.ar/4444/posts/campeones-argentinos-de-america","institutional",[1,2]],
    ],
    1985: [
        ["Revista CONMEBOL","https://www.spfcpedia.com.br/ebooks/2021-04-29_revista-conmebol_026.pdf#page=48","federation_facsimile",[1,2,3]],
        ["Argentinos Juniors","https://argentinosjuniors.com.ar/noticias/depto-de-historia/campeones-de-america/","institutional",[1,2,3]],
        ["Argentinos Juniors","https://argentinosjuniors.com.ar/noticias/depto-de-historia/gloria-eterna/","institutional",[3]],
    ],
    1986: [
        ["Revista CONMEBOL","https://www.spfcpedia.com.br/ebooks/2021-04-29_revista-conmebol_026.pdf#page=48","federation_facsimile",[1,2]],
    ],
    1987: [
        ["AUF","https://www.auf.org.uy/pe-ntilde-arol-campe-oacute-n-de-am-eacute-rica-1987/","institutional",[1,2,3]],
        ["FIFA","https://inside.fifa.com/es/news/friday--the-week-in-numbers-3010952","institutional",[3]],
        ["RSSSF","https://rsssf.org/sacups/copalibcol.html","supplementary_date",[1]],
    ],
    1988: [
        ["AUF","https://www.auf.org.uy/nacional-campe-oacute-n-de-1988/","institutional",[1,2]],
        ["Revista CONMEBOL","https://www.spfcpedia.com.br/ebooks/2021-04-29_revista-conmebol_026.pdf#page=48","federation_facsimile",[1]],
    ],
    1989: [
        ["Atlético Nacional","https://atlnacional.com.co/el-camino-hacia-el-titulo/","institutional",[1,2]],
        ["Revista CONMEBOL","https://www.spfcpedia.com.br/ebooks/2021-04-29_revista-conmebol_026.pdf#page=48","federation_facsimile",[1,2]],
    ],
    1990: [
        ["Revista CONMEBOL","https://www.spfcpedia.com.br/ebooks/2021-04-29_revista-conmebol_026.pdf#page=48","federation_facsimile",[1,2]],
        ["Olimpia","https://www.clubolimpia.com.py/historia","institutional",[1,2]],
    ],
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
