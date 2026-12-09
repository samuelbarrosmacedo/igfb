"""Aceite histórico interno das finais da Copa do Brasil de 2021 a 2025."""
from hashlib import sha256
import json
from pathlib import Path
import re

from .copa_do_brasil_final_review import COMPETITION, ROOT, build_review
from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence

YEARS = tuple(range(2021, 2026))
EVIDENCE_ID = "rsssf-copa-do-brasil-finais-2021-2025"
SOURCE = "https://rsssf.org/tablesb/brazcuphist.html"
DIGEST = "f90ac15f523b119b1bd891e56d2caf975e7c5f86920a184d2c9c5b05852190b9"
ALIASES = {
    "Atlético-MG": "atletico_mg", "Athletico-PR": "athletico_pr",
    "Flamengo": "flamengo", "Corinthians": "corinthians",
    "São Paulo": "sao_paulo", "Vasco da Gama": "vasco",
    "Grêmio": "gremio", "Cruzeiro": "cruzeiro",
    "Internacional": "internacional", "Palmeiras": "palmeiras",
    "Atlético-PR": "athletico_pr", "Coritiba": "coritiba", "Santos": "santos",
    "Sport Recife": "sport", "Vitória": "vitoria",
    "Juventude": "juventude", "Botafogo": "botafogo",
    "Fluminense": "fluminense", "Ceará": "ceara",
}
CBF_2022_SECOND_LEG = (
    "https://www.cbf.com.br/futebol-brasileiro/jogos/copa-do-brasil/"
    "masculino/2022/flamengo-x-corinthians/823444?view=documentos"
)


def decode_finals(raw, *, years=YEARS, digest=DIGEST):
    if sha256(raw).hexdigest() != digest:
        raise ValueError("Hash da evidência da Copa do Brasil diverge")
    body = raw.decode("utf-8")
    if "Authors: Miguel Angel Hemzo and Ricardo Pontes" not in body or SOURCE not in body:
        raise ValueError("Atribuição da fonte ausente")
    matches = re.findall(
        r"^((?:19|20)\d{2}) +(.+?) +(\d+)-(\d+) +(\d+)-(\d+) +([^\n]+?)"
        r"(?: +\[(\d+)-(\d+) pen\])?$", body, re.M,
    )
    finals = {}
    for year, winner, a, b, c, d, other, p, q in matches:
        finals[int(year)] = (
            [ALIASES[winner], ALIASES[other]],
            [[int(a), int(b)], [int(c), int(d)]],
            [int(p), int(q)] if p else None,
        )
    if len(matches) != len(years) or tuple(sorted(finals)) != years:
        raise ValueError("Edições ausentes ou duplicadas")
    return finals


def reconcile_finals(review, finals, *, years=YEARS, evidence_id=EVIDENCE_ID,
                     checked_at="2026-12-08T23:00:00Z"):
    rows = [row for row in review["editions"] if row["year"] in years]
    if tuple(row["year"] for row in rows) != years:
        raise ValueError("Lote institucional incompleto")
    decisions = []
    for row in rows:
        year = row["year"]
        clubs, legs, penalties = finals[year]
        claims = [(claim["club_id"], claim["outcome_claim"]) for claim in row["claims"]]
        if (claims != list(zip(clubs, ("champion", "runner_up")))
                or row["final"]["legs"] != legs or row["final"]["penalties"] != penalties):
            raise ValueError(f"Acervo e CBF divergem: {year}")
        cbf = row["evidence"]["url"]
        if "club_scores_url" in row["evidence"]:
            cbf += f"; placares: {row['evidence']['club_scores_url']}"
        if "away_goals_tiebreak" in row["final"]:
            cbf += f"; critério: {row['final']['away_goals_tiebreak']['source_url']}"
        if year == 2022:
            cbf += f"; jogo 122: {CBF_2022_SECOND_LEG}"
        for club, outcome in claims:
            decisions.append(Decision(
                f"copa-do-brasil-final-{year}-{outcome}-documental-v1",
                row["edition_id"], club, outcome, evidence_id,
                "igfb:validacao-documental-v1", checked_at,
                f"Finalistas, placares e desempate conciliados com a CBF: {cbf}",
            ))
    return decisions


def load_standard_window(root, *, years, evidence_id, digest, checked_at):
    root = Path(root)
    archive_root = root / "docs/evidence"
    finals = decode_finals((archive_root / f"{evidence_id}.bin").read_bytes(),
                           years=years, digest=digest)
    review = build_review(root / "config/copa_do_brasil_final_candidates.json", root=root)
    decisions = reconcile_finals(review, finals, years=years, evidence_id=evidence_id,
                                 checked_at=checked_at)
    editions = [Edition(f"{COMPETITION}:{year}", COMPETITION, year, "CBF") for year in years]
    evidence = [Evidence(evidence_id, SOURCE, digest, "historical_archive")]
    return materialize_approved(decisions, editions, evidence, archive_root=archive_root)


def load_documentary_accepted_copa_do_brasil_2021_2025(root=ROOT):
    return load_standard_window(root, years=YEARS, evidence_id=EVIDENCE_ID,
                                digest=DIGEST, checked_at="2026-12-08T23:00:00Z")


if __name__ == "__main__":
    rows = load_documentary_accepted_copa_do_brasil_2021_2025()
    print(json.dumps({"accepted_results": len(rows), "editions": list(YEARS),
                      "ranking_authorized": False}))
