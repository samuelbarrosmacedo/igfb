"""Final positions, not eligibility; 2016 on-field and W.O. figures stay separate."""
from pathlib import Path

from .serie_a_documentary_crosscheck import FIELDS
from .serie_a_identity_review import build_identity_review
from .serie_a_standings_review import ROOT, build_review

# Transcribed place, points, matches, W/D/L, goals for/against from the linked tables.
EVIDENCE = {
    2015: (
        "Federação Goiana de Futebol", "https://www.fgf.esp.br/pt/noticias/view.php?q=17211",
        (("Grêmio", "gremio", (3, 68, 38, 20, 8, 10, 52, 32)),
         ("São Paulo", "sao_paulo", (4, 62, 38, 18, 8, 12, 53, 47))),
    ),
    2016: (
        "Federação Goiana de Futebol", "https://www.fgf.esp.br/pt/noticias/view.php?q=17985",
        (("Flamengo", "flamengo", (3, 71, 38, 20, 11, 7, 52, 35)),
         ("Atlético/MG", "atletico_mg", (4, 62, 38, 17, 11, 10, 61, 53))),
    ),
    2017: (
        "UOL", "https://www.uol.com.br/esporte/futebol/campeonatos/brasileirao/2017/jogos/",
        (("Santos/SP", "santos", (3, 63, 38, 17, 12, 9, 42, 32)),
         ("Grêmio/RS", "gremio", (4, 62, 38, 18, 8, 12, 55, 36))),
    ),
}
SUPPORT = {
    2016: ("Registro contemporâneo do W.O. duplo",
           "https://www.uol.com.br/esporte/futebol/campeonatos/brasileiro/serie-a/ultimas-noticias/2016/12/11/chapecoense-x-atletico-mg.amp.htm"),
    2017: ("Santos FC confirma 3º lugar", "https://www.santosfc.com.br/na-vila-belmiro-santos-fc-se-despede-do-campeonato-brasileiro-com-empate-contra-avai/"),
}
RSSSF_2016_ATLETICO_PLAYED = (4, 62, 37, 17, 11, 9, 61, 50)


def _check_facts(year, club_id, recorded, corroborated):
    if (year, club_id) == (2016, "atletico_mg"):
        if (recorded, corroborated) != (RSSSF_2016_ATLETICO_PLAYED, EVIDENCE[2016][2][1][2]):
            raise ValueError("Divergência não documentada na linha do Atlético-MG de 2016")
        return {"rsssf_played": dict(zip(FIELDS, recorded)),
                "fgf_administrative": dict(zip(FIELDS, corroborated))}
    if recorded != corroborated:
        raise ValueError("Colocação ou números sem corroboração")
    return None


def build_placement_review(root=ROOT):
    return review_archived_tables(EVIDENCE, SUPPORT, root=root)


def review_archived_tables(evidence, support, *, root=ROOT):
    """Validate a finite batch against the pinned RSSSF final tables and club IDs."""
    root = Path(root)
    tables = {t["year"]: t for t in build_review(root)["tables"] if t["year"] in evidence}
    identities = {(r["year"], r["position"]): r for r in build_identity_review(root)["rows"]
                  if r["year"] in evidence and r["position"] in (3, 4)}
    if len(identities) != 2 * len(evidence) or set(tables) != set(evidence):
        raise ValueError("Cobertura incompleta para o lote de colocações")
    editions = []
    for year, (publisher, url, expected) in evidence.items():
        table = tables[year]
        if (table["edition_id"], table["source_kind"], table["approved"]) != (
                f"brasileirao:{year}", "archived_rsssf", False):
            raise ValueError("Procedência da tabela final divergente")
        facts = []
        for row, (name, club_id, other) in zip(table["rows"][2:4], expected, strict=True):
            position = other[0]
            identity = identities[year, position]
            if (row["source_club"], identity["source_club"], identity["club_id_candidate"],
                    identity["status"], identity["approved"]) != (name, name, club_id, "catalog_candidate", False):
                raise ValueError("Identidade não confirmada")
            facts.append(_check_facts(year, club_id, tuple(row[f] for f in FIELDS), other))
        editions.append({"year": year, "edition_id": table["edition_id"],
                         "third_club_id": expected[0][1], "fourth_club_id": expected[1][1],
                         "source_label": publisher, "source_url": url, "context": support.get(year),
                         "rsssf_url": table["source_url"], "rsssf_original_sha256": table["sha256"],
                         "administrative_difference": next((value for value in facts if value), None)})
    return {"editions": editions, "positions_documented": 2 * len(editions),
            "approved_results": 0, "ranking_authorized": False}
