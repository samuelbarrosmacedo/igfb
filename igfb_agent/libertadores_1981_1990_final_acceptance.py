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


def reconcile_brazilian_finals(review, archive):
    # A evidência institucional comprova o desempate neutro de 1981,
    # não um título por saldo no agregado da ida e da volta.
    edition_rows = [row for row in review["editions"] if row["claims"]]
    if tuple(row["year"] for row in edition_rows) != BRAZILIAN_YEARS:
        raise ValueError("Escopo brasileiro divergente")
    if edition_rows[0]["final"]["format"] != "playoff" or len(archive[1981]) != 3:
        raise ValueError("Desempate obrigatório ausente: 1981")
    third = archive[1981][2]
    if (third[-1] or "").strip() != "(in Montevideo)":
        raise ValueError("Local neutro não comprovado: 1981")
    scoring_rows = {**archive, 1981: [*archive[1981][:2], (*third[:4], None)]}
    return reconcile_finals({"editions": edition_rows}, scoring_rows,
                            aliases=ALIASES, checked_at="2026-12-08T21:00:00Z")


def load_documentary_accepted_libertadores_1981_1990(root=ROOT):
    root = Path(root)
    source = root / ARCHIVE
    review = build_review(root=root)
    archive = decode_score_rows(source.read_bytes(), BRAZILIAN_YEARS, 1984,
                                playoff_years=(1981,))
    decisions = reconcile_brazilian_finals(review, archive)
    editions = [Edition(r["edition_id"], COMPETITION, r["year"], "CONMEBOL")
                for r in review["editions"] if r["claims"]]
    evidence = [Evidence(EVIDENCE_ID, SOURCE, DIGEST, "historical_archive")]
    with TemporaryDirectory(prefix="igfb-libertadores-") as tmp:
        copyfile(source, Path(tmp) / f"{EVIDENCE_ID}.bin")
        return materialize_approved(decisions, editions, evidence, archive_root=tmp)


if __name__ == "__main__":
    rows = load_documentary_accepted_libertadores_1981_1990()
    print(json.dumps({"accepted_results": len(rows), "editions": list(BRAZILIAN_YEARS),
                      "ranking_authorized": False}, ensure_ascii=False))
