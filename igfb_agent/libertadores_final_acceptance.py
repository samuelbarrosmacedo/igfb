"""Aceite documental interno das finais únicas de 2021 a 2025."""
from hashlib import sha256
import json
from pathlib import Path
import re
from shutil import copyfile
from tempfile import TemporaryDirectory

from .decisions import Decision, materialize_approved
from .libertadores_final_review import COMPETITION, ROOT, YEARS, build_review
from .registry import Edition, Evidence

EVIDENCE_ID = "rsssf-libertadores-finais"
ARCHIVE = f"docs/evidence/{EVIDENCE_ID}.bin"
SOURCE = "https://rsssf.org/sacups/copalib.html"
DIGEST = "63e92f309df770a13aeb4d575f142a4593a7910f887832f7a750ee5c95cef629"
CLUBS = {
    "Palmeiras": "palmeiras", "Flamengo": "flamengo", "Botafogo": "botafogo",
    "Fluminense": "fluminense", "Athletico-PR": "athletico_pr",
    "Atlético Mineiro": "atletico_mg",
}


def decode_finals(raw):
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Hash do arquivo de finais da Libertadores diverge")
    html = raw.decode("latin-1")
    if "Author: Karel Stokkermans" not in html or "free to copy this document" not in html:
        raise ValueError("Atribuição ou permissão do acervo não localizada")
    candidates = re.findall(
        r'^\s*(?:<A HREF="copa20[0-9]{2}\.html">)?(202[1-5])(?:</A>)?'
        r' +([^\n]+?) +([0-9]+)-([0-9]+) +([^\n]+?) {2,}([^\n]+)$',
        html, re.I | re.M,
    )
    rows = {int(year): (winner, [int(home), int(away)], runner_up, note.startswith("AET"))
            for year, winner, home, away, runner_up, note in candidates}
    if len(candidates) != len(YEARS) or tuple(sorted(rows)) != YEARS:
        raise ValueError("Finais únicas ausentes ou duplicadas")
    return rows


def reconcile_finals(review, archive_finals):
    decisions = []
    for row in review["editions"]:
        year = row["year"]
        winner, score, runner_up, extra_time = archive_finals[year]
        claims = [(CLUBS[winner], "champion")]
        if runner_up in CLUBS:
            claims.append((CLUBS[runner_up], "runner_up"))
        elif row["final"].get("external_runner_up") != {"name": runner_up, "country": "AR"}:
            raise ValueError("Vice externo diverge do registro institucional")
        if (claims != [(c["club_id"], c["outcome_claim"]) for c in row["claims"]]
                or score != row["final"]["score_final"] or extra_time != row["final"]["extra_time"]):
            raise ValueError(f"RSSSF e evidência institucional divergem: {year}")
        for club, outcome in claims:
            decisions.append(Decision(f"libertadores-final-{year}-{outcome}-documental-v1",
                                      row["edition_id"], club, outcome, EVIDENCE_ID,
                                      "igfb:validacao-documental-v1", "2026-12-08T13:30:00Z",
                                      f"Resultado confirmado no RSSSF e CONMEBOL: {row['evidence']['url']}."))
    return decisions


def load_documentary_accepted_libertadores_finals(root=ROOT):
    root = Path(root)
    source = root / ARCHIVE
    review = build_review(root=root)
    decisions = reconcile_finals(review, decode_finals(source.read_bytes()))
    editions = [Edition(e["edition_id"], COMPETITION, e["year"], "CONMEBOL")
                for e in review["editions"]]
    evidence = [Evidence(EVIDENCE_ID, SOURCE, DIGEST, "historical_archive")]
    with TemporaryDirectory(prefix="igfb-libertadores-") as tmp:
        copyfile(source, Path(tmp) / f"{EVIDENCE_ID}.bin")
        return materialize_approved(decisions, editions, evidence, archive_root=tmp)


if __name__ == "__main__":
    results = load_documentary_accepted_libertadores_finals()
    print(json.dumps({"accepted_results": len(results), "editions": list(YEARS),
                      "ranking_authorized": False}, ensure_ascii=False))
