"""Fecha a fila documental 1971–1974 sem homologar ou publicar identidades."""
from collections import Counter
import json

from .serie_a_historical_identity_extension import build_review as preceding_review
from .serie_a_standings_review import ROOT

MATO_GROSSO_DIVISION = "https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp31.htm"
# Chave: edição/evidência/nome/UF. Valor: identidade proposta/local/jurisdição/fonte.
SINGLETONS = {
    ("brasileirao:1972", "rsssf-a-1972", "ABC FC", "RN"):
        ("abc_rn", "Natal-RN", None,
         "https://novo.abcfc.com.br/historia"),
    ("brasileirao:1973", "rsssf-a-1973", "Moto Clube", "MA"):
        ("moto_club_ma", "São Luís-MA", None,
         "https://www.cbf.com.br/futebol-brasileiro/noticias/detalhes/competicoes-campeonato-brasileiro-serie-d/moto-club-celebra-87-anos-de-historia"),
    ("brasileirao:1973", "rsssf-a-1973", "EC Comercial", "MS"):
        ("comercial_campo_grande", "Campo Grande-MS", None,
         "https://www.santosfc.com.br/negreiros-nego-bom-de-bola/"),
    ("brasileirao:1974", "rsssf-a-1974", "SAMPAIO CORRÊA Futebol Clube", "MA"):
        ("sampaio_correa_ma", "São Luís", "Maranhão",
         "https://www.sampaiocorreafc.com.br/transparencia/"),
    ("brasileirao:1974", "rsssf-a-1974", "OPERÁRIO Futebol Clube", "MT"):
        ("operario_campo_grande", "Campo Grande", "Mato Grosso",
         "https://hemeroteca-pdf.bn.gov.br/098086/per098086_1974_06719.pdf#page=6"),
    ("brasileirao:1974", "rsssf-a-1974", "Associação Olímpica de ITABAIANA", "SE"):
        ("itabaiana_se", "Itabaiana", "Sergipe",
         "https://www.cbf.com.br/futebol-brasileiro/noticias/campeonato-brasileiro/a/itabaiana-completa-87-anos-de-fundacao"),
}
EXPECTED_ADDITIONS = {1972: 1, 1973: 2, 1974: 3}


def complete_overlay(prior):
    if (prior["canonical_count"], prior["base_null_count"], prior["proposed_count"],
            prior["remaining_unproposed_count"], prior["approved_results"], prior["ranking_authorized"]
            ) != (76, 50, 44, 6, 0, False):
        raise ValueError("Base do fechamento histórico divergente")
    rows, seen, additions = [], set(), Counter()
    for original in prior["rows"]:
        row = dict(original)
        key = (row["edition_id"], row["evidence_id"], row["source_name"], row["source_uf"])
        if key in SINGLETONS:
            candidate, location, jurisdiction, source = SINGLETONS[key]
            year = row["year"]
            if (key in seen or row["club_id"] is not None or row["club_id_candidate"] is not None
                    or row["approved"] is not False or row["source_location"] != location
                    or row.get("source_jurisdiction") != jurisdiction
                    or row.get("roster_listed", True) is not True
                    or key[:2] != (f"brasileirao:{year}", f"rsssf-a-{year}")):
                raise ValueError("Coordenada singular divergente, duplicada ou ocupada")
            row.update(club_id_candidate=candidate, identity_method="exact_roster_historical_singleton",
                       identity_evidence_url=source)
            if candidate in {"comercial_campo_grande", "operario_campo_grande"}:
                row["historical_jurisdiction_evidence_url"] = MATO_GROSSO_DIVISION
            seen.add(key)
            additions[year] += 1
        rows.append(row)
    canonical = {r["club_id"] for r in rows if r["club_id"] is not None}
    candidates = [r for r in rows if r["club_id_candidate"] is not None]
    candidate_ids = {r["club_id_candidate"] for r in candidates}
    if (seen != SINGLETONS.keys() or additions != EXPECTED_ADDITIONS or len(rows) != 126
            or sum(r["club_id"] is not None for r in rows) != 76 or len(candidates) != 50
            or len(candidate_ids) != 25 or canonical & candidate_ids
            or any(r["club_id"] is not None or r["approved"] is not False for r in candidates)):
        raise ValueError("Cobertura ou segregação das propostas divergente")
    return {**prior, "rows": rows, "proposed_count": len(candidates),
            "proposed_distinct_ids": len(candidate_ids), "remaining_unproposed_count": 0,
            "singleton_proposal_count": len(seen)}


def build_review(*, root=ROOT):
    return complete_overlay(preceding_review(root=root))


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
