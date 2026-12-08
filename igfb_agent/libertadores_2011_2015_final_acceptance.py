"""Aceite documental interno da Libertadores de 2011–2015, sem pontuação."""
import json
from pathlib import Path
import re
from shutil import copyfile
from tempfile import TemporaryDirectory

from .decisions import Decision, materialize_approved
from .libertadores_2016_2020_final_acceptance import (
    ARCHIVE, DIGEST, EVIDENCE_ID, SOURCE, decode_score_rows,
)
from .libertadores_2011_2015_final_review import COMPETITION, ROOT, YEARS, build_review
from .registry import Edition, Evidence

ALIASES = {"Santos": "santos", "Corinthians": "corinthians",
           "Atlético Mineiro": "atletico_mg", "Nacional (Asunción)": "Nacional",
           "San Lorenzo de Almagro": "San Lorenzo", "San Lorenzo de Alm.": "San Lorenzo"}


def decode_archive(raw):
    return decode_score_rows(raw, YEARS, 2015)


def reconcile_finals(review, archive, *, aliases=ALIASES, checked_at="2026-12-08T15:30:00Z"):
    decisions = []
    for row in review["editions"]:
        year, final = row["year"], row["final"]
        champion, runner_up = (final[r].get("club_id", final[r].get("name"))
                               for r in ("champion", "runner_up"))
        for (home, a, b, away, note), match in zip(archive[year], final["matches"], strict=True):
            home, away = (aliases.get(s.strip(), s.strip()) for s in (home, away))
            if champion == runner_up or (home, away) not in {
                    (champion, runner_up), (runner_up, champion)}:
                raise ValueError(f"Identidade divergente: {year}")
            note = (note or "").strip()
            penalty_match = re.fullmatch(r"([0-9]+)-([0-9]+) pen", note)
            if note and not penalty_match:
                raise ValueError(f"Nota de placar não reconhecida: {year}")
            goals = [int(a), int(b)]
            penalties = [int(n) for n in penalty_match.groups()] if penalty_match else None
            if home == runner_up:
                goals.reverse()
                if penalties is not None:
                    penalties.reverse()
            if goals != match["score_final"] or penalties != match["penalties"]:
                raise ValueError(f"Placar ou pênaltis divergentes: {year}")
            # O resumo comprova o desempate; uma prorrogação sem gols
            # é verificada no registro institucional, não inferida da nota.
        sources = ", ".join(s["url"] for s in row["evidence"]["sources"])
        for claim in row["claims"]:
            role = claim["outcome_claim"]
            decisions.append(Decision(
                f"libertadores-final-{year}-{role}-documental-v1", row["edition_id"],
                claim["club_id"], role, EVIDENCE_ID, "igfb:validacao-documental-v1",
                checked_at, f"Resultado corroborado no RSSSF e em fonte institucional: {sources}.",
            ))
    return decisions


def load_two_leg_results(root, *, review_builder, years, aliases, checked_at):
    root = Path(root)
    source = root / ARCHIVE
    review = review_builder(root=root)
    decisions = reconcile_finals(
        review, decode_score_rows(source.read_bytes(), years, max(years)),
        aliases=aliases, checked_at=checked_at,
    )
    editions = [Edition(r["edition_id"], COMPETITION, r["year"], "CONMEBOL")
                for r in review["editions"]]
    evidence = [Evidence(EVIDENCE_ID, SOURCE, DIGEST, "historical_archive")]
    with TemporaryDirectory(prefix="igfb-libertadores-") as tmp:
        copyfile(source, Path(tmp) / f"{EVIDENCE_ID}.bin")
        return materialize_approved(decisions, editions, evidence, archive_root=tmp)


def load_documentary_accepted_libertadores_2011_2015(root=ROOT):
    return load_two_leg_results(root, review_builder=build_review, years=YEARS,
                                aliases=ALIASES, checked_at="2026-12-08T15:30:00Z")


if __name__ == "__main__":
    rows = load_documentary_accepted_libertadores_2011_2015()
    print(json.dumps({"accepted_results": len(rows), "editions": list(YEARS),
                      "ranking_authorized": False}, ensure_ascii=False))
