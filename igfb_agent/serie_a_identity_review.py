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
CBF_AMERICA_2011 = "https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-a/2011/america-x-coritiba/756838"
CBF_AMERICA_2016 = "https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-a/2016/america-x-flamengo/808019?view=escalacao"
FPF_BARUERI = "https://futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=15175"
EDITION_ALIASES = {
    ("cbf_normalized_final_table", 2019, 13, "Atlético"): ("atletico_mg", None, CBF_2019),
    ("cbf_normalized_final_table", 2021, 9, "Atlético"): ("atletico_go", "Atlético Goianiense (GO)", CBF_2021),
    ("cbf_normalized_final_table", 2021, 8, "America"): ("america_mg", "América Futebol Clube (MG)", CBF_2021),
    ("archived_rsssf", 2011, 19, "América"): ("america_mg", "América Futebol Clube (MG)", CBF_AMERICA_2011),
    ("archived_rsssf", 2016, 20, "América"): ("america_mg", "América Futebol Clube (MG)", CBF_AMERICA_2016),
    ("archived_rsssf", 2009, 11, "Barueri"): ("gremio_barueri", "Grêmio Barueri (SP)", FPF_BARUERI),
    ("archived_rsssf", 2010, 20, "Grêmio Prudente"): ("gremio_barueri", "Grêmio Barueri (SP)", FPF_BARUERI),
}
NON_GLOBAL_NAMES = frozenset({
    "Atlético", "America", "América", "Barueri", "Grêmio Prudente",
})



# Reutiliza a forma do catálogo, mas vive exclusivamente no relatório candidato.
# Não importa esta camada em observatory.py, public_export.py ou decisões.
PROPOSED_IDENTITY_SOURCES = {
    "cbf-goias-go-identidade": "https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-b/2026/20028",
    "figueirense-identidade-2004": "https://figueirense.com.br/dorival-junior-do-figueirense-a-selecao/",
    "cbf-ponte-preta-identidade": "https://www.cbf.com.br/futebol-brasileiro/noticias/campeonato-brasileiro/sub-17/ponte-preta-completa-125-anos",
    "atletico-go-identidade": "https://www.atleticogoianiense.com.br/o-clube/historia.html",
    "cbf-chapecoense-identidade": "https://www.cbf.com.br/futebol-brasileiro/noticias/competicoes-campeonato-brasileiro-serie-b/a/chapecoense-celebra-52-anos-de-historia",
    "cbf-avai-identidade": "https://www.cbf.com.br/futebol-brasileiro/noticias/campeonato-brasileiro/serie-b/avai-celebra-seu-102-aniversario",
    "cbf-parana-identidade": "https://www.cbf.com.br/a-cbf/pelos-estados/informes-pelos-estados/a/parana-clube-celebra-35-anos-de-historia",
    "cbf-criciuma-identidade": "https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-c/2025/20019",
    "cbf-nautico-identidade": "https://www.cbf.com.br/a-cbf/noticias/informes/a/nautico-completa-124-anos-nesta-segunda-feira-7",
    "cbf-cuiaba-identidade": "https://www.cbf.com.br/futebol-brasileiro/noticias/detalhes/competicoes-campeonato-brasileiro-serie-a/cuiaba-comemora-23-anos-de-historia",
    "america-mg-oficial": "https://americafc.com.br/o-clube",
    "paysandu-oficial": "https://www.paysandu.com.br/clube/historia",
    "santa-cruz-oficial": "https://www.santacruzpe.com.br/o-santa/historia",
    "fpf-barueri-prudente": "https://futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=15175",
    "cbf-america-rn": "https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-a/2007/america-x-fluminense/755261?view=escalacao",
    "cbf-brasiliense": "https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-d/2026/62652",
    "cbf-csa-2019": "https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-a/2019/20045",
    "cbf-ipatinga-2008": "https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-a/2008/ipatinga-x-fluminense/755763",
    "cbf-joinville-2015": "https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-a/2015/joinville-x-corinthians/804064?view=escalacao",
    "fpf-santo-andre": "https://www.futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=15250",
}


