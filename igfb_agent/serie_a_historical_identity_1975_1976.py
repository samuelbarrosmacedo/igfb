"""Propostas conservadoras de continuidade de identidade; sem efeitos públicos."""
from collections import Counter, defaultdict
import json

from .serie_a_historical_identity_completion import build_review as prior_review
from .serie_a_participation_1975_1976 import ROOT, build_review as participation_review


def _coordinates(row, label):
    return (row["source_name"], row["source_location"], row["source_uf"], label)


def _overlay(previous, report):
    if (previous["proposed_count"], previous["approved_results"], previous["ranking_authorized"],
            report["participation_candidates"], report["approved_results"], report["ranking_authorized"]
            ) != (50, 0, False, 96, 0, False):
        raise ValueError("Bases históricas divergentes")
    references = defaultdict(list)
    for row in previous["rows"]:
        label = row.get("match_name") or row.get("game_label")
        if row["club_id_candidate"] and row["club_id"] is None and row["approved"] is False and label:
            references[_coordinates(row, label)].append(row)
    rows, counts = [], Counter()
    for edition in report["editions"]:
        for original in edition["participants"]:
            if original["approved"] is not False:
                raise ValueError("Participação não candidata")
            row = {**original, **{k: edition[k] for k in
                                 ("year", "edition_id", "evidence_id", "source_url", "archived_sha256")},
                   "club_id_candidate": None, "identity_method": None, "identity_precedents": []}
            label = row["game_label"]
            if row["club_id"] is None and label == row["source_table_name"]:
                hits = references.get(_coordinates(row, label), [])
                ids = {h["club_id_candidate"] for h in hits}
                if len(ids) > 1:
                    raise ValueError("Identidades propostas conflitantes")
                if hits:
                    row["club_id_candidate"] = next(iter(ids))
                    row["identity_method"] = "exact_roster_place_uf_and_match_label_continuity"
                    row["identity_precedents"] = [{k: h[k] for k in
                                                   ("edition_id", "evidence_id", "archived_sha256",
                                                    "identity_evidence_url")} for h in hits]
                    if any(not h["identity_evidence_url"] for h in row["identity_precedents"]):
                        raise ValueError("Precedente sem fonte de identidade")
                    counts[row["year"]] += 1
            rows.append(row)
    canonical = {r["club_id"] for r in rows if r["club_id"] is not None}
    proposals = [r for r in rows if r["club_id_candidate"] is not None]
    if (len(rows) != 96 or sum(row["club_id"] is not None for row in rows) != 42
            or counts != {1975: 5, 1976: 5} or canonical & {r["club_id_candidate"] for r in proposals}
            or len({(r["edition_id"], r["club_id_candidate"]) for r in proposals}) != len(proposals)):
        raise ValueError("Cobertura ou segregação divergente")
    return {"schema_version": 1, "scope": "historical_identity_overlay_1975_1976",
            "rows": rows, "canonical_count": 42, "base_null_count": 54,
            "proposed_count": len(proposals), "remaining_unproposed_count": 54 - len(proposals),
            "proposed_by_year": dict(counts), "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    return _overlay(prior_review(root=root), participation_review(root=root))


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
