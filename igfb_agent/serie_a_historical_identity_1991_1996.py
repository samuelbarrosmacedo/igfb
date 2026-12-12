"""A pesquisa de identidade não cria IDs de catálogo nem resultados."""
from collections import Counter
import json
from pathlib import Path

from .candidates import ROOT
from .serie_a_identity_review import CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW
from .serie_a_historical_identity_1979_1986 import SOURCES as EARLY_SOURCES
from .serie_a_historical_identity_1988_1990 import SOURCES as LATE_SOURCES
from .serie_a_participation_1991_1992 import build_review as review_91_92
from .serie_a_participation_1993 import build_review as review_93
from .serie_a_participation_1994 import build_review as review_94
from .serie_a_participation_1995_1996 import build_review as review_95_96

SOURCES = {
    **{slug: EARLY_SOURCES[slug] for slug in ("goias", "nautico", "paysandu", "remo", "santa_cruz", "desportiva_es")},
    "criciuma": LATE_SOURCES["criciuma"],
    "america_mg": "https://www.americafc.com.br/o-clube",
    "parana": "https://paranaclube.com.br/docs/estatuto2016.pdf#page=4",
    "uniao_sao_joao": "https://futebolpaulista.com.br/Repositorio/Noticia/18802/18802_254202219162_3.pdf#page=30",
}
EXPECTED = {
    1991: {"goias", "nautico"},
    1992: {"goias", "nautico", "paysandu"},
    1993: {"america_mg", "criciuma", "goias", "nautico", "parana", "paysandu", "remo", "santa_cruz", "uniao_sao_joao",
           "desportiva_es"},
    1994: {"criciuma", "nautico", "parana", "paysandu", "remo", "uniao_sao_joao"},
    1995: {"parana", "paysandu", "goias", "criciuma", "uniao_sao_joao"},
    1996: {"criciuma", "goias", "parana"},
}

DESPORTIVA_1993 = ("Associação DESPORTIVA Ferroviária (Vitória-ES)", "Desportiva", "ES")
DESPORTIVA_FIXTURE_1993 = "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1993/09/DIARIO_DA_MANHA_1993_09_03.pdf#page=16"
GROUP_CONTEXT_1995 = "https://hemeroteca.ciasc.sc.gov.br/correiodopovo/1995/CDP19953992.pdf#page=13"
PLAYED_CONTEXT_1995 = "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1995/11/DIARIO_DA_MANHA_1995_11_20.pdf#page=15"
# A fonte de 1995 não tem roster nominal. Fixar simultaneamente os rótulos
# de tabela/jogo, grupo, mandante, visitante e data do jogo de testemunho.
BY_TABLE_1995 = {
    "Paraná": ("parana", "A", "Paraná", "Grêmio", "Aug 20"),
    "Paysandu": ("paysandu", "A", "Botafogo", "Paysandu", "Aug 23"),
    "Goiás": ("goias", "B", "Santos", "Goiás", "Aug 19"),
    "Criciúma": ("criciuma", "B", "Fluminense", "Criciúma", "Aug 20"),
    "União São João": ("uniao_sao_joao", "B", "União São João", "Fluminense", "Aug 27"),
}
# Nome literal impresso no roster, rótulo documental e UF; não gerar cidade nem equivalências.
LITERALS = {
    ("Esporte Clube GOIÁS (Goiânia-GO)", "Goiás", "GO"): "goias",
    ("GOIÁS Esporte Clube (Goiânia-GO)", "Goiás", "GO"): "goias",
    ("Goiás EC (Goiânia-GO)", "Goiás", "GO"): "goias",
    ("Clube NÁUTICO Capibaribe (Recife-PE)", "Náutico", "PE"): "nautico",
    ("PAYSANDU Sport Club (Belém-PA)", "Paysandu", "PA"): "paysandu",
    ("AMÉRICA Futebol Clube (Belo Horizonte-MG)", "América-MG", "MG"): "america_mg",
    ("Clube do REMO (Belém-PA)", "Remo", "PA"): "remo",
    ("SANTA CRUZ Futebol Clube (Recife-PE)", "Santa Cruz", "PE"): "santa_cruz",
    ("PARANÁ Clube (Curitiba-PR)", "Paraná", "PR"): "parana",
    ("Paraná Clube (Curitiba-PR)", "Paraná", "PR"): "parana",
    ("CRICIÚMA Esporte Clube (Criciúma-SC)", "Criciúma", "SC"): "criciuma",
    ("CRICIÚMA Esporte Clube (SC)", "Criciúma", "SC"): "criciuma",
    ("Criciúma EC (SC)", "Criciúma", "SC"): "criciuma",
    ("UNIÃO SÃO JOÃO Esporte Clube (Araras-SP)", "União São João", "SP"): "uniao_sao_joao",
}