def _proposed_club(club_id, name, official_name, state, city, source_id):
    return {"id": club_id, "name": name, "official_name": official_name,
            "abbreviation": None, "state": state, "city": city, "colors": [], "crest": None,
            "identity_source_ids": [source_id]}


PROPOSED_CATALOG_CLUBS = (
    _proposed_club("goias", "Goiás", None, "GO", None, "cbf-goias-go-identidade"),
    _proposed_club("figueirense", "Figueirense", None, "SC", None, "figueirense-identidade-2004"),
    _proposed_club("ponte_preta", "Ponte Preta", "Associação Atlética Ponte Preta", "SP", "Campinas", "cbf-ponte-preta-identidade"),
    _proposed_club("atletico_go", "Atlético Goianiense", "Atlético Clube Goianiense", "GO", "Goiânia", "atletico-go-identidade"),
    _proposed_club("chapecoense", "Chapecoense", None, "SC", "Chapecó", "cbf-chapecoense-identidade"),
    _proposed_club("avai", "Avaí", "Avaí Futebol Clube", "SC", "Florianópolis", "cbf-avai-identidade"),
    _proposed_club("parana", "Paraná", "Paraná Clube", "PR", "Curitiba", "cbf-parana-identidade"),
    _proposed_club("criciuma", "Criciúma", None, "SC", None, "cbf-criciuma-identidade"),
    _proposed_club("nautico", "Náutico", "Clube Náutico Capibaribe", "PE", "Recife", "cbf-nautico-identidade"),
    _proposed_club("cuiaba", "Cuiabá", "Cuiabá Esporte Clube", "MT", "Cuiabá", "cbf-cuiaba-identidade"),
    _proposed_club("america_mg", "América-MG", "América Futebol Clube", "MG", "Belo Horizonte", "america-mg-oficial"),
    _proposed_club("paysandu", "Paysandu", "Paysandu Sport Club", "PA", "Belém", "paysandu-oficial"),
    _proposed_club("santa_cruz", "Santa Cruz", "Santa Cruz Futebol Clube", "PE", "Recife", "santa-cruz-oficial"),
    _proposed_club("gremio_barueri", "Grêmio Barueri", None, "SP", "Barueri", "fpf-barueri-prudente"),
    _proposed_club("america_rn", "América-RN", None, "RN", "Natal", "cbf-america-rn"),
    _proposed_club("brasiliense", "Brasiliense", None, "DF", None, "cbf-brasiliense"),
    _proposed_club("csa", "CSA", None, "AL", "Maceió", "cbf-csa-2019"),
    _proposed_club("ipatinga", "Ipatinga", None, "MG", "Ipatinga", "cbf-ipatinga-2008"),
    _proposed_club("joinville", "Joinville", None, "SC", "Joinville", "cbf-joinville-2015"),
    _proposed_club("santo_andre", "Santo André", "Esporte Clube Santo André", "SP", "Santo André", "fpf-santo-andre"),
)
PROPOSED_ALIASES = {
    "goias": ("Goiás",),
    "figueirense": ("Figueirense",),
    "ponte_preta": ("Ponte Preta", "Ponte Preta/SP"),
    "atletico_go": ("Atlético-GO", "Atlético/GO"),
    "chapecoense": ("Chapecoense", "Chapecoense/SC"),
    "avai": ("Avaí", "Avaí/SC"),
    "parana": ("Paraná", "Paraná/PR"),
    "criciuma": ("Criciúma",),
    "nautico": ("Náutico",),
    "cuiaba": ("Cuiabá",),
    "america_mg": ("América/MG",),
    "paysandu": ("Paysandu",),
    "santa_cruz": ("Santa Cruz",),
    "gremio_barueri": (),
    "america_rn": ("América-RN",),
    "brasiliense": ("Brasiliense",),
    "csa": ("Csa",),
    "ipatinga": ("Ipatinga",),
    "joinville": ("Joinville",),
    "santo_andre": ("Santo André",),
}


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


