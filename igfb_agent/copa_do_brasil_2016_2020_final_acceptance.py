"""Aceite interno das finais da Copa do Brasil de 2016 a 2020."""
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from shutil import copyfile

from .copa_do_brasil_final_acceptance import (
    COMPETITION, ROOT, SOURCE, build_review, decode_finals, reconcile_finals,
)
from .decisions import materialize_approved
from .registry import Edition, Evidence

YEARS = tuple(range(2016, 2021))
EVIDENCE_ID = "rsssf-copa-do-brasil-finais-2016-2020"
DIGEST = "3472bd2574200686e610cf5281d6fb73b40a2a7dbbb141c6ae3128e47487789f"
DATED_SOURCE = "https://rsssfbrasil.com/tablesae/cbr2017.htm"


def resolve_2017(finals, body):
    if DATED_SOURCE not in body or "Author: Marcelo Leme de Arruda" not in body:
        raise ValueError("Fonte datada de 2017 sem atribuição")
    entries = re.findall(
        r"^Flamengo - Cruzeiro +(\d+)-(\d+) \(07/09\) +"
        r"(\d+)-(\d+) \(27/09\) +\[(\d+)-(\d+)pen\]$", body, re.M,
    )
    if len(entries) != 1:
        raise ValueError("Pernas datadas de 2017 ausentes ou duplicadas")
    first_fla, first_cru, second_fla, second_cru, pens_fla, pens_cru = map(int, entries[0])
    clubs, summary_legs, summary_pens = finals[2017]
    dated_legs = [[first_cru, first_fla], [second_cru, second_fla]]
    dated_pens = [pens_cru, pens_fla]
    if (clubs != ["cruzeiro", "flamengo"] or sorted(summary_legs) != sorted(dated_legs)
            or summary_pens != dated_pens):
        raise ValueError("Resumo e partidas datadas divergem além da ordem em 2017")
    return {**finals, 2017: (clubs, dated_legs, dated_pens)}


def load_documentary_accepted_copa_do_brasil_2016_2020(root=ROOT):
    root = Path(root)
    archive = root / "docs/evidence" / f"{EVIDENCE_ID}.bin"
    raw = archive.read_bytes()
    finals = resolve_2017(decode_finals(raw, years=YEARS, digest=DIGEST), raw.decode("utf-8"))
    review = build_review(root / "config/copa_do_brasil_final_candidates.json", root=root)
    decisions = reconcile_finals(review, finals, years=YEARS, evidence_id=EVIDENCE_ID,
                                 checked_at="2026-12-08T23:30:00Z")
    editions = [Edition(f"{COMPETITION}:{year}", COMPETITION, year, "CBF") for year in YEARS]
    evidence = [Evidence(EVIDENCE_ID, SOURCE, DIGEST, "historical_archive")]
    with TemporaryDirectory(prefix="igfb-cdb-") as tmp:
        copyfile(archive, Path(tmp) / archive.name)
        return materialize_approved(decisions, editions, evidence, archive_root=tmp)


if __name__ == "__main__":
    print(json.dumps({"accepted_results": len(load_documentary_accepted_copa_do_brasil_2016_2020()),
                      "editions": list(YEARS), "ranking_authorized": False}))
