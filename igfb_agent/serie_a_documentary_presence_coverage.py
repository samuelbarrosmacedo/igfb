"""Reconcile factual presence coverage without promoting sporting results."""
import json
from pathlib import Path
import re

from .serie_a_identity_review import build_identity_review
from .serie_a_standings_review import ROOT

YEARS = tuple(range(2003, 2026))
SOURCES = (
    "serie-a-2003-2005-presencas-e-transicoes-2006.json",
    "serie-a-2006-2007-presencas-e-transicoes-2008.json",
    "serie-a-2008-2009-presencas-e-transicoes-2010.json",
    "serie-a-2010-2011-presencas-e-transicoes-2012.json",
    "serie-a-2012-2013-presencas-e-transicoes-2014.json",
    "serie-a-2014-presencas-e-transicao-2015.json",
    "serie-a-2015-presencas-e-transicao-2016.json",
    "serie-a-2016-presencas-e-transicao-2017.json",
    "serie-a-2017-presencas-e-transicao-2018.json",
    "presencas-documentais-serie-a-2018-2019.json",
    "presencas-documentais-serie-a-2020-2025.json",
)


def summarize_documentary_presence_coverage(root=ROOT):
    root = Path(root)
    observed = {}

    def add(year, edition_id, clubs):
        if (year not in YEARS or year in observed
                or edition_id != f"brasileirao:{year}"
                or any(not isinstance(club, str) or not club for club in clubs)
                or len(clubs) != len(set(clubs))):
            raise ValueError(f"Presença documental inválida ou repetida: {year}")
        observed[year] = set(clubs)

    for source in SOURCES:
        ledger = json.loads((root / "docs/evidence" / source).read_bytes())
        gate = ("index_eligibility_decided" if "index_eligibility_decided" in ledger
                else "eligibility_decided")
        if (ledger["approved_results"] != 0 or ledger["ranking_authorized"] is not False
                or ledger[gate] is not False):
            raise ValueError(f"Ledger extrapola presença factual: {source}")
        for key, edition in ledger.items():
            if re.fullmatch(r"\d{4}_serie_a_presence", key):
                add(int(key[:4]), edition["edition_id"],
                    [c["club_id"] for c in edition["club_editions"]])
        for edition in ledger.get("editions", []):
            add(edition["year"], edition["edition_id"], edition["club_ids"])
    if set(observed) != set(YEARS):
        raise ValueError("Cobertura de edições documentais divergente")

    identity = build_identity_review(root)["rows"]
    years = {}
    for year, clubs in sorted(observed.items()):
        rows = [row for row in identity if row["year"] == year]
        expected_count = {2003: 24, 2004: 24, 2005: 22}.get(year, 20)
        if (len(clubs) != expected_count or len(rows) != expected_count
                or clubs != {r["club_id_candidate"] for r in rows}
                or any(r["approved"] is not False for r in rows)):
            raise ValueError(f"Presenças e identidades de referência divergem: {year}")
        years[year] = len(clubs)
    return {
        "scope": "serie_a_documentary_presence_2003_2025",
        "by_year": years,
        "editions": len(years),
        "occurrences": sum(years.values()),
        "approved_results": 0,
        "eligibility_decided": False,
        "ranking_authorized": False,
    }
