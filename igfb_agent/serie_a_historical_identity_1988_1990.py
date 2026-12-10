"""Identidades propostas; não altera relatórios-base ou exportação pública."""
from collections import Counter
from pathlib import Path
from .serie_a_identity_review import CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW
import json

from .serie_a_historical_identity_extension import IDENTITY_SOURCES as HISTORICAL_SOURCES
from .serie_a_identity_review import PROPOSED_IDENTITY_SOURCES
from .serie_a_participation_1988 import build_review as review_1988
from .serie_a_participation_1989 import build_review as review_1989
from .serie_a_participation_1990 import build_review as review_1990
from .serie_a_standings_review import ROOT

SOURCES = {
    "america_gb": HISTORICAL_SOURCES["america_gb"],
    "criciuma": PROPOSED_IDENTITY_SOURCES["cbf-criciuma-identidade"],
    "goias": "https://antigo.goiasec.com.br/acervo/goias-completa-mil-jogos-na-serie-a-do-campeonato-brasileiro/",
    "internacional_limeira_sp": "https://interdelimeira.com/wp-content/uploads/2026/01/ESTATUTO-ASSOCIACAO-ATLETICA-INTERNACIONAL-FINALIZADO.pdf#page=1",
    "nautico": "https://www.nautico-pe.com.br/index.php/downloadArquivoNoticia2/4261/NOVO_ESTATUTO_versao_final.pdf#page=1",
    "santa_cruz": PROPOSED_IDENTITY_SOURCES["santa-cruz-oficial"],
    "sao_jose_dos_campos_sp": "https://saojoseec.com.br/o-clube/",
}
EDITION_ARCHIVE = {
    1988: ("brasileirao:1988", "rsssf-a-1988", "33a66e450bc518f2ea62675769a1fbfb9025cd07b98c90b5bd7ae1ca5dd1e34e", 24, 20),
    1989: ("brasileirao:1989", "rsssf-a-1989", "f89e01968e32a3283fce533af630aa9104e5e8c24ea503be74bb9174bc1cbfb8", 22, 19),
    1990: ("brasileirao:1990", "rsssf-a-1990", "796407bd3df7efed70d5d14b78d8e33584cb39d7bcb7717248c3b3775436400a", 20, 16),
}
# Ano, rótulo da partida, roster, cidade, UF do arquivo; nenhuma normalização.
KEYS = {
    (1988, "Goiás", "3-GOIÁS ESPORTE CLUBE (GOIÂNIA-GO)", "GOIÂNIA", "GO"): "goias",
    (1988, "Santa Cruz", "8-SANTA CRUZ FUTEBOL CLUBE (RECIFE-PE)", "RECIFE", "PE"): "santa_cruz",
    (1988, "América", "10-AMÉRICA FUTEBOL CLUBE (RIO DE JANEIRO-RJ)", "RIO DE JANEIRO", "RJ"): "america_gb",
    (1988, "Criciúma", "18-CRICIÚMA ESPORTE CLUBE (CRICIÚMA-SC)", "CRICIÚMA", "SC"): "criciuma",
    (1989, "Goiás", "3-GOIÁS ESPORTE CLUBE (GOIÂNIA-GO)", "GOIÂNIA", "GO"): "goias",
    (1989, "Náutico", "8-CLUBE NÁUTICO CAPIBARIBE (RECIFE-PE)", "RECIFE", "PE"): "nautico",
    (1989, "Internacional-SP", "16-ASSOCIAÇÃO ATLÉTICA INTERNACIONAL (LIMEIRA-SP)", "LIMEIRA", "SP"): "internacional_limeira_sp",
    (1990, "Goiás", "Esporte Clube GOIÁS (Goiânia-GO)", "Goiânia", "GO"): "goias",
    (1990, "Náutico", "Clube NÁUTICO Capibaribe (Recife-PE)", "Recife", "PE"): "nautico",
    (1990, "Internacional-SP", "Associação Atlética INTERNACIONAL (Limeira-SP)", "Limeira", "SP"): "internacional_limeira_sp",
    (1990, "São José", "SÃO JOSÉ Esporte Clube (São José dos Campos-SP)", "São José dos Campos", "SP"): "sao_jose_dos_campos_sp",
}


def build_overlay(reports, catalog_ids):
    proposals, rows = [], []
    seen = set()
    seen_year = set()
    identities = set()
    coverage = {}
    for report in reports:
        year = report["year"]
        edition, evidence, digest, total, mapped = EDITION_ARCHIVE[year]
        if (year in seen_year or (report["edition_id"], report["evidence_id"], report["archived_sha256"])
                != (edition, evidence, digest) or report["approved_results"] != 0
                or report["ranking_authorized"] is not False or len(report["participants"]) != total):
            raise ValueError("Edição, arquivo ou estado do relatório original divergente")
        seen_year.add(year)
        canonical = set()
        count = 0
        for row in report["participants"]:
            key = (year, row["match_name"], row["source_roster"], row["source_city"], row["source_uf"])
            if row["approved"] is not False:
                raise ValueError("O overlay não aceita participações aprovadas")
            if row["club_id"] is not None:
                if key in KEYS or row["club_id"] in canonical or row["club_id"] not in catalog_ids:
                    raise ValueError("Mapeamento original alterado ou inválido")
                canonical.add(row["club_id"])
                rows.append({"year": year, "club_id": row["club_id"], "club_id_candidate": None,
                             "approved": False})
                continue
            if key not in KEYS or key in seen:
                raise ValueError("Chave literal nula ausente ou duplicada")
            slot = KEYS[key]
            if slot in catalog_ids or f"historical:{slot}" in catalog_ids:
                raise ValueError("Proposta não pode ser ID do catálogo")
            seen.add(key)
            identities.add(slot)
            count += 1
            rows.append({"year": year, "club_id": None, "club_id_candidate": f"historical:{slot}",
                         "approved": False})
            proposals.append({"year": year, "edition_id": edition, "evidence_id": evidence,
                              "archived_sha256": digest, "match_name": key[1], "source_roster": key[2],
                              "source_city": key[3], "source_uf": key[4], "club_id": None,
                              "proposed_identity_id": f"historical:{slot}",
                              "identity_source_url": SOURCES[slot], "approved": False,
                              "status": "candidate_identity_only"})
        if len(canonical) != mapped or report["mapped_count"] != mapped:
            raise ValueError("Contagem de IDs originais divergente")
        coverage[year] = {"base_total": total, "canonical_count": mapped,
                          "proposed_count": count, "unproposed_count": total - mapped - count}
    if seen_year != EDITION_ARCHIVE.keys() or seen != KEYS.keys() or identities != SOURCES.keys():
        raise ValueError("Cobertura incompleta das chaves previstas")
    return {"schema_version": 1, "scope": "candidate_identity_overlay", "coverage": coverage,
            "proposals": proposals, "proposed_identity_count": len(identities),
            "rows": rows, "proposed_count": len(proposals),
            "proposed_occurrences": dict(Counter(r["proposed_identity_id"] for r in proposals)),
            "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    catalog = {c["id"] for c in json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]} - CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW
    return build_overlay([read(root=root) for read in (review_1988, review_1989, review_1990)], catalog)


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
