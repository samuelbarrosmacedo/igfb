"""Occurrence-scoped historical identity links, separate from scoring eligibility."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from .candidates import ROOT

# These aliases are only applied to the listed historical occurrences.
GROUPS = {
    "nautico": ("Recife", "PE", (1972, 1973, 1974, 1975, 1976, 1977, 1978, 1979, 1980, 1981, 1982, 1983, 1984, 1985, 1986, 1989, 1990),
                {"nautico", "historical:nautico"}, {"Náutico"}),
    "paysandu": ("Belém", "PA", (1973, 1974, 1975, 1976, 1977, 1978, 1979, 1981, 1982, 1983, 1985, 1986, 2002),
                 {"paysandu", "historical:paysandu"}, {"Paysandu"}),
    "santa_cruz": ("Recife", "PE", (1971, 1972, 1973, 1974, 1975, 1976, 1979, 1980, 1981, 1984, 1985, 1986, 1988, 2001),
                   {"santa_cruz", "historical:santa_cruz"}, {"Santa Cruz"}),
    "abc_rn": ("Natal", "RN", (1972, 1976, 1977, 1978, 1979, 1984, 1985),
               {"abc_rn", "historical:abc"}, {"ABC"}),
    "moto_club": ("São Luís", "MA", (1973, 1975, 1978, 1979, 1982, 1983, 1984),
                  {"moto_club_ma", "moto_club", "historical:moto_club"}, {"Moto Clube"}),
    "botafogo_sp": ("Ribeirão Preto", "SP", (1976, 1977, 1978, 1983, 1999, 2001),
                    {"botafogo_sp", "historical:botafogo_ribeirao", "historical:botafogo_sp"},
                    {"Botafogo-SP", "Botafogo/SP"}),
}
EXPECTED = {(year, alias): cid for cid, (_, _, years, aliases, _) in GROUPS.items()
            for year in years for alias in aliases}
PREVIOUS_RECEIPT = "docs/evidence/serie-a-historical-identity-bridge-20.json"
RECEIPT = "docs/evidence/serie-a-historical-identity-bridge-64.json"

def _candidate(detail):
    return detail.get("club_id_candidate") or detail.get("proposed_identity_id")


def _digest(value):
    return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":")).encode()).hexdigest()


def build_bridge(reports, catalog, inventory, root):
    root = Path(root)
    clubs = {row["id"]: row for row in catalog}
    sources = {row["evidence_id"]: row for row in inventory}
    if len(clubs) != len(catalog) or len(sources) != len(inventory):
        raise ValueError("Catálogo ou inventário duplicado")
    for cid, (city, uf, _, _, _) in GROUPS.items():
        if (clubs[cid]["city"], clubs[cid]["state"]) != (city, uf):
            raise ValueError("Identidade de destino divergente")
    mapped, seen, members = {}, set(), set()
    row_count = proposal_count = 0

    def original(row, year):
        evidence = sources[row["evidence_id"]]
        if (evidence["edition_id"], evidence["year"], evidence["sha256"]) != (
                f"brasileirao:{year}", year, row["archived_sha256"]):
            raise ValueError("Inventário não corresponde à ocorrência")
        key = (evidence["file"], evidence["archive_member"], evidence["sha256"])
        if key not in members:
            with ZipFile(root / key[0]) as bundle:
                if sha256(bundle.read(key[1])).hexdigest() != key[2]:
                    raise ValueError("Original arquivado divergente")
            members.add(key)

    for report in reports:
        if report["approved_results"] != 0 or report["ranking_authorized"] is not False:
            raise ValueError("Lote histórico deixou de ser candidato")
        rows = report["rows"]
        detailed = report.get("proposals", [r for r in rows if r.get("club_id_candidate")])
        selected = [r for r in detailed if (r.get("year"),_candidate(r)) in EXPECTED]
        details = {(r["year"],_candidate(r)): r for r in selected}
        if len(details) != len(selected):
            raise ValueError("Detalhe duplicado")
        row_count += len(rows)
        proposal_count += sum(bool(r["club_id_candidate"]) for r in rows)
        for row in rows:
            year, candidate, current = row["year"], row["club_id_candidate"], row["club_id"]
            if row["approved"] is not False or bool(candidate) == bool(current):
                raise ValueError("Linha histórica inválida")
            target = EXPECTED.get((year, candidate))
            identity = target or current or candidate.removeprefix("historical:")
            key = (year, identity)
            if key in seen:
                raise ValueError("Identidade duplicada por edição")
            seen.add(key)
            if target is None:
                continue
            detail = details[(year, candidate)]
            city, uf, _, _, labels = GROUPS[target]
            if detail.get("edition_id", f"brasileirao:{year}") != f"brasileirao:{year}":
                raise ValueError("Edição divergente")
            label = (detail.get("source_label") or detail.get("source_table_name")
                     or detail.get("match_name"))
            if label not in labels:
                raise ValueError("Nome histórico divergente")
            location = detail.get("source_location")
            source_city = detail.get("source_city")
            source_uf = detail.get("source_uf")
            anchors = [detail[k] for k in ("identity_evidence_url", "identity_anchor_url",
                        "identity_source_url", "secondary_identity_source_url") if detail.get(k)]
            if target == "botafogo_sp" and year == 1999:
                if (source_city, source_uf, location) != (None, None, None) or (
                    detail.get("played_witness") != "Botafogo/SP   4-2 Portuguesa"
                    or detail.get("secondary_identity_source_url") != "https://botafogofutebolsa.com.br/ratinho/"):
                    raise ValueError("Testemunho específico de 1999 divergente")
            elif source_uf != uf or not (
                    location in (city, f"{city}-{uf}") or (isinstance(source_city, str) and source_city.casefold() == city.casefold())):
                raise ValueError("Local histórico divergente")
            if target == "botafogo_sp" and year == 2001 and detail.get("played_witness") != "Botafogo-SP    2-2  São Paulo":
                raise ValueError("Testemunho específico de 2001 divergente")
            if (target, year) == ("santa_cruz", 2001) and detail.get("played_witness") != "Santos         1-1  Santa Cruz":
                raise ValueError("Testemunho específico de Santa Cruz em 2001 divergente")
            if (target, year) == ("paysandu", 2002) and detail.get("played_witness") != "São Paulo      4-2  Paysandu":
                raise ValueError("Testemunho específico de Paysandu em 2002 divergente")
            original(detail, year)
            for p in detail.get("identity_precedents", []):
                py = int(p["edition_id"].split(":")[-1])
                original(p, py)
                anchors.append(p["identity_evidence_url"])
            if not anchors or any(not a.startswith("https://") for a in anchors):
                raise ValueError("Âncora institucional ou precedente ausente")
            mapped[key] = {"year": year, "edition_id": f"brasileirao:{year}",
                "original_candidate": candidate, "catalog_id": target,
                "evidence_id": detail["evidence_id"], "archived_sha256": detail["archived_sha256"],
                "source_label": label, "source_location": location, "source_city": source_city,
                "source_uf": source_uf, "identity_anchors": sorted(set(anchors)),
                "source_row_sha256": _digest(detail), "approved_result": False}
    expected_keys = {(year, cid) for cid, (_, _, years, _, _) in GROUPS.items() for year in years}
    if set(mapped) != expected_keys or row_count != 1097 or proposal_count != 517:
        raise ValueError("Cobertura histórica divergente")
    return {"scope": "historical_identity_only", "occurrences": row_count,
            "original_proposals": proposal_count, "corroborated_links": len(mapped),
            "remaining_proposals": proposal_count - len(mapped),
            "archive_members_checked": len(members), "duplicate_keys": 0,
            "eligibility_decided": False, "approved_results": 0, "ranking_authorized": False,
            "links": [mapped[key] for key in sorted(mapped)]}


def build_report(root=ROOT):
    from .m07_documentary_summary import overlay_71, overlay_75, overlay_77, overlay_79, overlay_88, overlay_91, overlay_97, overlay_01
    root = Path(root)
    return build_bridge([f(root=root) for f in (overlay_71, overlay_75, overlay_77, overlay_79,
                        overlay_88, overlay_91, overlay_97, overlay_01)],
                        json.loads((root / "config/observatory.json").read_text())["clubs"],
                        json.loads((root / "config/evidence_inventory.json").read_text())["evidence"], root)


def verify_receipt(root=ROOT):
    report = build_report(root)
    if report != json.loads((Path(root)/RECEIPT).read_text()):
        raise ValueError("Recibo de vínculos históricos divergente")
    previous = json.loads((Path(root)/PREVIOUS_RECEIPT).read_text())
    old_keys = {(r["year"], r["catalog_id"]) for r in previous["links"]}
    if [r for r in report["links"] if (r["year"], r["catalog_id"]) in old_keys] != previous["links"]:
        raise ValueError("Ponte anterior alterada")
    return report


if __name__ == "__main__":
    print(json.dumps(build_report(), ensure_ascii=False, indent=2))
