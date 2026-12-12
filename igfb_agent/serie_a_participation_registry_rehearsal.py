"""Exercise registry linkage without granting eligibility or approval."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json

from .archive import verify_archive
from .calendar import participation_editions
from .registry import Evidence, validate_dataset, score_verified
from .scoring import Result
from .serie_a_documentary_presence_coverage import summarize_documentary_presence_coverage
from .serie_a_identity_review import build_identity_review
from .serie_a_standings_review import ARCHIVE, ROOT, build_review


def _canonical_records(candidates, tables, zip_path, archive_root):
    records, evidence = [], {}
    withheld = Counter()
    with ZipFile(zip_path) as bundle:
        for row in candidates:
            if row["status"] not in {"catalog_candidate", "proposed_identity_candidate"} or row["approved"] is not False:
                raise ValueError("Estado inesperado no ensaio de presença")
            if row["status"] == "proposed_identity_candidate":
                withheld["identity_proposal"] += 1
                continue
            y = row["year"]
            table = tables[y]
            if table["digest_scope"] == "normalized_transcription_not_publisher_bytes":
                withheld["normalized_transcription"] += 1
                continue
            eid = table["evidence_id"]
            if table["digest_scope"] != "archived_original_bytes" or eid != f"rsssf-a-{y}":
                raise ValueError("Arquivo não é evidência original do ano")
            if eid not in evidence:
                evidence[eid] = Evidence(eid,table["source_url"],table["sha256"],"historical_archive")
                (archive_root / f"{eid}.bin").write_bytes(bundle.read(f"br{y}.bin"))
            records.append(Result(row["club_id_candidate"],y,"serie_a_participation","participated",
                                  eid,False,f"serie_a_participation:{y}"))
    return records, tuple(evidence.values()), withheld


def build_registry_rehearsal(root=ROOT):
    root = Path(root)
    coverage = summarize_documentary_presence_coverage(root)
    candidates = build_identity_review(root)["rows"]
    tables = {x["year"]:x for x in build_review(root)["tables"]}
    editions = participation_editions(2003, 2025)
    with TemporaryDirectory() as tmp:
        archive = Path(tmp)
        records, evidence, withheld = _canonical_records(candidates,tables,root/ARCHIVE,archive)
        verified = verify_archive(evidence,archive,strict=True)
        checked = validate_dataset(records,editions,evidence,require_approved=False)
        if (len(checked)+sum(withheld.values()) != coverage["occurrences"]
                or len({(r.edition_id,r.club) for r in checked}) != len(checked)):
            raise ValueError("Ocorrências não conciliadas ou repetidas")
        try:
            score_verified(checked,editions,evidence)
        except ValueError as exc:
            if str(exc) != "Registro não homologado":
                raise
        else:
            raise ValueError("O ensaio não pode produzir pontuação")
    return {
        "scope":"serie_a_participation_registry_rehearsal_2003_2025",
        "factual_occurrences":coverage["occurrences"],
        "unapproved_registry_rows":len(checked),
        "checked_original_evidence":len(verified),
        "withheld_before_registry":dict(sorted(withheld.items())),
        "score_rejected_for_unapproved_rows":True,
        "eligibility_decided":False,
        "approved_results":0,
        "ranking_authorized":False,
    }


if __name__ == "__main__":
    print(json.dumps(build_registry_rehearsal(),ensure_ascii=False,indent=2))
