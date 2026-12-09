"""Cobertura exclusivamente interna das finais com IDs já reconciliados."""
from collections import Counter
import json

from .copa_do_brasil_1989_1992_1997_final_acceptance import load_documentary_accepted_copa_do_brasil_1989_1992_1997
from .copa_do_brasil_1998_2000_final_acceptance import load_documentary_accepted_copa_do_brasil_1998_2000
from .copa_do_brasil_2001_2003_2006_final_acceptance import load_documentary_accepted_copa_do_brasil_2001_2003_2006
from .copa_do_brasil_2008_2010_final_acceptance import load_documentary_accepted_copa_do_brasil_2008_2010
from .copa_do_brasil_2011_2015_final_acceptance import load_documentary_accepted_copa_do_brasil_2011_2015
from .copa_do_brasil_2016_2020_final_acceptance import load_documentary_accepted_copa_do_brasil_2016_2020
from .copa_do_brasil_final_acceptance import load_documentary_accepted_copa_do_brasil_2021_2025
from .copa_do_brasil_final_review import ROOT, YEARS

LOADERS = (
    load_documentary_accepted_copa_do_brasil_1989_1992_1997,
    load_documentary_accepted_copa_do_brasil_1998_2000,
    load_documentary_accepted_copa_do_brasil_2001_2003_2006,
    load_documentary_accepted_copa_do_brasil_2008_2010,
    load_documentary_accepted_copa_do_brasil_2011_2015,
    load_documentary_accepted_copa_do_brasil_2016_2020,
    load_documentary_accepted_copa_do_brasil_2021_2025,
)


def summarize_coverage(root=ROOT):
    rows = [r for load in LOADERS for r in load(root)]
    possible = {(year, role) for year in YEARS for role in ("champion", "runner_up")}
    actual = Counter((r.year, r.outcome) for r in rows)
    if actual != dict.fromkeys(possible, 1):
        raise ValueError("Lacuna, duplicidade ou resultado externo à fila canônica")
    return {
        "validated_finals": len(YEARS),
        "validated_results": dict(Counter(r.outcome for r in rows)),
        "pending_identity_editions": sorted(set(range(1989, 2026)) - set(YEARS)),
        "ranking_authorized": False,
    }


if __name__ == "__main__":
    print(json.dumps(summarize_coverage(), ensure_ascii=False))
