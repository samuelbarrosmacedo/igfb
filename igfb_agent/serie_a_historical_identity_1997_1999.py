"""Propostas isoladas de identidade a partir dos recortes documentais de 1997–99."""
from collections import Counter
import json
from pathlib import Path

from .candidates import ROOT
from .serie_a_identity_review import CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW
from .serie_a_historical_identity_1991_1996 import SOURCES as PREVIOUS
from .serie_a_participation_1997_1998 import build_review as review_97_98
from .serie_a_participation_1999 import build_review as review_99

SOURCES = {
    **{slug: PREVIOUS[slug] for slug in ("america_mg", "criciuma", "goias", "parana", "uniao_sao_joao")},
    "america_rn": "https://www.cbf.com.br/a-cbf/noticias/detalhes/arbitragem/cbf-parabeniza-fnf-pelos-107-anos-de-fundacao",
    "ponte_preta": "https://pontepreta.com.br/nossa-historia/",
    "gama": "https://ffdf.com.br/pt/clubes/view.php?q=324",
    "botafogo_sp": "https://www.cbf.com.br/futebol-brasileiro/noticias/detalhes/competicoes-campeonato-brasileiro-serie-b/botafogo-sp-completa-106-anos-de-historia",
}
EXTRA = {
    (1998, "ponte_preta"): "https://pontepreta.com.br/historica-campanha-do-acesso-ao-brasileirao-em-1997-completa-26-anos-nesta-quinta-feira-7/",
    (1999, "ponte_preta"): "https://pontepreta.com.br/data-22-de-julho-ha-26-anos-ponte-disputava-final-da-serie-a2-garantida-na-elite-estadual-e-de-olho-no-brasileirao-1999/",
    (1999, "botafogo_sp"): "https://botafogofutebolsa.com.br/ratinho/",
}
ARCHIVES = {
    1997: "889fa65d3ca0741d74f08858b671c077feb82f3c1a5419d6af86442b1f176ece",
    1998: "8eca7b274694553701d50473792f5e26a248c2faad04bd75dfce8df249fb0cb1",
    1999: "f715fd77cdcfc6a15b875f6ebab4ecd766f3e6b99d9632efb08d895ff75bb476",
}
# (ano, nome na tabela, cidade e UF impressas, testemunho literal da fase principal).
# Ausência de elenco mantém cidade/UF nulas; o documento de identidade não preenche a tabela.
LITERALS = {
    (1997, "Paraná", "Curitiba", "PR", "Parana         2-1 Sport          [Jul 6]"): "parana",
    (1997, "América/RN", "Natal", "RN", "America        1-1 Criciuma"): "america_rn",
    (1997, "Goiás", "Goiânia", "GO", "Juventude      0-0 Goias"): "goias",
    (1997, "Criciúma", "Criciúma", "SC", "America        1-1 Criciuma"): "criciuma",
    (1997, "União São João", "Araras", "SP", "Atletico/PR    2-0 Uniao Sao Joao [Jul 6]"): "uniao_sao_joao",
    (1998, "Ponte Preta", None, None, "Guarani       2-0 Ponte Preta"): "ponte_preta",
    (1998, "Paraná", None, None, "Juventude     3-0 Parana"): "parana",
    (1998, "América/MG", None, None, "Portuguesa    2-1 America/MG"): "america_mg",
    (1998, "Goiás", None, None, "Vitoria       1-2 Goias"): "goias",
    (1998, "América/RN", None, None, "America/RN    0-4 Sport"): "america_rn",
    (1999, "Ponte Preta", None, None, "Flamengo      1-0 Ponte Preta"): "ponte_preta",
    (1999, "Gama", None, None, "Gama          2-4 Corinthians"): "gama",
    (1999, "Paraná", None, None, "Paraná        0-2 Santos"): "parana",
    (1999, "Botafogo/SP", None, None, "Botafogo/SP   4-2 Portuguesa"): "botafogo_sp",
}
EXPECTED_ROWS = {1997: (26, 21), 1998: (24, 19), 1999: (22, 18)}


def build_overlay(reports, catalog):
    years, found, rows, proposals = set(), set(), [], []
    for report in reports:
        year = report["year"]
        if (year in years or year not in ARCHIVES or report["edition_id"] != f"brasileirao:{year}"
                or report["evidence_id"] != f"rsssf-a-{year}" or report["archived_sha256"] != ARCHIVES[year]
                or report["approved_results"] != 0 or report["ranking_authorized"] is not False):
            raise ValueError("Escopo anual, arquivo ou autorização divergente")
        years.add(year)
        mapped, labels = set(), set()
        for row in report["participants"]:
            label = row.get("source_table_name") or row["match_name"]
            if row["approved"] is not False or label in labels:
                raise ValueError("Registro-base aprovado ou duplicado")
            labels.add(label)
            witness = row["played_witness"]["source_fixture"]
            key = (year, label, row.get("source_city"), row.get("source_uf"), witness)
            canonical, slug = row["club_id"], LITERALS.get(key)
            if canonical is not None:
                if canonical not in catalog or canonical in mapped or slug:
                    raise ValueError("ID canônico alterado ou sobreposto")
                mapped.add(canonical)
            proposed = f"historical:{slug}" if slug else None
            rows.append({"year": year, "club_id": canonical, "club_id_candidate": proposed, "approved": False})
            if slug:
                if key in found or slug in catalog or proposed in catalog:
                    raise ValueError("Proposta duplicada ou em catálogo")
                found.add(key)
                proposals.append({
                    **rows[-1], "evidence_id": report["evidence_id"], "archived_sha256": ARCHIVES[year],
                    "source_label": label, "source_city": key[2], "source_uf": key[3],
                    "played_witness": witness, "identity_source_url": SOURCES[slug],
                    "secondary_identity_source_url": EXTRA.get((year, slug)),
                })
        if (len(labels), len(mapped)) != EXPECTED_ROWS[year] or len(mapped) != report["mapped_count"]:
            raise ValueError("Cobertura histórica divergente")
    if years != ARCHIVES.keys() or found != LITERALS.keys():
        raise ValueError("Edições ou testemunhos de identidade não conferem")
    return {
        "schema_version": 1, "scope": "candidate_identity_only", "rows": rows, "proposals": proposals,
        "proposed_count": len(proposals), "coverage": dict(Counter(x["club_id_candidate"] for x in proposals)),
        "approved_results": 0, "ranking_authorized": False,
    }


def build_review(*, root=ROOT):
    root = Path(root)
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    return build_overlay(
        [review_97_98(1997, root=root), review_97_98(1998, root=root), review_99(root=root)],
        {club["id"] for club in catalog["clubs"]} - CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW,
    )
