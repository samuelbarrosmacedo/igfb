"""Materializa somente os campeões da Série A cobertos pelo aceite documentado."""
import argparse
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from .calendar import brasileirao_editions
from .decisions import Decision, materialize_approved
from .evidence_inventory import validate_evidence_inventory
from .registry import Evidence
from .robustness import scenario_stability
from .scoring import WEIGHTS

ROOT = Path(__file__).resolve().parents[1]
REVIEW = "docs/evidence/REVISAO_CAMPEOES_SERIE_A.md"
BATCH = "config/serie_a_champion_acceptance.json"
ARCHIVE = "docs/evidence/rsssf-serie-a-1971-2025.zip"


def load_accepted_champions(root=ROOT):
    root = Path(root)
    batch = json.loads((root / BATCH).read_text(encoding="utf-8"))
    if (batch.get("schema_version"), batch.get("scope")) != (1, "serie_a_champions_1971_2025_except_1987"):
        raise ValueError("Lote de homologação sem escopo válido")
    source = batch["review_version"]
    review_bytes = (root / REVIEW).read_bytes()
    if (source["path"] != REVIEW or not re.fullmatch(r"[0-9a-f]{40}", source["commit"])
            or sha256(review_bytes).hexdigest() != source["sha256"]):
        raise ValueError("Versão da lista revisada não corresponde ao aceite")
    reviewed = {int(year): name.strip() for year, name in
                re.findall(r"^\| (\d{4}) \| ([^|]+) \|", review_bytes.decode("utf-8"), re.MULTILINE)}
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    club_names = {club["id"]: club["name"] for club in catalog["clubs"]}
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    validate_evidence_inventory(inventory, root)
    indexed = {entry["evidence_id"]: entry for entry in inventory["evidence"]}
    leads = json.loads((root / "config/historical_source_leads.json").read_text(encoding="utf-8"))["sources"]
    by_id = {entry["source_id"]: entry for entry in leads}
    decisions, evidence = [], []
    years = set()
    with TemporaryDirectory(prefix="igfb-serie-a-") as tmp, ZipFile(root / ARCHIVE) as bundle:
        for row in batch["decisions"]:
            year, club = row["year"], row["club"]
            eid = f"rsssf-a-{year}"
            entry = indexed[eid]
            lead = by_id[eid]
            if (type(year) is not int or year in years or not 1971 <= year <= 2025 or year == 1987
                    or row["evidence_id"] != eid or entry["edition_id"] != f"brasileirao:{year}"
                    or entry["file"] != ARCHIVE or entry["archive_member"] != f"br{year}.bin"
                    or entry["source_url"] != lead["url"] or lead["claim_club"] != club
                    or lead["claim_years"] != [year] or club not in club_names
                    or reviewed.get(year) != club_names[club]):
                raise ValueError("Decisão duplicada ou fora do escopo/evidência do aceite")
            years.add(year)
            (Path(tmp) / f"{eid}.bin").write_bytes(bundle.read(entry["archive_member"]))
            evidence.append(Evidence(eid, entry["source_url"], entry["sha256"], "historical_archive"))
            decisions.append(Decision(f"serie-a-campeao-{year}-aceite-20261205",
                                      entry["edition_id"], club, "champion", eid,
                                      batch["reviewer"], batch["decided_at"], batch["rationale"]))
        if years != set(range(1971, 2026)) - {1987}:
            raise ValueError("Lote não corresponde às 54 edições aceitas")
        results = materialize_approved(decisions, brasileirao_editions(), evidence, archive_root=tmp)
    return tuple(sorted(results, key=lambda r: r.year))


def sensitivity_report(results):
    """Isola sensibilidade do peso de títulos; não calibra o IGFB."""
    titular = WEIGHTS["brasileirao"]["champion"]
    weights = (titular * 0.8, titular, titular * 1.2)
    stats = scenario_stability(results, [{"brasileirao": {"champion": weight}} for weight in weights])
    counts = Counter(r.club for r in results)
    return {
        "scope": "Somente títulos homologados da Série A; não é ranking IGFB.",
        "weights": list(weights),
        "approved_titles": len(results),
        "clubs_with_approved_titles": len(counts),
        "stability": stats,
        "positions_changed_from_weight_only": sum(s["rank_best"] != s["rank_worst"] for s in stats.values()),
        "1987_not_counted": True,
        "1987_hypothetical_only": {
            "igfb_convention": {"club": "flamengo", "title_delta": 1, "score_delta_per_scenario": list(weights)},
            "official_attribution": {"club": "sport", "title_delta": 1, "score_delta_per_scenario": list(weights)},
            "note": "Cenários alternativos, nunca somados entre si e não incorporados ao lote.",
        },
        "ranking_authorized": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sensitivity", action="store_true", help="Simulação parcial, sem ranking geral")
    args = parser.parse_args()
    results = load_accepted_champions()
    report = sensitivity_report(results) if args.sensitivity else {
        "approved_champions": len(results), "results": [asdict(r) for r in results],
        "1987_pending_separate_review": True, "ranking_authorized": False,
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