def build_overlay(reports, archives, catalog):
    years, rows, proposals = set(), [], []
    for report in reports:
        year = report["year"]
        if (year in years or year not in EXPECTED or report["edition_id"] != f"brasileirao:{year}"
                or report["evidence_id"] != f"rsssf-a-{year}" or report["archived_sha256"] != archives.get(year)
                or report["approved_results"] != 0 or report["ranking_authorized"] is not False):
            raise ValueError("Escopo anual, arquivo ou autorização divergente")
        years.add(year)
        mapped, found = set(), set()
        for row in report["participants"]:
            if row["approved"] is not False:
                raise ValueError("Registro-base aprovado")
            label = row.get("source_table_name") or row["match_name"]
            literal = (row.get("source_roster"), label, row.get("source_uf"))
            cid, slug = row["club_id"], LITERALS.get(literal)
            anchors = {}
            if year == 1993 and literal == DESPORTIVA_1993:
                witness = row["played_witness"]
                if (row.get("source_city"), row.get("source_group"), row.get("match_name"),
                        witness.get("source_date"), witness.get("home"), witness.get("away")) != (
                            "Vitória", "D", "Desportiva", "Sep 4", "Desportiva", "Coritiba"):
                    raise ValueError("Coordenada da Desportiva em 1993 divergente")
                slug = "desportiva_es"
                anchors = {"identity_fixture_url": DESPORTIVA_FIXTURE_1993,
                           "source_city": "Vitória", "source_group": "D"}
            if year == 1995 and label in BY_TABLE_1995:
                slug, group, home, away, date = BY_TABLE_1995[label]
                witness = row["played_witness"]
                if (literal[0], literal[2], row.get("source_city"), row.get("raw_roster_present"),
                        row.get("source_group"), row.get("match_name"),
                        witness.get("fixture_home_name"), witness.get("fixture_away_name"),
                        witness.get("source_date")) != (None, None, None, False, group, label, home, away, date):
                    raise ValueError("Coordenação de tabela, roster ou partida de 1995 divergente")
                anchors = {"identity_fixture_url": PLAYED_CONTEXT_1995,
                           "identity_context_url": GROUP_CONTEXT_1995,
                           "source_city": None, "source_group": group, "raw_roster_present": False}
            if cid is not None:
                if cid not in catalog or cid in mapped or slug:
                    raise ValueError("ID canônico alterado ou sobreposto")
                mapped.add(cid)
            proposed = f"historical:{slug}" if slug is not None else None
            rows.append({"year": year, "club_id": cid, "club_id_candidate": proposed, "approved": False})
            if proposed:
                if slug in found or slug in catalog or proposed in catalog:
                    raise ValueError("Proposta duplicada ou em catálogo")
                found.add(slug)
                proposals.append({**rows[-1], "edition_id": report["edition_id"],
                                  "archived_sha256": report["archived_sha256"], "evidence_id": report["evidence_id"],
                                  "source_roster": literal[0], "source_label": literal[1], "source_uf": literal[2],
                                  "identity_source_url": SOURCES[slug], **anchors})
        if found != EXPECTED[year] or len(mapped) != report["mapped_count"]:
            raise ValueError("Coordenadas ou cobertura de identidade divergentes")
    if years != EXPECTED.keys():
        raise ValueError("Conjunto de edições incompleto")
    return {"schema_version": 1, "scope": "candidate_identity_only", "rows": rows, "proposals": proposals,
            "proposed_count": len(proposals), "coverage": dict(Counter(x["club_id_candidate"] for x in proposals)),
            "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    inv = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    archives = {x["year"]: x["sha256"] for x in inv["evidence"]
                if x["year"] in EXPECTED and x["evidence_id"] == f"rsssf-a-{x['year']}"}
    reports = [review_91_92(y, root=root) for y in (1991, 1992)]
    reports += [review_93(root=root), review_94(root=root),
                review_95_96(1995, root=root), review_95_96(1996, root=root)]
    return build_overlay(reports, archives, {c["id"] for c in catalog["clubs"]} - CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW)


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
