"""Liga o dossiê congelado das seis finais a fichas editoriais, sem pontuar."""
import json
from pathlib import Path

from .copa_do_brasil_historical_identity_overlay import ROOT, build_overlay
from .copa_do_brasil_historical_result_overlay import load_overlay

NEW = {"brasiliense", "santo_andre", "paulista_jundiai", "figueirense"}


def reconcile_catalog(identities, finals, catalog):
    clubs = {r["id"]: r for r in catalog["clubs"]}
    sources = {r["id"]: r for r in catalog["sources"]}
    historical = {(r["edition_id"], r["outcome"]): r for r in finals if r["historical_identity_id"]}
    resolved, used = [], set()
    for row in identities:
        key = row["edition_id"], row["role"]
        cid = row["resolved_identity_id"]
        club = clubs.get(cid, {})
        proof = [sources.get(s, {}) for s in club.get("identity_source_ids", [])]
        name, city = club.get("official_name"), club.get("city")
        if (key not in historical or key in used or historical[key]["historical_identity_id"] != cid
                or club.get("state") != row["uf"] or not proof
                or not all(p.get("url") for p in proof)
                or name not in (None, row["name"])):
            raise ValueError(f"Identidade editorial incompatível: {key}")
        if cid in NEW and (name != row["name"]
                           or city != ("Brasília" if cid == "brasiliense" else row["locality"])
                           or not any(p["url"] == row["identity_url"] for p in proof)):
            raise ValueError(f"Cadastro novo sem nome, localidade ou fonte da final: {cid}")
        used.add(key)
        resolved.append(dict(edition_id=key[0], outcome=key[1], club_id=cid,
                             historical_ref=row["historical_ref"], identity_only=True))
    if len(used) != 6 or used != set(historical) or len({r["club_id"] for r in resolved}) != 6:
        raise ValueError("Conjunto de seis finais incompleto ou duplicado")
    return resolved


def build_crosswalk(root=ROOT):
    root = Path(root)
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    return reconcile_catalog(build_overlay(root)["resolved_identities"], load_overlay(root), catalog)


if __name__ == "__main__":
    print(json.dumps(build_crosswalk(), ensure_ascii=False, indent=2))
