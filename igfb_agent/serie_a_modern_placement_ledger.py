"""Reconcile documented third/fourth places with accepted finalists, without scoring."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from .serie_a_acceptance import load_accepted_champions
from .serie_a_documentary_crosscheck import _crosscheck
from .serie_a_placement_2003_2011 import build_placement_review as batch_2003
from .serie_a_placement_2012_2014 import build_placement_review as batch_2012
from .serie_a_placement_2015_2017 import build_placement_review as batch_2015
from .serie_a_placement_2018_2019 import build_placement_review as batch_2018
from .serie_a_runner_up_packet import load_documentary_accepted_runner_ups
from .serie_a_standings_review import ROOT

PATH = "docs/evidence/colocacoes-documentais-serie-a-2003-2025.json"
YEARS = list(range(2003, 2026))


def _source_family(url):
    parsed = urlsplit(url)
    host = parsed.hostname or ""
    if parsed.scheme != "https" or not host or parsed.username or parsed.password:
        raise ValueError("URL da evidência sem origem HTTPS identificável")
    if any(host == domain or host.endswith("." + domain)
           for domain in ("rsssf.org", "rsssfbrasil.com")):
        return "rsssf"
    if host.endswith(".uol.com.br") or host == "uol.com.br":
        return "uol"
    return host.removeprefix("www.")


def _sources(row):
    if "sources" in row:
        result = row["sources"]
    else:
        result = [
            {"url": row["rsssf_url"], "sha256": row["rsssf_original_sha256"],
             "digest_scope": "archived_original_bytes"},
            {"url": row.get("source_url") or row["cbf_url"],
             "digest_scope": "checked_classification_transcription"},
        ]
    if len(result) != 2 or len({_source_family(s["url"]) for s in result}) != 2:
        raise ValueError("Colocação exige duas famílias de evidência distintas")
    if not any(s.get("sha256") for s in result) or any(
        s.get("sha256") is not None and not re.fullmatch(r"[0-9a-f]{64}", s["sha256"]) for s in result
    ):
        raise ValueError("Hash das fontes ausente ou inválido")
    return result


def reconcile(placements, champions, runners_up, catalog_clubs):
    if [r["year"] for r in placements] != YEARS:
        raise ValueError("Cobertura moderna incompleta ou duplicada")
    editions = []
    for row in placements:
        year = row["year"]
        known = (champions.get(year), runners_up.get(year), row["third_club_id"], row["fourth_club_id"])
        if (row["edition_id"] != f"brasileirao:{year}" or len(set(known)) != 4
                or any(club not in catalog_clubs for club in known)):
            raise ValueError("Identidade, edição ou posição duplicada/divergente")
        entry = {"edition_id": row["edition_id"], "year": year, "sources": _sources(row),
                 "positions": [{"position": pos, "club_id": club} for pos, club in zip((3, 4), known[2:], strict=True)]}
        if row.get("administrative_difference"):
            entry["administrative_difference"] = row["administrative_difference"]
        editions.append(entry)
    return {"schema_version": 1, "scope": "serie_a_documentary_placement_2003_2025",
            "placement_count": 2 * len(editions), "editions": editions, "approved_results": 0,
            "eligibility_decided": False, "ranking_authorized": False}


def build_ledger(root=ROOT):
    root = Path(root)
    records = []
    for builder in (batch_2003, batch_2012, batch_2015, batch_2018):
        batch = builder(root)
        if batch["approved_results"] != 0 or batch["ranking_authorized"] is not False:
            raise ValueError("A fonte deve ser um lote documental sem pontuação")
        records.extend(batch["editions"])
    _, editions, placements = _crosscheck(root)
    records += [dict(p, sources=e["sources"]) for p, e in zip(placements, editions, strict=True)
                if p["edition_id"] == e["edition_id"]]
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    return reconcile(records, {r.year: r.club for r in load_accepted_champions(root)},
                     {r.year: r.club for r in load_documentary_accepted_runner_ups(root)},
                     {club["id"] for club in catalog["clubs"]})


def verify_ledger(root=ROOT):
    root = Path(root)
    stored = json.loads((root / PATH).read_text(encoding="utf-8"))
    if stored != build_ledger(root):
        raise ValueError("Registro factual não reproduzível")
    return stored


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    print(json.dumps(verify_ledger() if parser.parse_args().verify else build_ledger(), ensure_ascii=False, indent=2))
