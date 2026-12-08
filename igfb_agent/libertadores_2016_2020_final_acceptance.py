"""Aceite documental interno da Libertadores de 2016–2020 (sem pontuação)."""
from hashlib import sha256
import json
from pathlib import Path
import re
from shutil import copyfile
from tempfile import TemporaryDirectory

from .decisions import Decision, materialize_approved
from .libertadores_final_acceptance import ARCHIVE, DIGEST, EVIDENCE_ID, SOURCE
from .libertadores_2016_2020_final_review import COMPETITION, ROOT, YEARS, build_review
from .registry import Edition, Evidence

ALIASES = {
    "Indep. del Valle": "Independiente del Valle", "Grêmio": "gremio",
    "Flamengo": "flamengo", "Palmeiras": "palmeiras", "Santos": "santos",
}
MATCH = r"([^\n]+?) +([0-9]+)-([0-9]+) +([^\n]+?)(?: {2,}([^\n]*))? *"
SECOND = re.compile(r"^ {5}" + MATCH + r"$")


def _match(groups):
    home, goals_home, goals_away, away, note = groups
    def canonical(name):
        return ALIASES.get(name.strip(), name.strip())
    return (canonical(home), int(goals_home), int(goals_away), canonical(away),
            bool(note and note.startswith("AET")))


def decode_score_rows(raw, years, paired_until, *, playoff_years=()):
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Hash do acervo RSSSF diverge")
    html = raw.decode("latin-1")
    if "Author: Karel Stokkermans" not in html or "free to copy this document" not in html:
        raise ValueError("Atribuição ou permissão do acervo não localizada")
    year_pattern = "|".join(str(year) for year in years)
    first = re.compile(r'^<A HREF="copa([0-9]{2}|[0-9]{4})\.html">(' + year_pattern + r')</A> +' + MATCH + r"$", re.I)
    lines = html.splitlines()
    found = {}
    for i, line in enumerate(lines[:-1]):
        match = first.fullmatch(line)
        if not match:
            continue
        year = int(match[2])
        if int(match[1]) not in {year, year % 100}:
            raise ValueError(f"Link incompatível com a edição: {year}")
        if year in found:
            raise ValueError(f"Final duplicada: {year}")
        found[year] = [match.groups()[2:]]
        extra_matches = 2 if year in playoff_years else int(year <= paired_until)
        for n in range(1, extra_matches + 1):
            followup = SECOND.fullmatch(lines[i + n]) if i + n < len(lines) else None
            if not followup:
                raise ValueError(f"Partida {n + 1} ausente: {year}")
            found[year].append(followup.groups())
    if tuple(sorted(found)) != tuple(years):
        raise ValueError("Edições ausentes no acervo de finais")
    return found

def decode_archive(raw):
    return {year: [_match(groups) for groups in rows]
            for year, rows in decode_score_rows(raw, YEARS, 2018).items()}


def reconcile_finals(review, finals):
    decisions = []
    for row in review["editions"]:
        year, final = row["year"], row["final"]
        champion, runner_up = (final[r].get("club_id", final[r].get("name"))
                               for r in ("champion", "runner_up"))
        expected = final["matches"]
        if champion == runner_up or len(finals[year]) != len(expected):
            raise ValueError(f"Identidade ou formato divergente: {year}")
        for (home, a, b, away, aet), match in zip(finals[year], expected, strict=True):
            if (home, away) == (runner_up, champion) and len(expected) == 2:
                a, b = b, a
            elif (home, away) != (champion, runner_up):
                raise ValueError(f"Identidade divergente: {year}")
            if [a, b] != match["score_final"] or aet != match["extra_time"]:
                raise ValueError(f"Placar ou prorrogação divergente: {year}")
        sources = ", ".join(s["url"] for s in row["evidence"]["sources"])
        for claim in row["claims"]:
            role = claim["outcome_claim"]
            decisions.append(Decision(
                f"libertadores-final-{year}-{role}-documental-v1", row["edition_id"],
                claim["club_id"], role, EVIDENCE_ID, "igfb:validacao-documental-v1",
                "2026-12-08T14:30:00Z", f"Resultado corroborado no RSSSF e em fonte institucional: {sources}.",
            ))
    return decisions


def load_documentary_accepted_libertadores_2016_2020(root=ROOT):
    root = Path(root)
    archive = root / ARCHIVE
    review = build_review(root=root)
    decisions = reconcile_finals(review, decode_archive(archive.read_bytes()))
    editions = [Edition(r["edition_id"], COMPETITION, r["year"], "CONMEBOL")
                for r in review["editions"]]
    evidence = [Evidence(EVIDENCE_ID, SOURCE, DIGEST, "historical_archive")]
    with TemporaryDirectory(prefix="igfb-libertadores-") as tmp:
        copyfile(archive, Path(tmp) / f"{EVIDENCE_ID}.bin")
        return materialize_approved(decisions, editions, evidence, archive_root=tmp)


if __name__ == "__main__":
    rows = load_documentary_accepted_libertadores_2016_2020()
    print(json.dumps({"accepted_results": len(rows), "editions": list(YEARS),
                      "ranking_authorized": False}, ensure_ascii=False))
