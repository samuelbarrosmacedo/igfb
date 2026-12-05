"""Amplia o overlay documental sem criar IDs canônicos ou homologar dados."""
from collections import Counter
import json

from .serie_a_historical_identity_overlay import build_review as base_review
from .serie_a_standings_review import ROOT

GUANABARA_SOURCE = "https://www.rj.gov.br/ceperj/limitesintermunicipaisedivisas"
IDENTITY_SOURCES = {
    "america_gb": "https://americario.com.br/wp-content/uploads/2024/02/Estatuto2018.pdf#page=3",
    "nacional_am": "https://www.manaus.am.gov.br/noticia/reconhecimento/prefeito-recebe-titulo-de-socio-benemerito-em-festa-de-105-anos-do-nacional/",
    "remo": "https://www.clubedoremo.com.br/estatuto-do-clube-do-remo.pdf#page=5",
    "crb": "https://www.futeboldealagoas.net/novo//clube/crb",
    "rio_negro_am": "https://www.manaus.am.gov.br/noticia/manaus/prefeito-tomba-predio-do-rio-negro-como-patrimonio-historico/",
    "olaria": "https://www.fferj.com.br/clubes/olaria-ac",
    "desportiva_es": "https://futebolcapixaba.com/time/a-desportiva-ferroviaria-v-r-d/",
    "ceub": "https://www.uniceub.br/arquivo/84ng_20250321104948%2Apdf?AID=5455#page=12",
    "tiradentes_pi": "https://www.pm.pi.gov.br/set.php",
    "sergipe": "https://fsf-se.com.br/cbf-promove-ajuste-no-horario-da-partida-entre-sergipe-e-retro/",
}
# Tupla exata: edição, evidência, grafia de roster e UF histórica.
# Os valores são chaves de propostas documentais, não inscrições no catálogo.
EXACT_COORDINATES = {
    ("brasileirao:1971", "rsssf-a-1971", "América FC", "GB"): ("america_gb", "Rio de Janeiro-GB"),
    ("brasileirao:1972", "rsssf-a-1972", "América FC", "GB"): ("america_gb", "Rio de Janeiro-GB"),
    ("brasileirao:1973", "rsssf-a-1973", "América FC", "GB"): ("america_gb", "Rio de Janeiro-GB"),
    ("brasileirao:1974", "rsssf-a-1974", "AMÉRICA Futebol Clube", "GB"): ("america_gb", "Rio de Janeiro"),
    ("brasileirao:1972", "rsssf-a-1972", "Nacional FC", "AM"): ("nacional_am", "Manaus-AM"),
    ("brasileirao:1973", "rsssf-a-1973", "Nacional FC", "AM"): ("nacional_am", "Manaus-AM"),
    ("brasileirao:1974", "rsssf-a-1974", "NACIONAL Futebol Clube", "AM"): ("nacional_am", "Manaus"),
    ("brasileirao:1972", "rsssf-a-1972", "Clube do Remo", "PA"): ("remo", "Belém-PA"),
    ("brasileirao:1973", "rsssf-a-1973", "Clube do Remo", "PA"): ("remo", "Belém-PA"),
    ("brasileirao:1974", "rsssf-a-1974", "Clube do REMO", "PA"): ("remo", "Belém"),
    ("brasileirao:1972", "rsssf-a-1972", "Clube de Regatas Brasil", "AL"): ("crb", "Maceió-AL"),
    ("brasileirao:1973", "rsssf-a-1973", "Clube de Regatas Brasil - CRB", "AL"): ("crb", "Maceió-AL"),
    ("brasileirao:1973", "rsssf-a-1973", "A Rio Negro Clube", "AM"): ("rio_negro_am", "Manaus-AM"),
    ("brasileirao:1974", "rsssf-a-1974", "Atlético RIO NEGRO Clube", "AM"): ("rio_negro_am", "Manaus"),
    ("brasileirao:1973", "rsssf-a-1973", "Olaria AC", "GB"): ("olaria", "Rio de Janeiro-GB"),
    ("brasileirao:1974", "rsssf-a-1974", "OLARIA Atlético Clube", "GB"): ("olaria", "Rio de Janeiro"),
    ("brasileirao:1973", "rsssf-a-1973", "A Desportiva FVRD", "ES"): ("desportiva_es", "Cariacica-ES"),
    ("brasileirao:1974", "rsssf-a-1974", "Associação DESPORTIVA Ferroviária Vale do Rio Doce", "ES"): ("desportiva_es", "Cariacica"),
    ("brasileirao:1973", "rsssf-a-1973", "CEUB EC", "DF"): ("ceub", "Brasília-DF"),
    ("brasileirao:1974", "rsssf-a-1974", "CEUB Esporte Clube", "DF"): ("ceub", "Brasília"),
    ("brasileirao:1973", "rsssf-a-1973", "SE Tiradentes", "PI"): ("tiradentes_pi", "Teresina-PI"),
    ("brasileirao:1974", "rsssf-a-1974", "Sociedade Esportiva TIRADENTES", "PI"): ("tiradentes_pi", "Teresina"),
    ("brasileirao:1972", "rsssf-a-1972", "CS Sergipe", "SE"): ("sergipe", "Aracaju-SE"),
    ("brasileirao:1973", "rsssf-a-1973", "CS Sergipe", "SE"): ("sergipe", "Aracaju-SE"),
}
ADDED_PER_EDITION = {1971: 1, 1972: 5, 1973: 10, 1974: 8}