CATALOG_REGISTERED_FROM_PROPOSAL = frozenset({
    "america_mg", "atletico_go", "avai", "chapecoense", "criciuma", "csa", "cuiaba", "goias", "parana", "ponte_preta",
})


# Clubes admitidos apenas para a consulta editorial não mudam os
# retratos documentais históricos de identidade ainda não homologada.
COPA_FINAL_CATALOG_ONLY = frozenset({"brasiliense", "santo_andre", "paulista_jundiai", "figueirense"})
# Estas fichas podem abrir na consulta moderna, mas não mudam os
# estados de identidade usados na validação de resultados históricos.
SERIE_A_EDITORIAL_ONLY = frozenset({
    "nautico", "paysandu", "santa_cruz", "america_rn", "gremio_barueri", "ipatinga", "joinville", "abc_rn", "ferroviaria_sp", "volta_redonda",
    "operario_pr", "sampaio_correa_ma", "londrina", "ferroviario_ce",
    "sao_bento_sorocaba", "vila_nova_go", "botafogo_sp", "oeste_sp", "confianca", "brasil_pelotas",
    "sao_jose_sp", "inter_limeira", "desportiva_es", "america_gb", "sobradinho_df", "uniao_rondonopolis", "primavera_mt", "santa_cruz_natal", "itabaiana_se", "rio_branco_es", "rio_branco_fc_es", "porto_vitoria_es", "botafogo_pb", "sousa_pb", "parnahyba_pi", "piaui_ec", "fluminense_pi", "atletico_piauiense", "maranhao_ac", "iape_ma", "dourados_ms", "ivinhema_ms", "bataguassu_ms", "independencia_ac", "humaita_ac", "galvez_ac", "santa_cruz_ac", "sao_francisco_ac", "trem_ap", "oratorio_ap", "santos_ap", "sao_jose_ap", "porto_velho_ro", "barcelona_ro", "guapore_ro", "rondoniense_ro", "gas_rr", "sao_raimundo_rr", "monte_roraima_rr", "bare_rr", "uniao_to", "tocantinopolis_to",
})
# Fichas admitidas por descensos de 2015 não homologam presenças anteriores.
LOWER_DESCENT_2015_CATALOG_ONLY = frozenset({"macae_efc", "mogi_mirim", "aguia_de_maraba", "icasa", "caxias"})
# Cadastro moderno de Moto Club não consolida as duas propostas históricas.
COPA_SEMIFINAL_CATALOG_ONLY = frozenset({"linhares_esporte_clube_es", "quinze_novembro_campo_bom"})
LOWER_DESCENT_B1994_CATALOG_ONLY = frozenset({"tiradentes_df"})
LOWER_DESCENT_B1995_CATALOG_ONLY = frozenset({"democrata_gv"})
LOWER_DESCENT_B1997_CATALOG_ONLY = frozenset({"central_pe","goiatuba_go"})
LOWER_DESCENT_B1998_CATALOG_ONLY = frozenset({"juventus_sp"})
LOWER_DESCENT_B2001_CATALOG_ONLY = frozenset({"nacional_am","tuna_luso","sergipe","serra_es"})
LOWER_DESCENT_B2002_CATALOG_ONLY = frozenset({"americano_campos","xv_piracicaba"})
LOWER_DESCENT_B2005_CATALOG_ONLY = frozenset({"anapolina_go_historico", "uniao_barbarense"})
LOWER_DESCENT_B2006_CATALOG_ONLY = frozenset({"sao_raimundo_am"})
LOWER_DESCENT_C2009_CATALOG_ONLY = frozenset({"mixto", "marcilio_dias_sc"})
LOWER_DESCENT_C2010_CATALOG_ONLY = frozenset({"alecrim", "sao_raimundo_pa"})
LOWER_DESCENT_C2011_CATALOG_ONLY = frozenset({"araguaina_to", "marilia_sp"})
LOWER_DESCENT_C2012_CATALOG_ONLY = frozenset({"guarany_sobral"})
LOWER_DESCENT_B2012_CATALOG_ONLY = frozenset({"crb"})
LOWER_DESCENT_C2013_CATALOG_ONLY = frozenset({"baraunas_rn","rio_branco_ac"})
LOWER_DESCENT_2013_2014_CATALOG_ONLY = frozenset({"crac","duque_de_caxias"})
LOWER_DESCENT_2016_2017_CATALOG_ONLY = frozenset({"river_pi","guaratingueta","moto_club","asa"})
HISTORICAL_OPERARIO_CATALOG_ONLY = frozenset({"operario_campo_grande"})
HISTORICAL_NEW_CARDS_CATALOG_ONLY = frozenset({"rio_negro_am","colorado_curitiba","uberlandia","fast_am","brasilia_ec","uberaba","fluminense_feira","goytacaz","comercial_ribeirao_preto","comercial_campo_grande",'tiradentes_pi','flamengo_pi','ceub','villa_nova_mg','dom_bosco','sao_paulo_rio_grande','pinheiros_curitiba','gremio_maringa','novo_hamburgo','caldense','itumbiara','goiania','francana','xv_jau','internacional_santa_maria','galicia','leonico','potiguar_mossoro','olaria','campo_grande_rj','operario_varzea_grande','noroeste_bauru','auto_esporte_pi','guara_df','taguatinga_df','itabuna_ec','corumbaense_historico'})
CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW = (
    CATALOG_REGISTERED_FROM_PROPOSAL | {"remo"} | COPA_FINAL_CATALOG_ONLY | SERIE_A_EDITORIAL_ONLY | LOWER_DESCENT_2015_CATALOG_ONLY | LOWER_DESCENT_2016_2017_CATALOG_ONLY | LOWER_DESCENT_2013_2014_CATALOG_ONLY | LOWER_DESCENT_C2013_CATALOG_ONLY | LOWER_DESCENT_B2012_CATALOG_ONLY | LOWER_DESCENT_C2012_CATALOG_ONLY | LOWER_DESCENT_C2011_CATALOG_ONLY | LOWER_DESCENT_C2010_CATALOG_ONLY | LOWER_DESCENT_C2009_CATALOG_ONLY | LOWER_DESCENT_B2006_CATALOG_ONLY | LOWER_DESCENT_B1994_CATALOG_ONLY | LOWER_DESCENT_B1995_CATALOG_ONLY | LOWER_DESCENT_B1997_CATALOG_ONLY | LOWER_DESCENT_B1998_CATALOG_ONLY | LOWER_DESCENT_B2001_CATALOG_ONLY | LOWER_DESCENT_B2002_CATALOG_ONLY | LOWER_DESCENT_B2005_CATALOG_ONLY | COPA_SEMIFINAL_CATALOG_ONLY | HISTORICAL_OPERARIO_CATALOG_ONLY | HISTORICAL_NEW_CARDS_CATALOG_ONLY
)

