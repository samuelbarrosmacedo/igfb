"""Internal factual presence register; not a sporting result or eligibility rule."""
from hashlib import sha256
from pathlib import Path
import json
from collections import Counter

from .serie_a_documentary_presence_coverage import SOURCES, summarize_documentary_presence_coverage
from .serie_a_documentary_crosscheck import build_documentary_presence_ledger
from .serie_a_participation_registry_rehearsal import build_registry_rehearsal
from .serie_a_standings_review import ROOT, build_review
from .serie_a_identity_review import build_identity_review

RECEIPT = "docs/evidence/serie-a-modern-factual-presence-470.json"


def build_factual_acceptance(root=ROOT):
    root = Path(root)
    coverage = summarize_documentary_presence_coverage(root)
    rehearsal = build_registry_rehearsal(root)
    if (rehearsal["unapproved_registry_rows"] != 470 or rehearsal["withheld_before_registry"]
            or rehearsal["checked_original_evidence"] != 23
            or not rehearsal["score_rejected_for_unapproved_rows"]
            or rehearsal["approved_results"] != 0 or rehearsal["eligibility_decided"] is not False
            or rehearsal["ranking_authorized"] is not False):
        raise ValueError("Ensaio não sustenta aceite factual separado")
    bridge = {(r["year"], r["club_id"]): r for r in rehearsal["scoped_identity_bridge"]}
    supplemental = {r["year"]: r for r in rehearsal["supplemental_source_comparisons"]}
    catalog = {r["id"]: r for r in json.loads((root/"config/observatory.json").read_bytes())["clubs"]}
    tables = {r["year"]: r for r in build_review(root)["tables"]}
    identities = build_identity_review(root)["rows"]
    ledgers = {}
    crosschecked = build_documentary_presence_ledger(root)
    for filename in SOURCES:
        path = root/"docs/evidence"/filename
        raw = path.read_bytes()
        data = json.loads(raw)
        digest = sha256(raw).hexdigest()
        for key, edition in data.items():
            if key.endswith("_serie_a_presence"):
                year = int(key[:4])
                source = data["sources"].get(f"a{year}_schedule") or data["sources"].get(f"a{year}")
                if not source or not source.get("url"):
                    raise ValueError("Tabela/REC complementar não identificado")
                ledgers[year] = (filename, digest, edition,
                    [source], {r["club_id"]: r for r in edition["club_editions"]})
        for edition in data.get("editions", []):
            year = edition["year"]
            if year >= 2020:
                if edition != next(v for v in crosschecked["editions"] if v["year"] == year):
                    raise ValueError("Transcrição cruzada diverge")
                sources = edition["sources"]
                membership = {cid: {} for cid in edition["club_ids"]}
            else:
                sources = [edition["reference_source"], edition["corroborating_source"]]
                membership = {cid: {"played_in_archived_table": played}
                              for cid, _, played in edition["corroborating_source"]["rows"]}
                if len(membership) != len(edition["corroborating_source"]["rows"]):
                    raise ValueError("Identidades repetidas na tabela complementar")
            ledgers[year] = (filename, digest, edition, sources, membership)
    records = []
    keys = set()
    for identity in identities:
        year, cid = identity["year"], identity["club_id_candidate"]
        table = tables[year]
        filename, digest, edition, sources, membership = ledgers[year]
        matches = [r for r in table["rows"] if r["position"] == identity["position"]]
        key = year, cid
        if (key in keys or cid not in catalog or cid not in membership
                or edition["edition_id"] != f"brasileirao:{year}"
                or identity["source_evidence_id"] != table["evidence_id"]
                or identity["source_url"] != table["source_url"]
                or identity["approved"] is not False or len(matches) != 1):
            raise ValueError("Ocorrência sem identidade, competição ou origem inequívoca")
        row = matches[0]
        if (row["source_club"] != identity["source_club"] or row["played"] <= 0
                or row["played"] != row["wins"] + row["draws"] + row["losses"]
                or membership[cid].get("played_in_archived_table", row["played"]) != row["played"]):
            raise ValueError("Presença sem partida comprovada")
        if identity["status"] == "proposed_identity_candidate":
            proof = bridge.get(key)
            if (not proof or proof["source_club"] != row["source_club"]
                    or proof["position"] != row["position"]
                    or proof["source_sha256"] != table["sha256"]
                    or proof["participation_approved"] is not False):
                raise ValueError("Proposta não corroborada por ocorrência")
        elif identity["status"] == "catalog_candidate":
            proof = None
        else:
            raise ValueError("Identidade indefinida")
        keys.add(key)
        original = ({"evidence_id": supplemental[year]["evidence_id"],
                     "url": supplemental[year]["url"], "sha256": supplemental[year]["sha256"],
                     "digest_scope": "archived_original_bytes"}
                    if year in supplemental else
                    {"evidence_id": table["evidence_id"], "url": table["source_url"],
                     "sha256": table["sha256"], "digest_scope": table["digest_scope"]})
        records.append({"edition_id": edition["edition_id"], "year": year, "club_id": cid,
            "source_club": row["source_club"], "played": row["played"],
            "identity_status": identity["status"], "identity_corroboration": proof,
            "original_evidence_id": original["evidence_id"],
            "factual_presence_accepted_internal": True, "scoring_eligibility": None,
            "sporting_result_approved": False})
    if Counter(r["year"] for r in records) != coverage["by_year"] or len(keys) != 470:
        raise ValueError("Total factual divergente")
    editions = []
    for year, (filename, digest, edition, sources, _) in sorted(ledgers.items()):
        t = tables[year]
        if "sha256" in edition and edition["sha256"] != t["sha256"]:
            raise ValueError("Hash da tabela de origem diverge")
        if "reference_source" in edition and edition["reference_source"]["sha256"] != t["sha256"]:
            raise ValueError("Hash da referência diverge")
        original = ({"evidence_id": supplemental[year]["evidence_id"],
                     "url": supplemental[year]["url"], "sha256": supplemental[year]["sha256"],
                     "digest_scope": "archived_original_bytes"}
                    if year in supplemental else
                    {"evidence_id": t["evidence_id"], "url": t["source_url"],
                     "sha256": t["sha256"], "digest_scope": t["digest_scope"]})
        # Only a membership crosscheck; not independent proof of every table statistic.
        evidence = {"evidence_id": t["evidence_id"], "url": t["source_url"],
                    "sha256": t["sha256"], "digest_scope": t["digest_scope"]}
        editions.append({"year": year, "edition_id": edition["edition_id"],
                         "original": original, "table": evidence,
                         "ledger": filename, "ledger_sha256": digest,
                         "membership_sources": sources})
    return {"schema_version": 1, "scope": "internal_factual_presence_only_2003_2025",
            "accepted_internal_factual_presences": len(records), "approved_results": 0,
            "eligibility_decided": False, "ranking_authorized": False,
            "editions": editions, "records": sorted(records, key=lambda r:(r["year"],r["club_id"]))}


def verify_receipt(root=ROOT):
    root = Path(root)
    expected = build_factual_acceptance(root)
    saved = json.loads((root/RECEIPT).read_bytes())
    # JSON normalizes tuples in the existing corroboration receipts.
    if saved != json.loads(json.dumps(expected, ensure_ascii=False)):
        raise ValueError("Recibo de aceite factual divergente")
    return {"accepted_internal_factual_presences": expected["accepted_internal_factual_presences"],
            "editions": len(expected["editions"]), "approved_results": 0,
            "eligibility_decided": False, "ranking_authorized": False}