def extend_overlay(base):
    if (base["canonical_count"], base["base_null_count"], base["proposed_count"],
            base["remaining_unproposed_count"]) != (76, 50, 20, 30):
        raise ValueError("Cobertura de base divergente")
    rows, seen, added, used_in_edition = [], set(), Counter(), set()
    for original in base["rows"]:
        row = dict(original)
        key = (row["edition_id"], row["evidence_id"], row["source_name"], row["source_uf"])
        if key in EXACT_COORDINATES:
            candidate, source_location = EXACT_COORDINATES[key]
            year = row["year"]
            edition_candidate = (year, candidate)
            if (key in seen or edition_candidate in used_in_edition or row["approved"] is not False
                    or row["club_id"] is not None or row["club_id_candidate"] is not None
                    or row["source_location"] != source_location
                    or key[:2] != (f"brasileirao:{year}", f"rsssf-a-{year}")
                    or row.get("roster_listed", True) is not True
                    or (year == 1974 and key[3] == "GB" and row["source_jurisdiction"] != "Guanabara")):
                raise ValueError("Coordenada histórica incompatível, ocupada ou duplicada")
            row.update(club_id_candidate=candidate, identity_method="exact_roster_historical_proposal",
                       identity_evidence_url=IDENTITY_SOURCES[candidate])
            if key[3] == "GB":
                row["historical_jurisdiction_evidence_url"] = GUANABARA_SOURCE
            seen.add(key)
            added[year] += 1
            used_in_edition.add(edition_candidate)
        rows.append(row)
    canonical = [r for r in rows if r["club_id"] is not None]
    candidates = [r for r in rows if r["club_id_candidate"] is not None]
    proposal_ids = {r["club_id_candidate"] for r in candidates}
    if (seen != EXACT_COORDINATES.keys() or added != ADDED_PER_EDITION or len(rows) != 126
            or len(canonical) != 76 or len(candidates) != 44 or len(proposal_ids) != 19
            or proposal_ids & {r["club_id"] for r in canonical}
            or any(r["club_id"] is not None or r["approved"] is not False for r in candidates)):
        raise ValueError("Cobertura histórica ou segregação de propostas divergente")
    return {**base, "rows": rows, "proposed_count": 44, "proposed_distinct_ids": 19,
            "remaining_unproposed_count": 6, "historical_proposal_count": len(seen),
            "historical_proposed_distinct_ids": len(IDENTITY_SOURCES)}


def build_review(*, root=ROOT):
    return extend_overlay(base_review(root=root))


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
