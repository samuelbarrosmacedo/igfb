"""Overlay de identidade documental de 2001–02, sem alterar os relatórios-base."""
from collections import Counter
import json
from pathlib import Path

from .candidates import ROOT
from .serie_a_identity_review import CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW
from .serie_a_historical_identity_1991_1996 import SOURCES as PREVIOUS_EARLY
from .serie_a_historical_identity_1997_1999 import SOURCES as PREVIOUS_RECENT
from .serie_a_participation_2001_2002 import build_review as participation_review

ARCHIVES = {
    2001: ("dc5ba46cc9b5f3133603d50f9d1d1bb16ddac5e74bb68f7be0d87c88f38b2be7", 28, 21),
    2002: ("3d320024f1f90e508a5e235584e90dac5cc2a3daf872e46da36df58bebfa1a63", 26, 20),
}
SOURCES = {
    **{slug: PREVIOUS_EARLY[slug] for slug in ("america_mg", "goias", "parana", "paysandu", "santa_cruz")},
    **{slug: PREVIOUS_RECENT[slug] for slug in ("ponte_preta", "gama", "botafogo_sp")},
    "figueirense": "https://figueirense.com.br/wp-content/uploads/2025/07/GUIA-DO-JOGO-FFC-x-ANA.pdf#page=3",
}
# Ano, clube da fase, roster, cidade/UF e testemunho literalmente presentes.
LITERALS = {
    (2001, "Ponte Preta", "AA Ponte Preta (Campinas-SP)", "Campinas", "SP", "Flamengo       0-0  Ponte Preta"): "ponte_preta",
    (2001, "Goiás", "Goiás EC (Goiânia-GO)", "Goiânia", "GO", "Portuguesa     0-1  Goiás"): "goias",
    (2001, "Paraná", "Paraná Clube (Curitiba-PR)", "Curitiba", "PR", "Paraná         1-0  Cruzeiro"): "parana",
    (2001, "Gama", "SE Gama (Brasília-DF)", "Brasília", "DF", "Gama           0-0  Vasco da Gama"): "gama",
    (2001, "Santa Cruz", "Santa Cruz FC (Recife-PE)", "Recife", "PE", "Santos         1-1  Santa Cruz"): "santa_cruz",
    (2001, "América-MG", "América FC (Belo Horizonte-MG)", "Belo Horizonte", "MG", "Botafogo-RJ    1-1  América"): "america_mg",
    (2001, "Botafogo-SP", "Botafogo FC (Ribeirão Preto-SP)", "Ribeirão Preto", "SP", "Botafogo-SP    2-2  São Paulo"): "botafogo_sp",
    (2002, "Goiás", "Goiás EC (Goiânia-GO)", "Goiânia", "GO", "Goiás          3-1  Portuguesa"): "goias",
    (2002, "Ponte Preta", "AA Ponte Preta (Campinas-SP)", "Campinas", "SP", "Juventude      1-0  Ponte Preta"): "ponte_preta",
    (2002, "Figueirense", "Figueirense FC (Florianópolis-SC)", "Florianópolis", "SC", "Vasco da Gama  2-0  Figueirense"): "figueirense",
    (2002, "Paysandu", "Paysandu SC (Belém-PA)", "Belém", "PA", "São Paulo      4-2  Paysandu"): "paysandu",
    (2002, "Paraná", "Paraná Clube (Curitiba-PR)", "Curitiba", "PR", "Paraná         2-1  São Caetano"): "parana",
    (2002, "Gama", "SE Gama (Brasília-DF)", "Brasília", "DF", "Bahia          1-0  Gama"): "gama",
}


def build_overlay(reports, catalog):
    years, found, rows, proposals = set(), set(), [], []
    for report in reports:
        year = report["year"]
        if year in years or year not in ARCHIVES:
            raise ValueError("Ano inesperado ou duplicado")
        digest, expected_total, expected_mapped = ARCHIVES[year]
        if (report["edition_id"] != f"brasileirao:{year}" or report["evidence_id"] != f"rsssf-a-{year}"
                or report["archived_sha256"] != digest or report["approved_results"] != 0
                or report["ranking_authorized"] is not False):
            raise ValueError("Arquivo, edição ou autorização divergente")
        years.add(year)
        mapped, labels = set(), set()
        for row in report["participants"]:
            label = row["match_name"]
            if row["approved"] is not False or label in labels or row["played_games"] != expected_total - 1:
                raise ValueError("Registro-base aprovado, duplicado ou sem cobertura esportiva")
            labels.add(label)
            key = (year, label, row["source_roster"], row["source_city"], row["source_uf"],
                   row["played_witness"]["source_fixture"])
            canonical, slug = row["club_id"], LITERALS.get(key)
            if canonical is not None:
                if slug or canonical in mapped or canonical not in catalog:
                    raise ValueError("ID canônico alterado ou sobreposto")
                mapped.add(canonical)
            elif not slug:
                raise ValueError("Proposta sem chave documental exata")
            proposed = f"historical:{slug}" if slug else None
            rows.append({"year": year, "club_id": canonical, "club_id_candidate": proposed, "approved": False})
            if slug:
                if key in found or slug in catalog or proposed in catalog:
                    raise ValueError("Proposta repetida ou em catálogo")
                found.add(key)
                proposals.append({
                    **rows[-1], "edition_id": report["edition_id"], "evidence_id": report["evidence_id"],
                    "archived_sha256": digest, "source_label": label, "source_roster": key[2],
                    "source_city": key[3], "source_uf": key[4], "played_witness": key[5],
                    "identity_source_url": SOURCES[slug],
                })
        if (len(labels), len(mapped)) != (expected_total, expected_mapped) or len(mapped) != report["mapped_count"]:
            raise ValueError("Cobertura original divergente")
    if years != ARCHIVES.keys() or found != LITERALS.keys():
        raise ValueError("Edições ou testemunhos incompletos")
    return {"schema_version": 1, "scope": "candidate_identity_only", "rows": rows, "proposals": proposals,
            "proposed_count": len(proposals), "coverage": dict(Counter(r["club_id_candidate"] for r in proposals)),
            "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]
    return build_overlay([participation_review(year, root=root) for year in ARCHIVES], {r["id"] for r in catalog} - CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW)
