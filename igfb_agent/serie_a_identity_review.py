"""Confronta nomes de classificações com IDs existentes, sem homologar resultados."""
import argparse
import json
from collections import Counter
from pathlib import Path

from .serie_a_standings_review import ROOT, build_review

# Nome exato no recorte 2003–2025, sem comparação aproximada ou remoção de UF.
CATALOG_ALIASES = {
    "atletico_mg": ("Atlético Mineiro", "Atlético-MG", "Atlético/MG"),
    "athletico_pr": ("Athletico Paranaense", "Athletico/PR", "Athlético-PR", "Atlético-PR", "Atlético/PR"),
    "bahia": ("Bahia", "Bahia/BA"),
    "botafogo": ("Botafogo", "Botafogo/RJ"),
    "ceara": ("Ceará", "Ceará/CE"),
    "corinthians": ("Corinthians", "Corinthians/SP"),
    "coritiba": ("Coritiba", "Coritiba/PR"),
    "cruzeiro": ("Cruzeiro", "Cruzeiro/MG"),
    "flamengo": ("Flamengo", "Flamengo/RJ"),
    "fluminense": ("Fluminense", "Fluminense/RJ"),
    "fortaleza": ("Fortaleza", "Fortaleza/CE"),
    "gremio": ("Grêmio", "Grêmio/RS"),
    "guarani": ("Guarani",),
    "internacional": ("Internacional", "Internacional/RS"),
    "juventude": ("Juventude", "Juventude/RS"),
    "mirassol": ("Mirassol/SP",),
    "palmeiras": ("Palmeiras", "Palmeiras/SP"),
    "portuguesa": ("Portuguesa",),
    "bragantino": ("Red Bull Bragantino", "Red Bull Bragantino/SP"),
    "santos": ("Santos", "Santos/SP"),
    "sport": ("Sport", "Sport Recife", "Sport/PE"),
    "sao_caetano": ("São Caetano",),
    "sao_paulo": ("São Paulo", "São Paulo/SP"),
    "vasco": ("Vasco da Gama", "Vasco da Gama/RJ"),
    "vitoria": ("Vitória", "Vitória/BA"),
}

# Fonte, edição, posição e grafia específicas. Um candidato sem ID de catálogo
# nunca vira um clube novo só por aparecer em uma classificação.
CBF_2019 = "https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-a/2019/20003/20006/20001/20058?tab=estatisticas"
CBF_2021 = "https://www.cbf.com.br/futebol-brasileiro/noticias/competicoes-campeonato-brasileiro-serie-a/competicoes-campeonato-brasileiro-serie-a-jogos/2021-42-1-380"
EDITION_ALIASES = {
    ("cbf_normalized_final_table", 2019, 13, "Atlético"): ("atletico_mg", None, CBF_2019),
    ("cbf_normalized_final_table", 2021, 9, "Atlético"): (None, "Atlético Goianiense (GO)", CBF_2021),
    ("cbf_normalized_final_table", 2021, 8, "America"): (None, "América Futebol Clube (MG)", CBF_2021),
}
NON_GLOBAL_NAMES = frozenset({
    "Atlético", "America", "América", "Barueri", "Grêmio Prudente",
})


def _alias_index(club_ids, groups):
    result = {}
    for club_id, aliases in groups.items():
        if club_id not in club_ids:
            raise ValueError(f"ID ausente no catálogo: {club_id}")
        for alias in aliases:
            if not alias or alias in NON_GLOBAL_NAMES or alias in result:
                raise ValueError(f"Alias global ambíguo, vazio ou duplicado: {alias}")
            result[alias] = club_id
    return result


def resolve_rows(tables, club_ids):
    """Emite estados candidatos sem gravar no catálogo nem recalcular resultados."""
    index = _alias_index(club_ids, CATALOG_ALIASES)
    rows, seen_edition_aliases, seen_years = [], set(), set()
    for table in tables:
        year = table["year"]
        if type(year) is not int or not 2003 <= year <= 2025 or year in seen_years:
            raise ValueError("Edição fora do recorte ou repetida")
        if table.get("approved") is not False:
            raise ValueError("A resolução só recebe tabelas candidatas")
        seen_years.add(year)
        ids_in_edition, positions = set(), set()
        for row in table["rows"]:
            name, position = row["source_club"], row["position"]
            if type(position) is not int or position < 1 or position in positions:
                raise ValueError(f"Posição inválida ou repetida em {year}: {position}")
            positions.add(position)
            key = (table["source_kind"], year, position, name)
            edition_match = EDITION_ALIASES.get(key)
            evidence_url, known_name = None, None
            if edition_match:
                club_id, known_name, evidence_url = edition_match
                seen_edition_aliases.add(key)
                state = "catalog_candidate" if club_id else "known_identity_missing_from_catalog"
            else:
                club_id = index.get(name)
                state = ("catalog_candidate" if club_id else "needs_identity_evidence"
                         if name in NON_GLOBAL_NAMES else "no_catalog_alias")
            if club_id:
                if club_id not in club_ids or club_id in ids_in_edition:
                    raise ValueError(f"ID inválido ou duplicado em {year}: {club_id}")
                ids_in_edition.add(club_id)
            rows.append({
                "year": year, "position": position, "source_club": name,
                "source_kind": table["source_kind"], "source_url": table["source_url"],
                "source_evidence_id": table["evidence_id"], "club_id_candidate": club_id,
                "documented_name_without_catalog": known_name, "identity_evidence_url": evidence_url,
                "status": state, "approved": False,
            })
    applicable = {key for key in EDITION_ALIASES if key[1] in seen_years}
    if not applicable <= seen_edition_aliases:
        raise ValueError("A grafia, a posição ou a origem de um alias de edição mudou")
    return rows


def build_identity_review(root=ROOT):
    root = Path(root)
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    catalog_ids = [item["id"] for item in catalog["clubs"]]
    if len(set(catalog_ids)) != len(catalog_ids):
        raise ValueError("Catálogo tem IDs repetidos")
    standings = build_review(root)
    rows = resolve_rows(standings["tables"], set(catalog_ids))
    return {
        "schema_version": 1, "scope": standings["scope"],
        "rows": rows, "total_rows": len(rows),
        "status_counts": dict(Counter(r["status"] for r in rows)),
        "distinct_catalog_candidates": len({r["club_id_candidate"] for r in rows if r["club_id_candidate"]}),
        "approved_results": 0, "ranking_authorized": False,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    body = json.dumps(build_identity_review(), indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.write_text(body, encoding="utf-8")
    else:
        print(body, end="")


if __name__ == "__main__":
    main()
