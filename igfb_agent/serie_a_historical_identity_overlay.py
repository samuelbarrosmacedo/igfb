"""Overlay de identidades propostas; não altera os relatórios-base."""
from collections import Counter
import json

from .serie_a_identity_review import PROPOSED_CATALOG_CLUBS, PROPOSED_IDENTITY_SOURCES
from .serie_a_participation_1971_1972 import build_review as review_1971_1972
from .serie_a_participation_1973_1974 import build_review as review_1973_1974
from .serie_a_standings_review import ROOT

# (edição, evidência RSSSF, nome integral do roster, UF do roster) -> ID proposto.
EXACT_ROSTER = {
    ("brasileirao:1971", "rsssf-a-1971", "América FC", "MG"): "america_mg",
    ("brasileirao:1972", "rsssf-a-1972", "América FC", "MG"): "america_mg",
    ("brasileirao:1973", "rsssf-a-1973", "América FC", "MG"): "america_mg",
    ("brasileirao:1974", "rsssf-a-1974", "AMÉRICA Futebol Clube", "MG"): "america_mg",
    ("brasileirao:1973", "rsssf-a-1973", "América FC", "RN"): "america_rn",
    ("brasileirao:1974", "rsssf-a-1974", "AMÉRICA Futebol Clube", "RN"): "america_rn",
    ("brasileirao:1971", "rsssf-a-1971", "Santa Cruz FC", "PE"): "santa_cruz",
    ("brasileirao:1972", "rsssf-a-1972", "Santa Cruz FC", "PE"): "santa_cruz",
    ("brasileirao:1973", "rsssf-a-1973", "Santa Cruz FC", "PE"): "santa_cruz",
    ("brasileirao:1974", "rsssf-a-1974", "SANTA CRUZ Futebol Clube", "PE"): "santa_cruz",
    ("brasileirao:1972", "rsssf-a-1972", "C Náutico Capibaribe", "PE"): "nautico",
    ("brasileirao:1973", "rsssf-a-1973", "C Náutico Capibaribe", "PE"): "nautico",
    ("brasileirao:1974", "rsssf-a-1974", "Clube NÁUTICO Capibaribe", "PE"): "nautico",
    ("brasileirao:1973", "rsssf-a-1973", "Paysandu SC", "PA"): "paysandu",
    ("brasileirao:1974", "rsssf-a-1974", "PAYSANDU Sport Club", "PA"): "paysandu",
    ("brasileirao:1973", "rsssf-a-1973", "Goiás EC", "GO"): "goias",
    ("brasileirao:1974", "rsssf-a-1974", "Centro Sportivo Alagoano - CSA", "AL"): "csa",
    ("brasileirao:1973", "rsssf-a-1973", "Figueirense FC", "SC"): "figueirense",
    ("brasileirao:1974", "rsssf-a-1974", "AVAÍ Futebol Clube", "SC"): "avai",
}
INSTITUTIONAL_SOURCES = {
    "america_rn": "https://www.cbf.com.br/a-cbf/noticias/detalhes/arbitragem/cbf-parabeniza-fnf-pelos-107-anos-de-fundacao",
    "goias": "https://antigo.goiasec.com.br/acervo/goias-completa-mil-jogos-na-serie-a-do-campeonato-brasileiro/",
    "csa": "https://www.futeboldealagoas.net/novo/clube/csa",
    "figueirense": "https://figueirense.com.br/figueirense-completa-103-anos-de-glorias-e-tradicao/",
    "avai": "https://avai.com.br/avai-se-prepara-para-a-11a-participacao-na-primeira-divisao-nacional/",
}
GOIAS_EDITION = ("brasileirao:1974", "rsssf-a-1974")
EXPECTED_ROWS = {1971: 20, 1972: 26, 1973: 40, 1974: 40}
EXPECTED_CANDIDATES = {1971: 2, 1972: 3, 1973: 7, 1974: 8}


def build_overlay(editions):
    proposals = {row["id"]: row for row in PROPOSED_CATALOG_CLUBS}
    rows, seen, years = [], set(), set()
    for edition in editions:
        year = edition["year"]
        identity = (edition["edition_id"], edition["evidence_id"])
        if (year in years or year not in EXPECTED_ROWS
                or identity != (f"brasileirao:{year}", f"rsssf-a-{year}")
                or len(edition["participants"]) != EXPECTED_ROWS[year]):
            raise ValueError("Edição histórica ausente, duplicada ou divergente")
        years.add(year)
        edition_ids = set()
        for row in edition["participants"]:
            if row["approved"] is not False:
                raise ValueError("Participação não candidata")
            key = (*identity, row["source_name"], row["source_uf"])
            club_id = EXACT_ROSTER.get(key)
            method = "exact_roster" if club_id else None
            if identity == GOIAS_EDITION and row.get("source_table_name") == "Goiás":
                games = edition["opening_games"]["B"]
                if (row["source_group"] != "B" or row["roster_listed"] is not False
                        or any(row[field] is not None for field in
                               ("source_name", "source_uf", "source_location", "source_jurisdiction"))
                        or sum((game["home"], game["away"], game["home_goals"], game["away_goals"])
                               == ("Goiás", "Sport", 1, 0) for game in games) != 1):
                    raise ValueError("Goiás 1974 perdeu a coordenada histórica")
                club_id, method = "goias", "table_and_game_with_club_confirmation"
            if club_id:
                proposal = proposals.get(club_id)
                if (not proposal or row["club_id"] is not None
                        or (method == "exact_roster" and row["source_uf"] != proposal["state"])
                        or key in seen or club_id in edition_ids):
                    raise ValueError("Vínculo histórico duplicado, canônico ou incompatível")
                seen.add(key)
                edition_ids.add(club_id)
                identity_url = INSTITUTIONAL_SOURCES.get(club_id) or PROPOSED_IDENTITY_SOURCES[
                    proposal["identity_source_ids"][0]]
            else:
                identity_url = None
            rows.append({**row, "year": year, "edition_id": identity[0], "evidence_id": identity[1],
                         "source_url": edition["source_url"], "archived_sha256": edition["archived_sha256"],
                         "club_id_candidate": club_id, "identity_method": method,
                         "identity_evidence_url": identity_url})
    if (years != EXPECTED_ROWS.keys()
            or seen != set(EXACT_ROSTER) | {(*GOIAS_EDITION, None, None)}
            or Counter(r["year"] for r in rows if r["club_id_candidate"]) != EXPECTED_CANDIDATES):
        raise ValueError("Cobertura de identidades propostas divergente")
    canonical = sum(row["club_id"] is not None for row in rows)
    candidate_ids = {row["club_id_candidate"] for row in rows if row["club_id_candidate"]}
    candidate_count = len(seen)
    if canonical != 76 or len(candidate_ids) != 9 or candidate_count != 20:
        raise ValueError("Contagem canônica ou candidata divergente")
    return {"rows": rows, "canonical_count": canonical, "base_null_count": len(rows) - canonical,
            "proposed_count": candidate_count, "proposed_distinct_ids": len(candidate_ids),
            "remaining_unproposed_count": len(rows) - canonical - candidate_count,
            "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    first = review_1971_1972(root=root)
    second = review_1973_1974(root=root)
    return build_overlay([*first["editions"], *second["editions"]])


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
