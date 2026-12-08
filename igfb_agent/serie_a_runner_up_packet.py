"""Conferência e aceite documental autônomo dos vices da Série A."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from .calendar import brasileirao_editions
from .decisions import Decision, materialize_approved
from .evidence_inventory import validate_evidence_inventory
from .registry import Evidence, validate_dataset
from .scoring import Result
from .serie_a_acceptance import ARCHIVE, load_accepted_champions
from .serie_a_runner_up_review import ROOT, compare_candidates

PACKET = "config/serie_a_runner_up_review_packet.json"
EXCLUDED = [
    {"year": 1987, "reason": "convention_disputed"},
    {"year": 2019, "reason": "institutional_only_original_partial"},
    {"year": 2021, "reason": "institutional_only_original_partial"},
]
ARCHIVE_CHECKS = {"complete_table", "reviewed_archive_anchor", "final_archive_table", "final_archive_series"}


def build_packet(root=ROOT):
    root = Path(root)
    review = compare_candidates(root)
    if review["approved_results"] != 0 or review["ranking_authorized"] is not False:
        raise ValueError("Revisão não pode promover resultados")
    inv = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    verified = validate_evidence_inventory(inv, root)
    hashes = {e["evidence_id"]: e["sha256"] for e in verified["evidence"]}
    indexed = {e["evidence_id"]: e for e in inv["evidence"]}
    champions = load_accepted_champions(root)
    by_year = {r.year: r.club for r in champions}
    rows, results = [], []
    for row in review["rows"]:
        year = row["year"]
        if year in {e["year"] for e in EXCLUDED}:
            if row["archive_check"] != "pending" or row["approved"] is not False:
                raise ValueError("Exclusão exige nova revisão do lote")
            continue
        if (row["archive_check"] not in ARCHIVE_CHECKS or row["approved"] is not False
                or row["status"] != "candidate_requires_review"
                or year not in by_year or row["club_id"] == by_year[year]):
            raise ValueError("Candidato sem confronto arquivado ou incompatível com campeão")
        evidence = indexed[row["evidence_id"]]
        if (evidence["year"] != year or evidence["edition_id"] != f"brasileirao:{year}"
                or hashes[evidence["evidence_id"]] != evidence["sha256"]):
            raise ValueError("Vínculo com evidência divergente")
        rows.append({"year": year, "edition_id": evidence["edition_id"],
                     "club_id": row["club_id"], "outcome": "runner_up",
                     "evidence_id": evidence["evidence_id"],
                     "source_url": evidence["source_url"], "sha256": evidence["sha256"],
                     "approved": False})
        results.append(Result(row["club_id"], year, "brasileirao", "runner_up",
                              evidence["evidence_id"], False, evidence["edition_id"]))
    if [r["year"] for r in rows] != [y for y in range(1971, 2026) if y not in {1987, 2019, 2021}]:
        raise ValueError("Calendário do lote incompleto ou duplicado")
    documents = [Evidence(e["evidence_id"], e["source_url"], e["sha256"], "historical_archive")
                 for e in inv["evidence"]]
    validate_dataset((*champions, *results), brasileirao_editions(), documents, require_approved=False)
    return {"schema_version": 1, "scope": "serie_a_runner_up_1971_2025_archived_only_v1",
            "status": "awaiting_explicit_owner_acceptance",
            "approved_results": 0, "ranking_authorized": False,
            "excluded": EXCLUDED, "rows": rows}


def verify_packet(root=ROOT):
    root = Path(root)
    raw = (root / PACKET).read_bytes()
    stored = json.loads(raw)
    # Igualdade integral, incluindo hashes, escopo, exclusões e estado.
    if stored != build_packet(root):
        raise ValueError("Lote versionado diverge da revisão reproduzida")
    return {"scope": stored["scope"], "packet_sha256": sha256(raw).hexdigest(),
            "ready_for_owner_review": len(stored["rows"]), "excluded": stored["excluded"],
            "approved_results": 0, "ranking_authorized": False}


def load_documentary_accepted_runner_ups(root=ROOT):
    """Homologa o lote reproduzido, sem alterar o pacote bruto ou o ranking."""
    root = Path(root)
    raw = (root / PACKET).read_bytes()
    packet = json.loads(raw)
    if packet != build_packet(root):
        raise ValueError("Lote versionado diverge da revisão reproduzida")
    rows = packet["rows"]
    digest = sha256(raw).hexdigest()
    evidence = [Evidence(r["evidence_id"], r["source_url"], r["sha256"], "historical_archive")
                for r in rows]
    decisions = [
        Decision(f"serie-a-vice-{r['year']}-documental-v1", r["edition_id"],
                 r["club_id"], r["outcome"], r["evidence_id"],
                 "igfb:validacao-documental-v1", "2026-12-08T11:11:45Z",
                 f"Pacote reproduzido integralmente; SHA-256 {digest}.")
        for r in rows
    ]
    with TemporaryDirectory(prefix="igfb-vices-") as tmp, ZipFile(root / ARCHIVE) as bundle:
        for r in rows:
            (Path(tmp) / f"{r['evidence_id']}.bin").write_bytes(bundle.read(f"br{r['year']}.bin"))
        results = materialize_approved(decisions, brasileirao_editions(), evidence, archive_root=tmp)
    return tuple(sorted(results, key=lambda r: r.year))


def documentary_acceptance_report(root=ROOT):
    results = load_documentary_accepted_runner_ups(root)
    return {"method": "documentary_validation_v1", "accepted_results": len(results),
            "accepted_years": [result.year for result in results], "excluded": EXCLUDED,
            "ranking_authorized": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--verify", action="store_true")
    modes.add_argument("--acceptance-report", action="store_true")
    args = parser.parse_args()
    report = documentary_acceptance_report() if args.acceptance_report else (
        verify_packet() if args.verify else build_packet())
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
