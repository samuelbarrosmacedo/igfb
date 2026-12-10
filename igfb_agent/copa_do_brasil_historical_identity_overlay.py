"""Resolução documental de identidade, sem promover resultados ou o catálogo."""
import json
from pathlib import Path

from .copa_do_brasil_historical_final_review import ROOT, ROLES, build_review
from .serie_a_identity_review import CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW, PROPOSED_CATALOG_CLUBS, PROPOSED_IDENTITY_SOURCES

REUSE = {
    1990: "goias", 1991: "criciuma", 2002: "brasiliense",
    2004: "santo_andre", 2007: "figueirense",
}
PAULISTA_ID = "paulista_jundiai"
PAULISTA_FPF = "https://www.futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=15154"
BRASILIENSE_DATED_FINAL = "https://rsssfbrasil.com/tablesae/cbr2002.htm"


def resolve_identities(review, catalog_ids, proposals):
    editions = review["editions"]
    if tuple(r["year"] for r in editions) != (1990, 1991, 2002, 2004, 2005, 2007):
        raise ValueError("Edições da fila histórica divergentes")
    if PAULISTA_ID in proposals:
        raise ValueError("Identidade Paulista precisa ser reconciliada com o registro preexistente")
    resolved, seen = [], set()
    for row in editions:
        year = row["year"]
        role = row["proposal"]["outcome_claim"]
        side = row["final"][role]
        counterpart = row["final"][ROLES[1 - ROLES.index(role)]]["club_id"]
        new_id = REUSE.get(year, PAULISTA_ID)
        if side["club_id"] is not None or counterpart not in catalog_ids or new_id in catalog_ids | seen:
            raise ValueError("Conflito com catálogo ou identidade duplicada")
        if year == 2005:
            if (side["name"], side["locality"], side["uf"]) != ("Paulista Futebol Clube", "Jundiaí", "SP"):
                raise ValueError("Paulista exige identidade de Jundiaí")
            support = PAULISTA_FPF
            scope = "novo_identificador_historico"
        else:
            proposed = proposals.get(new_id)
            if (not proposed or proposed["state"] != side["uf"]
                    or proposed["official_name"] not in (None, side["name"])
                    or proposed["city"] not in (None, side["locality"])):
                raise ValueError("Identidade da Série A incompatível")
            support = PROPOSED_IDENTITY_SOURCES[proposed["identity_source_ids"][0]]
            scope = "identificador_reutilizado_da_serie_a"
        seen.add(new_id)
        resolved.append({
            "edition_id": row["edition_id"], "role": role,
            "historical_ref": side["historical_ref"], "resolved_identity_id": new_id,
            "catalog_club_id": None, "name": side["name"], "locality": side["locality"],
            "uf": side["uf"], "identity_url": row["evidence"]["identity_url"],
            "identity_support_url": support, "identity_scope": scope,
            "results_status": "aguarda_aceite_documental",
            "dated_result_source": BRASILIENSE_DATED_FINAL if year == 2002 else None,
        })
    return {"resolved_identities": resolved, "results_added": 0, "ranking_authorized": False}


def build_overlay(root=ROOT):
    root = Path(root)
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    proposals = {p["id"]: p for p in PROPOSED_CATALOG_CLUBS}
    return resolve_identities(build_review(root=root), {r["id"] for r in catalog["clubs"]} - CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW, proposals)


if __name__ == "__main__":
    result = build_overlay()
    print(json.dumps({"resolved_identities": len(result["resolved_identities"]),
                      "results_added": result["results_added"],
                      "ranking_authorized": result["ranking_authorized"]}))
