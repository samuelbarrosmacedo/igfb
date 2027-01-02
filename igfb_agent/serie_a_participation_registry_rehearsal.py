"""Exercise registry linkage without granting eligibility or approval."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json
import re
from hashlib import sha256

from .archive import verify_archive
from .calendar import participation_editions
from .registry import Evidence, validate_dataset, score_verified
from .scoring import Result
from .serie_a_documentary_presence_coverage import summarize_documentary_presence_coverage
from .serie_a_identity_review import build_identity_review, CATALOG_ALIASES, PROPOSED_ALIASES
from .serie_a_runner_up_packet import SUPPLEMENT, verified_supplement_final_section
from .serie_a_participation_identity_bridge import build_identity_bridge
from .serie_a_participation_identity_corroboration import build_corroboration
from .serie_a_standings_review import ARCHIVE, ROOT, build_review


SUPPLEMENT_NAMES = {
    (2019, "CSA"): "csa",
    (2021, "RB Bragantino"): "bragantino",
}
FIELDS = ("position", "points", "played", "wins", "draws", "losses", "goals_for", "goals_against")
EXPECTED_DIFFERENCES = {
    2019: {
        "internacional": {"position": (8, 7), "goals_against": (39, 38)},
        "corinthians": {"position": (7, 8)},
        "vasco": {"position": (13, 12)},
        "atletico_mg": {"position": (12, 13), "goals_for": (45, 44)},
    },
    2021: {},
}


def verify_supplement_presence(year, raw, candidates, table):
    """Confront only the pinned final Série A section, not other divisions."""
    section = verified_supplement_final_section(year, raw)
    aliases = {name: cid for groups in (CATALOG_ALIASES, PROPOSED_ALIASES)
               for cid, names in groups.items() for name in names}
    aliases.update({name: cid for (y, name), cid in SUPPLEMENT_NAMES.items() if y == year})
    rows = re.findall(
        r"^\s*(\d+)\.([^\n]+?)\s+(38)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-(\d+)\s+(\d+)",
        section, re.M)
    if len(rows) != 20 or {int(row[0]) for row in rows} != set(range(1, 21)):
        raise ValueError("Classificação Série A complementar incompleta")
    by_id = {}
    for rank, name, j, v, e, d, gf, ga, pts in rows:
        cid = aliases.get(name.strip())
        values = tuple(map(int, (rank, pts, j, v, e, d, gf, ga)))
        if not cid or cid in by_id or int(j) != int(v) + int(e) + int(d):
            raise ValueError("Identidade ou campanha complementar inválida")
        by_id[cid] = dict(zip(FIELDS, values, strict=True))
    expected = {r["club_id_candidate"]: r["position"] for r in candidates if r["year"] == year}
    official = {r["position"]: r for r in table["rows"]}
    if len(expected) != 20 or set(expected) != set(by_id) or len(official) != 20:
        raise ValueError("Clubes do original e CBF não coincidem")
    differences = {}
    for cid, position in expected.items():
        original, cbf = by_id[cid], official[position]
        diff = {f: (original[f], cbf[f]) for f in FIELDS if original[f] != cbf[f]}
        if diff:
            differences[cid] = diff
    if differences != EXPECTED_DIFFERENCES[year]:
        raise ValueError("Divergências complementares diferentes das auditadas")
    return {"year": year, "matching_clubs": len(by_id),
            "evidence_id": f"rsssf-international-a-{year}-final",
            "url": f"https://www.rsssf.org/tablesb/braz{year}.html",
            "sha256": sha256(raw).hexdigest(),
            "differences": differences,
            "digest_scope": "archived_original_bytes"}


def _canonical_records(candidates, tables, zip_path, archive_root, supplement_path, bridge):

    records, evidence = [], {}
    withheld = Counter()
    supplements = {}
    with ZipFile(supplement_path) as bundle:
        for year in (2019, 2021):
            raw = bundle.read(f"braz{year}.html")
            if tables[year]["digest_scope"] != "normalized_transcription_not_publisher_bytes":
                raise ValueError("Escopo da transcrição mudou; revisar trilha complementar")
            report = verify_supplement_presence(year, raw, candidates, tables[year])
            supplements[year] = report, raw
    with ZipFile(zip_path) as bundle:
        for row in candidates:
            if row["status"] not in {"catalog_candidate", "proposed_identity_candidate"} or row["approved"] is not False:
                raise ValueError("Estado inesperado no ensaio de presença")
            if row["status"] == "proposed_identity_candidate" and (row["year"], row["club_id_candidate"]) not in bridge:
                withheld["identity_proposal"] += 1
                continue
            y = row["year"]
            table = tables[y]
            if y in supplements:
                report, raw = supplements[y]
                eid, url, digest = report["evidence_id"], report["url"], report["sha256"]
            else:
                eid = table["evidence_id"]
                if table["digest_scope"] != "archived_original_bytes" or eid != f"rsssf-a-{y}":
                    raise ValueError("Arquivo não é evidência original do ano")
                url, digest = table["source_url"], table["sha256"]
                raw = bundle.read(f"br{y}.bin")
            if eid not in evidence:
                evidence[eid] = Evidence(eid,url,digest,"historical_archive")
                (archive_root / f"{eid}.bin").write_bytes(raw)
            records.append(Result(row["club_id_candidate"],y,"serie_a_participation","participated",
                                  eid,False,f"serie_a_participation:{y}"))
    return records, tuple(evidence.values()), withheld, [v[0] for v in supplements.values()]


def build_registry_rehearsal(root=ROOT):
    root = Path(root)
    coverage = summarize_documentary_presence_coverage(root)
    candidates = build_identity_review(root)["rows"]
    tables = {x["year"]:x for x in build_review(root)["tables"]}
    bridge = build_identity_bridge(root, candidates, tables)
    extra = build_corroboration(root, candidates, tables, bridge)
    if set(bridge) & set(extra):
        raise ValueError("Pontes sobrepostas")
    bridge.update(extra)
    editions = participation_editions(2003, 2025)
    with TemporaryDirectory() as tmp:
        archive = Path(tmp)
        records, evidence, withheld, supplements = _canonical_records(candidates,tables,root/ARCHIVE,archive,root/SUPPLEMENT,bridge)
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
        "supplemental_source_comparisons": supplements,
        "scoped_identity_bridge": list(bridge.values()),
        "additional_corroborated_identities": len(extra),
        "score_rejected_for_unapproved_rows":True,
        "eligibility_decided":False,
        "approved_results":0,
        "ranking_authorized":False,
    }


if __name__ == "__main__":
    print(json.dumps(build_registry_rehearsal(),ensure_ascii=False,indent=2))
