"""Vínculos documentais isolados para sete identidades, sem efeito esportivo."""
from collections import Counter
from importlib import import_module
import json
from pathlib import Path

from .candidates import ROOT
from .serie_a_historical_identity_1988_1990 import SOURCES as LATE_SOURCES
from .serie_a_historical_identity_extension import IDENTITY_SOURCES as EARLY_SOURCES

SOURCES = {
    **{k: LATE_SOURCES[k] for k in ("america_gb", "goias", "nautico", "santa_cruz")},
    "joinville": "https://jec.com.br/o-clube/",
    "paysandu": "https://www.paysandu.com.br/pdf/estatuto_paysandu_2016_ok.pdf#page=4",
    "remo": EARLY_SOURCES["remo"],
}

# Nome literal + cidade ou localidade impressa + UF + rótulo indexado.
# Nenhuma comparação por semelhança, expansão de siglas ou preenchimento de cidades.
LITERALS = {
    ("América FC", "Rio de Janeiro-RJ", None, "RJ", "América-RJ"): "america_gb",
    ("AMÉRICA Futebol Clube", "Rio de Janeiro-RJ", None, "RJ", "América-RJ"): "america_gb",
    ("AMÉRICA Futebol Clube", None, "Rio de Janeiro", "RJ", "América-RJ"): "america_gb",
    ("Goiás EC", "Goiânia-GO", None, "GO", "Goiás"): "goias",
    ("EC Goiás", "Goiânia-GO", None, "GO", "Goiás"): "goias",
    ("GOIÁS Esporte Clube", None, "Goiânia", "GO", "Goiás"): "goias",
    ("Joinville EC", "Joinville-SC", None, "SC", "Joinville"): "joinville",
    ("JOINVILLE Esporte Clube", None, "Joinville", "SC", "Joinville"): "joinville",
    ("C Náutico Capibaribe", "Recife-PE", None, "PE", "Náutico"): "nautico",
    ("Clube Náutico Capibaribe", "Recife-PE", None, "PE", "Náutico"): "nautico",
    ("Clube NÁUTICO Capibaribe", "Recife-PE", None, "PE", "Náutico"): "nautico",
    ("Clube NÁUTICO Capibaribe", None, "Recife", "PE", "Náutico"): "nautico",
    ("Paysandu SC", "Belém-PA", None, "PA", "Paysandu"): "paysandu",
    ("PAYSANDU Sport Club", None, "Belém", "PA", "Paysandu"): "paysandu",
    ("Clube do Remo", "Belém-PA", None, "PA", "Remo"): "remo",
    ("Clube do REMO", None, "Belém", "PA", "Remo"): "remo",
    ("Santa Cruz FC", "Recife-PE", None, "PE", "Santa Cruz"): "santa_cruz",
    ("SANTA CRUZ Futebol Clube", None, "Recife", "PE", "Santa Cruz"): "santa_cruz",
}

# Fixar ocorrência e coordenada documental, inclusive 1981 e 1986 com rotas distintas.
KEY_YEARS = {
    1979: {"america_gb", "goias", "joinville", "nautico", "paysandu", "remo", "santa_cruz"},
    1980: {"america_gb", "joinville", "nautico", "remo", "santa_cruz"},
    1981: {"goias", "joinville", "nautico", "paysandu", "santa_cruz"},
    1982: {"america_gb", "goias", "joinville", "nautico", "paysandu"},
    1983: {"america_gb", "goias", "joinville", "nautico", "paysandu"},
    1984: {"america_gb", "goias", "nautico", "santa_cruz"},
    1985: {"america_gb", "goias", "joinville", "nautico", "paysandu", "remo", "santa_cruz"},
    1986: {"america_gb", "goias", "nautico", "paysandu", "remo", "santa_cruz"},
}


def build_overlay(reports, archive_hashes, catalog_ids):
    seen_years, rows, proposals = set(), [], []
    for report in reports:
        year = report["year"]
        if (year not in KEY_YEARS or year in seen_years
                or report["edition_id"] != f"brasileirao:{year}"
                or report["evidence_id"] != f"rsssf-a-{year}"
                or report["archived_sha256"] != archive_hashes[year]
                or report["approved_results"] != 0 or report["ranking_authorized"] is not False):
            raise ValueError("Escopo, arquivo ou autorização divergente")
        seen_years.add(year)
        found = set()
        mapped = set()
        for row in report["participants"]:
            if row["approved"] is not False:
                raise ValueError("Registro-base já aprovado")
            raw = row.get("entry_roster_literal", row)
            label = row.get("source_table_name") or row.get("match_name") or row.get("group_match_label")
            coord = (raw.get("source_name"), raw.get("source_location"), raw.get("source_city"),
                     raw.get("source_uf"), label)
            cid, slot = row["club_id"], LITERALS.get(coord)
            if cid is not None and (cid not in catalog_ids or cid in mapped or slot is not None):
                raise ValueError("Vínculo canônico divergente")
            if cid is not None:
                mapped.add(cid)
            new_id = f"historical:{slot}" if slot is not None else None
            rows.append({"year": year, "club_id": cid, "club_id_candidate": new_id, "approved": False})
            if not slot:
                continue
            if slot in found or slot in catalog_ids or new_id in catalog_ids:
                raise ValueError("Proposta duplicada ou em catálogo")
            found.add(slot)
            proposals.append({**rows[-1], "edition_id": report["edition_id"],
                              "evidence_id": report["evidence_id"], "archived_sha256": report["archived_sha256"],
                              "source_name": coord[0], "source_location": coord[1], "source_city": coord[2],
                              "source_uf": coord[3], "source_label": coord[4], "identity_source_url": SOURCES[slot]})
        if found != KEY_YEARS[year] or len(mapped) != report["mapped_count"]:
            raise ValueError("Cobertura ou coordenada literal divergente")
    if seen_years != KEY_YEARS.keys():
        raise ValueError("Cobertura anual do lote divergente")
    return {"schema_version": 1, "scope": "candidate_identity_only", "rows": rows, "proposals": proposals,
            "proposed_count": len(proposals), "coverage": dict(Counter(p["club_id_candidate"] for p in proposals)),
            "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    evidence = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    archives = {x["year"]: x["sha256"] for x in evidence["evidence"] if x["year"] in KEY_YEARS
                and x["evidence_id"] == f"rsssf-a-{x['year']}"}
    reports = [import_module(f".serie_a_participation_{y}", __package__).build_review(root=root) for y in KEY_YEARS]
    return build_overlay(reports, archives, {c["id"] for c in catalog["clubs"]})


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