def resolve_rows(tables, club_ids):
    """Emite estados candidatos sem gravar no catálogo nem recalcular resultados."""
    # Fichas de consulta não são decisões sobre ocorrências esportivas.
    club_ids = set(club_ids) - COPA_FINAL_CATALOG_ONLY - SERIE_A_EDITORIAL_ONLY - LOWER_DESCENT_2015_CATALOG_ONLY - LOWER_DESCENT_2016_2017_CATALOG_ONLY - LOWER_DESCENT_2013_2014_CATALOG_ONLY - LOWER_DESCENT_C2013_CATALOG_ONLY - LOWER_DESCENT_B2012_CATALOG_ONLY - LOWER_DESCENT_C2012_CATALOG_ONLY - LOWER_DESCENT_C2011_CATALOG_ONLY - LOWER_DESCENT_C2010_CATALOG_ONLY - LOWER_DESCENT_C2009_CATALOG_ONLY - LOWER_DESCENT_B2006_CATALOG_ONLY - LOWER_DESCENT_B1994_CATALOG_ONLY - LOWER_DESCENT_B1995_CATALOG_ONLY - LOWER_DESCENT_B1997_CATALOG_ONLY - LOWER_DESCENT_B1998_CATALOG_ONLY - LOWER_DESCENT_B2001_CATALOG_ONLY - LOWER_DESCENT_B2002_CATALOG_ONLY - LOWER_DESCENT_B2005_CATALOG_ONLY - COPA_SEMIFINAL_CATALOG_ONLY - HISTORICAL_OPERARIO_CATALOG_ONLY - HISTORICAL_NEW_CARDS_CATALOG_ONLY
    index = _alias_index(club_ids, CATALOG_ALIASES)
    proposals = {c["id"]: c for c in PROPOSED_CATALOG_CLUBS}
    proposal_ids = set(proposals)
    if (len(proposals) != len(PROPOSED_CATALOG_CLUBS) or (proposal_ids & club_ids) - CATALOG_REGISTERED_FROM_PROPOSAL
            or set(PROPOSED_ALIASES) != proposal_ids):
        raise ValueError("IDs propostos repetidos, desconhecidos ou já no catálogo")
    if any(c["crest"] is not None or not c["identity_source_ids"]
           or not set(c["identity_source_ids"]) <= set(PROPOSED_IDENTITY_SOURCES) for c in proposals.values()):
        raise ValueError("Proposta sem fonte de identidade ou com escudo indevido")
    scoped_ids = {v[0] for v in EDITION_ALIASES.values()}
    if any(not names and cid not in scoped_ids for cid, names in PROPOSED_ALIASES.items()):
        raise ValueError("Proposta sem alias global nem ocorrência de edição documentada")
    proposal_index = _alias_index(proposal_ids, PROPOSED_ALIASES)
    if set(index) & set(proposal_index):
        raise ValueError("Alias de proposta coincide com catálogo existente")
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
                state = ("catalog_candidate" if club_id in club_ids else "proposed_identity_candidate"
                         if club_id in proposal_ids else "known_identity_missing_from_catalog")
            else:
                club_id = index.get(name) or proposal_index.get(name)
                state = ("catalog_candidate" if club_id in club_ids else "proposed_identity_candidate"
                         if club_id in proposal_ids else "needs_identity_evidence"
                         if name in NON_GLOBAL_NAMES else "no_catalog_alias")
                if club_id in proposal_ids:
                    evidence_url = PROPOSED_IDENTITY_SOURCES[proposals[club_id]["identity_source_ids"][0]]
            if club_id:
                if club_id not in club_ids | proposal_ids or club_id in ids_in_edition:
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
    proven = {c["id"]: c for c in PROPOSED_CATALOG_CLUBS}
    registered = {c["id"]: c for c in catalog["clubs"] if c["id"] in CATALOG_REGISTERED_FROM_PROPOSAL}
    sources = {r["id"]: r for r in catalog["sources"]}
    if (registered.keys() != CATALOG_REGISTERED_FROM_PROPOSAL
            or any(c["state"] != proven[cid]["state"] or not c["identity_source_ids"]
                   or any(s not in sources for s in c["identity_source_ids"])
                   or not any(sources[s].get("publisher") == "CBF"
                              for s in c["identity_source_ids"]) for cid, c in registered.items())):
        raise ValueError("Cadastro de identidade sem a UF ou fonte CBF esperada")
    if len(set(catalog_ids)) != len(catalog_ids):
        raise ValueError("Catálogo tem IDs repetidos")
    standings = build_review(root)
    rows = resolve_rows(standings["tables"], set(catalog_ids))
    return {
        "schema_version": 1, "scope": standings["scope"],
        "rows": rows, "total_rows": len(rows),
        "status_counts": dict(Counter(r["status"] for r in rows)),
        "distinct_catalog_candidates": len({r["club_id_candidate"] for r in rows if r["status"] == "catalog_candidate"}),
        "proposed_catalog_clubs": tuple(c for c in PROPOSED_CATALOG_CLUBS if c["id"] not in catalog_ids),
        "catalog_registered_from_proposals": sorted(registered),
        "proposed_identity_sources": PROPOSED_IDENTITY_SOURCES,
        "mapped_candidates": sum(r["club_id_candidate"] is not None for r in rows),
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
