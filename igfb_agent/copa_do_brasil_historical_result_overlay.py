"""Seis finais históricas aceitas para consulta interna, sem efeitos no ranking."""
from collections import Counter
import json

from .copa_do_brasil_documentary_coverage import summarize_coverage
from .copa_do_brasil_historical_final_review import ROOT, ROLES, build_review
from .copa_do_brasil_historical_identity_overlay import build_overlay

SUMMARY = "https://rsssf.org/tablesb/brazcuphist.html"
# Placares normalizados em ordem campeão–vice, não na ordem dos mandos.
# Os cinco registros do sumário conferem com as fontes institucionais do dossiê.
# Em 2002 o sumário erra a volta (2–1); a edição datada e a CBF concordam em 1–1.
EVIDENCE = {
    1990: (SUMMARY, ((1, 0), (0, 0))),
    1991: (SUMMARY, ((1, 1), (0, 0))),
    2002: ("https://rsssfbrasil.com/tablesae/cbr2002.htm", ((2, 1), (1, 1))),
    2004: ("https://rsssfbrasil.com/tablesae/cbr2004.htm", ((2, 2), (2, 0))),
    2005: ("https://rsssfbrasil.com/tablesae/cbr2005.htm", ((2, 0), (0, 0))),
    2007: (SUMMARY, ((1, 1), (1, 0))),
}
CONFLICTS = {2002: {"source": SUMMARY, "second_leg_champion_runner_up": [2, 1],
                    "resolution": "Edição datada, de Daniel Dalence Garcia e Marcelo Leme de Arruda, e CBF confirmam 1–1."}}


def reconcile(editions, identities):
    index = {(r["edition_id"], r["role"]): r for r in identities}
    if len(index) != len(identities) or len(index) != len(EVIDENCE):
        raise ValueError("Fila de identidades histórica incompleta ou duplicada")
    out, used = [], set()
    for edition in editions:
        year, edition_id = edition["year"], edition["edition_id"]
        final = edition["final"]
        if year not in EVIDENCE:
            raise ValueError("Edição fora do recorte documental")
        source, expected = EVIDENCE[year]
        normalized = tuple(tuple(leg["score_home_away"][::1 if leg["home"] == "champion" else -1])
                           for leg in final["legs"])
        if normalized != expected:
            raise ValueError("Placares históricos divergem das fontes")
        for role in ROLES:
            side = final[role]
            identity = index.get((edition_id, role))
            if identity is not None:
                if (side["club_id"] is not None or identity["catalog_club_id"] is not None
                        or not identity["resolved_identity_id"] or side.get("historical_ref") != identity["historical_ref"]):
                    raise ValueError("Identidade histórica incompatível ou promovida")
                used.add((edition_id, role))
            elif side["club_id"] is None:
                raise ValueError("Identidade histórica não conciliada")
            out.append({"year": year, "edition_id": edition_id, "outcome": role,
                        "catalog_club_id": side["club_id"],
                        "historical_identity_id": identity["resolved_identity_id"] if identity else None,
                        "evidence_url": source, "institutional_evidence": edition["evidence"],
                        "source_disagreement": CONFLICTS.get(year),
                        "decided_by": final["decided_by"], "ranking_authorized": False})
        if out[-2]["catalog_club_id"] == out[-1]["catalog_club_id"]:
            raise ValueError("A dupla exige exatamente um clube fora do catálogo")
    expected_keys = {(year, role) for year in EVIDENCE for role in ROLES}
    if used != set(index) or Counter((r["year"], r["outcome"]) for r in out) != dict.fromkeys(expected_keys, 1):
        raise ValueError("Edição sem desfecho, duplicidade ou identidade sem resultado")
    return out


def load_overlay(root=ROOT):
    return reconcile(build_review(root=root)["editions"], build_overlay(root)["resolved_identities"])


def summarize_internal_coverage(root=ROOT):
    live_catalog = summarize_coverage(root)
    historical = load_overlay(root)
    if set(live_catalog["pending_identity_editions"]) != {r["year"] for r in historical}:
        raise ValueError("A cobertura do catálogo e a fila histórica se sobrepõem")
    return {"validated_internal_finals": live_catalog["validated_finals"] + len(historical) // 2,
            "validated_internal_results": sum(live_catalog["validated_results"].values()) + len(historical),
            "finals_with_catalog_ids": live_catalog["validated_finals"],
            "finals_with_internal_identity": len(historical) // 2,
            "ranking_authorized": False}


if __name__ == "__main__":
    print(json.dumps(summarize_internal_coverage(), ensure_ascii=False))
