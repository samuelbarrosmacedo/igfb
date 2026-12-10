"""Reconcile the finite 2020–2025 evidence batch without materializing sporting results."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from .serie_a_identity_review import build_identity_review
from .serie_a_standings_review import ROOT, CBF_FINAL_URL, build_review


YEARS = tuple(range(2020, 2026))
FIELDS = ("position", "points", "played", "wins", "draws", "losses", "goals_for", "goals_against")
IDENTITY_STATES = {"catalog_candidate", "proposed_identity_candidate"}
RSSSF_2021 = "https://www.rsssf.org/tablesb/braz2021.html"


def _crosscheck(root):
    root = Path(root)
    tables = {t["year"]: t for t in build_review(root)["tables"] if t["year"] in YEARS}
    identities = build_identity_review(root)["rows"]
    summaries, proposed_ids, editions, placements = {}, set(), [], []
    for year in YEARS:
        table = tables[year]
        if year == 2021:
            suffix, kind, url = "rsssf-org", "normalized_transcription_of_rsssf_org_final_table", RSSSF_2021
            expected_base = ("cbf_normalized_final_table", "cbf-a-final-2021")
            if table["source_url"] != CBF_FINAL_URL.format(year):
                raise ValueError("Fonte CBF de 2021 divergente")
        else:
            suffix, kind = "cbf", "manual_transcription_of_cbf_final_table"
            url = CBF_FINAL_URL.format(year) + ("/1779" if year == 2025 else "")
            expected_base = ("archived_rsssf", f"rsssf-a-{year}")
        path = root / f"docs/evidence/serie-a-{year}-{suffix}-final.json"
        payload = path.read_bytes()
        evidence = json.loads(payload)
        if (evidence["edition_id"] != table["edition_id"]
                or (evidence["source_kind"], evidence["source_url"]) != (kind, url)
                or (table["source_kind"], table["evidence_id"]) != expected_base
                or table["approved"] is not False):
            raise ValueError(f"Procedência ou estado divergente em {year}")
        transcribed = [dict(zip(evidence["columns"], r, strict=True)) for r in evidence["rows"]]
        linked = [r for r in identities if r["year"] == year]
        by_position = {r["position"]: r["club_id_candidate"] for r in linked}
        if (len(linked) != 20 or len(set(by_position.values())) != 20
                or any(not r["club_id_candidate"] or r["approved"] is not False
                       or r["status"] not in IDENTITY_STATES for r in linked)
                or [r["position"] for r in transcribed] != list(range(1, 21))
                or any(r["played"] != 38 for r in transcribed)
                or [(tuple(r[k] for k in FIELDS), r["club_id"]) for r in transcribed]
                != [(tuple(r[k] for k in FIELDS), by_position[r["position"]]) for r in table["rows"]]):
            raise ValueError(f"Tabela, identidades ou escopo divergentes em {year}")
        counts = Counter(r["status"] for r in linked)
        proposed_ids.update(r["club_id_candidate"] for r in linked if r["status"] == "proposed_identity_candidate")
        summaries[year] = {"occurrences": len(linked), "catalog_links": counts["catalog_candidate"],
                           "identity_proposals": counts["proposed_identity_candidate"]}
        editions.append({
            "edition_id": table["edition_id"], "year": year,
            "sources": [
                {"url": table["source_url"], "sha256": table["sha256"],
                 "digest_scope": table["digest_scope"], "evidence_id": table["evidence_id"]},
                {"url": url, "sha256": sha256(payload).hexdigest(),
                 "digest_scope": "repository_transcription_bytes",
                 "repository_path": path.relative_to(root).as_posix()},
            ],
            "club_ids": sorted(by_position.values()),
        })
        placements.append({
            "edition_id": table["edition_id"], "year": year,
            "third_club_id": by_position[3], "fourth_club_id": by_position[4],
        })
    return {"by_year": summaries, "proposed_club_ids": sorted(proposed_ids), "ranking_authorized": False,
            **{key: sum(s[key] for s in summaries.values()) for key in summaries[2020]}}, editions, placements


def summarize_crosschecked_participations(root=ROOT):
    return _crosscheck(root)[0]


def build_documentary_presence_ledger(root=ROOT):
    """Materialize factual club/edition identity only; not scoring eligibility."""
    summary, editions, _ = _crosscheck(root)
    if (summary["occurrences"], summary["catalog_links"], summary["identity_proposals"]) != (120, 120, 0):
        raise ValueError("O lote factual exige 120 vínculos canônicos e nenhuma proposta")
    return {"schema_version": 1, "scope": "serie_a_documentary_presence_2020_2025",
            "approved_results": 0, "eligibility_decided": False, "ranking_authorized": False,
            "total": summary["occurrences"], "editions": editions}


def summarize_crosschecked_m07(root=ROOT):
    """Read positions, not approved results. Leave the presence registry unchanged."""
    summary, _, placements = _crosscheck(root)
    if summary["catalog_links"] != 120 or summary["identity_proposals"] != 0:
        raise ValueError("A conferência exige identidades canônicas nas seis tabelas")
    return summary, {"editions": placements, "positions_documented": 2 * len(placements),
            "approved_results": 0, "ranking_authorized": False}


if __name__ == "__main__":
    print(json.dumps(build_documentary_presence_ledger(), ensure_ascii=False, indent=2))
