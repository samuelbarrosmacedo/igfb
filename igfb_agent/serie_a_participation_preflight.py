"""Audit the bridge from factual records to participation criteria, without scoring."""
from collections import Counter, defaultdict
from pathlib import Path
import json

from .calendar import participation_editions
from .serie_a_descent_pilot import build_descent_pilot
from .serie_a_documentary_presence_coverage import summarize_documentary_presence_coverage
from .serie_a_identity_review import build_identity_review
from .serie_a_standings_review import ROOT, build_review


def build_preflight(root=ROOT):
    root = Path(root)
    coverage = summarize_documentary_presence_coverage(root)
    identities = build_identity_review(root)["rows"]
    tables = {x["year"]:x for x in build_review(root)["tables"]}
    registered = {x.year:x for x in participation_editions(2003, 2025)}
    pilot = {e["year"]:e for e in build_descent_pilot(root)["editions"]}
    by_year = defaultdict(set)
    for row in identities:
        if row["approved"] is not False or not row["club_id_candidate"]:
            raise ValueError("Identidade candidata inesperada")
        by_year[row["year"]].add(row["club_id_candidate"])

    ageing = {}
    normalized = []
    adjusted_original = []
    editions = []
    departures_review = []
    for y, table in sorted(tables.items()):
        edition = registered[y]
        if (table["edition_id"] != f"brasileirao:{y}" or table["approved"] is not False
                or edition.edition_id != f"serie_a_participation:{y}"
                or edition.competition != "serie_a_participation"
                or len(by_year[y]) != coverage["by_year"][y]):
            raise ValueError(f"Vínculo factual ou chave de critério divergente em {y}")
        if table["digest_scope"] == "normalized_transcription_not_publisher_bytes":
            normalized.append(y)
        elif table["digest_scope"] != "archived_original_bytes":
            raise ValueError(f"Escopo de hash não reconhecido em {y}")
        if table.get("normalization"):
            adjusted_original.append(y)

        next_clubs = by_year.get(y+1)
        departures = None
        if next_clubs is not None:
            departures = by_year[y] - next_clubs
            if departures != {row["club_id_candidate"] for row in pilot[y]["rows"]}:
                raise ValueError(f"Saídas e transições observadas divergem em {y}")
            departures_review += [{"year":y,"club_id":row["club_id_candidate"],"status":row["status"]}
                                  for row in pilot[y]["rows"] if "administrative" in row["status"]]
            ageing[y] = (len(by_year[y] & next_clubs),len(departures))
        editions.append({
            "year":y,"factual_edition_id":table["edition_id"],"criteria_edition_id":edition.edition_id,
            "factual_count":len(by_year[y]),"table_evidence_id":table["evidence_id"],
            "digest_scope":table["digest_scope"],
            "observed_again_next_in_scope":None if departures is None else ageing[y][0],
            "not_observed_next_in_scope":None if departures is None else ageing[y][1],
        })
    return {
        "scope":"serie_a_participation_preflight_2003_2025",
        "editions":editions,
        "facts":coverage["occurrences"],
        "count_scope_2003_2024":{
            "factual_pairs":sum(len(by_year[y]) for y in ageing),
            "observed_again_next_in_scope":sum(x[0] for x in ageing.values()),
            "not_observed_next_in_scope":sum(x[1] for x in ageing.values()),
        },
        "latest_pairs_without_next_year_in_scope":len(by_year[2025]),
        "normalized_table_years":normalized,
        "locally_reconciled_original_years":adjusted_original,
        "identity_statuses":dict(sorted(Counter(r["status"] for r in identities).items())),
        "administrative_departures":departures_review,
        "eligibility_decided":False,
        "approved_results":0,
        "ranking_authorized":False,
    }


if __name__ == "__main__":
    print(json.dumps(build_preflight(),ensure_ascii=False,indent=2))
