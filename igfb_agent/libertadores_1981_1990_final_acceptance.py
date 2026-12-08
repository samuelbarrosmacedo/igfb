"""Aceite interno dos três resultados brasileiros da Libertadores de 1981–1990."""
import json
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from .decisions import materialize_approved
from .libertadores_1981_1990_final_review import COMPETITION, ROOT, build_review
from .libertadores_2011_2015_final_acceptance import reconcile_finals
from .libertadores_2016_2020_final_acceptance import (
    ARCHIVE, DIGEST, EVIDENCE_ID, SOURCE, decode_score_rows,
)
from .registry import Edition, Evidence

BRAZILIAN_YEARS = (1981, 1983, 1984)
ALIASES = {"Flamengo": "flamengo", "Grêmio": "gremio"}


def reconcile_playoff_finals(review, archive, *, years, venues, aliases, checked_at):
    edition_rows = [row for row in review["editions"] if row["claims"]]
    if tuple(row["year"] for row in edition_rows) != years:
        raise ValueError("Escopo brasileiro divergente")
    scoring_rows = dict(archive)
    if {r["year"] for r in edition_rows if r["final"]["format"] == "playoff"} != set(venues):
        raise ValueError("Escopo dos desempates divergente")
    for year, venue in venues.items():
        if len(archive[year]) != 3:
            raise ValueError(f"Desempate obrigatório ausente: {year}")
        third = archive[year][2]
        note = (third[-1] or "").strip()
        if not (note == venue or note.endswith(" " + venue)):
            raise ValueError(f"Local neutro não comprovado: {year}")
        scoring_rows[year] = [*archive[year][:2], (*third[:4], note[:-len(venue)].strip() or None)]
    return reconcile_finals({"editions": edition_rows}, scoring_rows,
                            aliases=aliases, checked_at=checked_at)


def reconcile_brazilian_finals(review, archive):
    return reconcile_playoff_finals(review, archive, years=BRAZILIAN_YEARS,
                                    venues={1981: "(in Montevideo)"}, aliases=ALIASES,
                                    checked_at="2026-12-08T21:00:00Z")


def load_playoff_results(root, *, review_builder, years, venues, aliases, checked_at):
    root = Path(root)
    source = root / ARCHIVE
    review = review_builder(root=root)
    archive = decode_score_rows(source.read_bytes(), years, max(years),
                                playoff_years=tuple(venues))
    decisions = reconcile_playoff_finals(review, archive, years=years, venues=venues,
                                        aliases=aliases, checked_at=checked_at)
    editions = [Edition(r["edition_id"], COMPETITION, r["year"], "CONMEBOL")
                for r in review["editions"] if r["claims"]]
    evidence = [Evidence(EVIDENCE_ID, SOURCE, DIGEST, "historical_archive")]
    with TemporaryDirectory(prefix="igfb-libertadores-") as tmp:
        copyfile(source, Path(tmp) / f"{EVIDENCE_ID}.bin")
        return materialize_approved(decisions, editions, evidence, archive_root=tmp)


def load_documentary_accepted_libertadores_1981_1990(root=ROOT):
    return load_playoff_results(root, review_builder=build_review, years=BRAZILIAN_YEARS,
                                venues={1981: "(in Montevideo)"}, aliases=ALIASES,
                                checked_at="2026-12-08T21:00:00Z")


if __name__ == "__main__":
    rows = load_documentary_accepted_libertadores_1981_1990()
    print(json.dumps({"accepted_results": len(rows), "editions": list(BRAZILIAN_YEARS),
                      "ranking_authorized": False}, ensure_ascii=False))
