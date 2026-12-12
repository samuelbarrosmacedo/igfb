"""Propostas conservadoras de continuidade de identidade; sem efeitos públicos."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from zipfile import ZipFile

from .serie_a_historical_identity_completion import build_review as prior_review
from .serie_a_historical_identity_completion import MATO_GROSSO_DIVISION
from .serie_a_historical_identity_extension import IDENTITY_SOURCES as EARLY_SOURCES
from .serie_a_participation_1971_1972 import DATE, GAME, _archive_lines
from .serie_a_participation_1975_1976 import ROOT, build_review as participation_review
from .serie_a_standings_review import ARCHIVE


# A expansão exige chave completa e atestação institucional. Não há aliases
# por similaridade; grafias alternativas são literais de cada roster.
ANCHOR_URLS = {
    "america_gb": EARLY_SOURCES["america_gb"],
    "america_rn": "https://www.cbf.com.br/a-cbf/noticias/detalhes/arbitragem/cbf-parabeniza-fnf-pelos-107-anos-de-fundacao",
    "paysandu": "https://www.paysandu.com.br/pdf/estatuto_paysandu_2016_ok.pdf#page=4",
    "csa": "https://www.futeboldealagoas.net/novo/clube/csa",
    "goias": "https://antigo.goiasec.com.br/acervo/goias-completa-mil-jogos-na-serie-a-do-campeonato-brasileiro/",
    "figueirense": "https://figueirense.com.br/wp-content/uploads/2025/07/GUIA-DO-JOGO-FFC-x-ANA.pdf#page=3",
    "ponte_preta": "https://pontepreta.com.br/nossa-historia/",
    "botafogo_sp": "https://www.cbf.com.br/futebol-brasileiro/noticias/detalhes/competicoes-campeonato-brasileiro-serie-b/botafogo-sp-completa-106-anos-de-historia",
    "desportiva_es": EARLY_SOURCES["desportiva_es"],
}
ANCHORS = {
    ("América FC", "Rio de Janeiro-RJ", "RJ", "América-RJ"): "america_gb",
    ("América", "Rio de Janeiro-RJ", "RJ", "América-RJ"): "america_gb",
    ("América FC", "Natal-RN", "RN", "América-RN"): "america_rn",
    ("Paysandu SC", "Belém-PA", "PA", "Paysandu"): "paysandu",
    ("Centro Sportivo Alagoano - CSA", "Maceió-AL", "AL", "CSA"): "csa",
    ("Goiás EC", "Goiânia-GO", "GO", "Goiás"): "goias",
    ("Figueirense FC", "Florianópolis-SC", "SC", "Figueirense"): "figueirense",
    ("AA Ponte Preta", "Campinas-SP", "SP", "Ponte Preta"): "ponte_preta",
    ("Botafogo FC", "Ribeirão Preto-SP", "SP", "Botafogo-SP"): "botafogo_sp",
    ("A Desportiva FVRD", "Cariacica-ES", "ES", "Desportiva"): "desportiva_es",
    ("A Desportiva Ferroviária", "Cariacica-ES", "ES", "Desportiva"): "desportiva_es",
    ("Associação Desportiva FVRD", "Cariacica-ES", "ES", "Desportiva"): "desportiva_es",
}


_AVAI = "https://avai.com.br/avai-se-prepara-para-a-11a-participacao-na-primeira-divisao-nacional/"
_CAXIAS = "https://sercaxias.com.br/o-clube/nossa-historia/"
_MT = "https://www.apmt.mt.gov.br/en/w/onde-a-arena-vai-mal-mais-um-time-no-nacional-onde-vai-bem-um-time-tamb%C3%A9m"
_BANGU = "https://siurblab.rio.rj.gov.br/armazenzinho/pages/reguaTempo/"

# A ocorrência vem do roster. A URL sustenta a identidade, não substitui o roster
# nem determina a divisão. Um PR literal não é reescrito como Londrina-PR.
_YEAR_ANCHORS = {
    **{(y, "Volta Redonda FC", "RJ", "RJ", "Volta Redonda"): (
        "volta_redonda", "https://voltaco.com.br/clube/nossa-historia") for y in (1976, 1977)},
    (1977, "Clube de Regatas Brasil - CRB", "Maceió-AL", "AL", "CRB"): (
        "crb", "https://www.saopaulofc.net/campeao-brasileiro-de-1977/"),
    (1978, "Clube de Regatas Brasil - CRB", "Maceió-AL", "AL", "CRB"): (
        "crb", "https://www.cbf.com.br/futebol-brasileiro/noticias/detalhes/competicoes-campeonato-brasileiro-serie-b/crb-celebra-112-anos-de-fundacao"),
    (1978, "Volta Redonda FC", "Volta Redonda-RJ", "RJ", "Volta Redonda"): (
        "volta_redonda", "https://voltaco.com.br/clube/nossa-historia"),
    (1978, "AD Confiança", "Aracaju-SE", "SE", "Confiança"): (
        "confianca", "https://fsf-se.com.br/times/confianca/"),
    (1978, "EC Comercial", "Campo Grande-MT", "MT", "Comercial-MT"): (
        "comercial_campo_grande", "https://www.setesc.ms.gov.br/governo-do-estado-reafirma-compromisso-com-clubes-e-lanca-o-estadual-de-futebol-2023/"),
    (1978, "Comercial FC", "Ribeirão Preto-SP", "SP", "Comercial-SP"): (
        "comercial_ribeirao_preto", "https://futebolpaulista.com.br/Repositorio/Noticia/29216/2949_1.pdf#page=1"),
    (1978, "Joinville EC", "Joinville-SC", "SC", "Joinville"): (
        "joinville", "https://jec.com.br/o-clube/"),
    **{(y, "Avaí FC", "Florianópolis-SC", "SC", "Avaí"): ("avai", _AVAI) for y in (1976, 1977)},
    **{(y, "SER Caxias", "Caxias do Sul-RS", "RS", "Caxias"): ("caxias", _CAXIAS)
       for y in (1976, 1977, 1978)},
    **{(y, "Mixto EC", "Cuiabá-MT", "MT", "Mixto"): ("mixto", _MT) for y in (1976, 1978)},
    **{(y, "CE Dom Bosco", "Cuiabá-MT", "MT", "Dom Bosco"): ("dom_bosco", _MT) for y in (1977, 1978)},
    (1976, "Londrina EC", "PR", "PR", "Londrina"): (
        "londrina", "https://www.londrinaesporteclube.com.br/noticia/2021/9/1/flashback-alviceleste--londrina-x-coritiba---serie-b"),
    (1977, "Londrina EC", "PR", "PR", "Londrina"): (
        "londrina", "https://www.londrinaesporteclube.com.br/noticia/2021/11/27/flashback-alviceleste--londrina-x-vasco-da-gama"),
    (1978, "Londrina EC", "Londrina-PR", "PR", "Londrina"): (
        "londrina", "https://www.londrinaesporteclube.com.br/noticia/2022/2/8/memoria-alviceleste--londrina-x-coritiba"),
    (1978, "Bangu AC", "Rio de Janeiro-RJ", "RJ", "Bangu"): ("bangu", _BANGU),
    (1978, "A Chapecoense de Futebol", "Chapecó-SC", "SC", "Chapecoense"): (
        "chapecoense", "https://chapecoense.com/nossa-historia/"),
    (1978, "Uberaba SC", "Uberaba-MG", "MG", "Uberaba"): (
        "uberaba", "https://esumula.fmf.com.br/Estadios/Foto_Laudo_56.pdf#page=2"),
    (1978, "Uberlândia EC", "Uberlândia-MG", "MG", "Uberlândia"): (
        "uberlandia", "https://www.uberlandia.mg.gov.br/2022/11/01/futel-mantem-importantes-parcerias-com-o-uberlandia-esporte-clube/"),
    (1978, "AA Anapolina", "Anápolis-GO", "GO", "Anapolina"): (
        "anapolina", "https://www.fgf.esp.br/pt/clubes/view.php?q=323"),
    (1978, "EC Noroeste", "Bauru-SP", "SP", "Noroeste"): (
        "noroeste_bauru", "https://www2.bauru.sp.gov.br/arquivos/sist_diariooficial/2018/05/do_20180524_2975.pdf#page=3"),
    (1978, "Goytacaz FC", "Campos-RJ", "RJ", "Goytacaz"): (
        "goytacaz", "https://campos.rj.gov.br/app/assets/diario-oficial/link/6488#page=2"),
}


def apply_institutional_anchor(row, coordinate):
    candidate, url = _YEAR_ANCHORS.get((row["year"], *coordinate), (None, None))
    if candidate is None:
        candidate = ANCHORS.get(coordinate)
        url = ANCHOR_URLS.get(candidate)
    if not candidate:
        return False
    if row["club_id_candidate"] not in (None, candidate):
        raise ValueError("Precedente e âncora institucional conflitantes")
    if row["club_id_candidate"] is not None:
        return False
    row.update(club_id_candidate=candidate, identity_method="exact_roster_place_uf_and_institutional_anchor",
               identity_anchor_url=url)
    return True


def _coordinates(row, label):
    return (row["source_name"], row["source_location"], row["source_uf"], label)


def _overlay(previous, report):
    if (previous["proposed_count"], previous["approved_results"], previous["ranking_authorized"],
            report["participation_candidates"], report["approved_results"], report["ranking_authorized"]
            ) != (50, 0, False, 96, 0, False):
        raise ValueError("Bases históricas divergentes")
    references = defaultdict(list)
    for row in previous["rows"]:
        label = row.get("match_name") or row.get("game_label")
        if row["club_id_candidate"] and row["club_id"] is None and row["approved"] is False and label:
            references[_coordinates(row, label)].append(row)
    rows, counts = [], Counter()
    for edition in report["editions"]:
        for original in edition["participants"]:
            if original["approved"] is not False:
                raise ValueError("Participação não candidata")
            row = {**original, **{k: edition[k] for k in
                                 ("year", "edition_id", "evidence_id", "source_url", "archived_sha256")},
                   "club_id_candidate": None, "identity_method": None, "identity_precedents": [], "identity_anchor_url": None}
            label = row["game_label"]
            if row["club_id"] is None and label == row["source_table_name"]:
                hits = references.get(_coordinates(row, label), [])
                ids = {h["club_id_candidate"] for h in hits}
                if len(ids) > 1:
                    raise ValueError("Identidades propostas conflitantes")
                if hits:
                    row["club_id_candidate"] = next(iter(ids))
                    row["identity_method"] = "exact_roster_place_uf_and_match_label_continuity"
                    row["identity_precedents"] = [{k: h[k] for k in
                                                   ("edition_id", "evidence_id", "archived_sha256",
                                                    "identity_evidence_url")} for h in hits]
                    if any(not h["identity_evidence_url"] for h in row["identity_precedents"]):
                        raise ValueError("Precedente sem fonte de identidade")
                    counts[row["year"]] += 1
                if apply_institutional_anchor(row, _coordinates(row, label)):
                    counts[row["year"]] += 1
            rows.append(row)
    canonical = {r["club_id"] for r in rows if r["club_id"] is not None}
    proposals = [r for r in rows if r["club_id_candidate"] is not None]
    if (len(rows) != 96 or sum(row["club_id"] is not None for row in rows) != 42
            or counts != {1975: 12, 1976: 19} or canonical & {r["club_id_candidate"] for r in proposals}
            or len({(r["edition_id"], r["club_id_candidate"]) for r in proposals}) != len(proposals)):
        raise ValueError("Cobertura ou segregação divergente")
    return {"schema_version": 1, "scope": "historical_identity_overlay_1975_1976",
            "rows": rows, "canonical_count": 42, "base_null_count": 54,
            "proposed_count": len(proposals), "remaining_unproposed_count": 54 - len(proposals),
            "proposed_by_year": dict(counts), "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    prior = _overlay(prior_review(root=root), participation_review(root=root))
    with ZipFile(root / ARCHIVE) as bundle:
        resolved_1976 = _with_1976_evidence(prior, bundle.read("br1976.bin"))
        return _with_1975_evidence(resolved_1976, bundle.read("br1975.bin"))


_ARCHIVE_1976_HASH = "9f3a2f6f7f344fdbd3ba38feb9044272e8dc1f469695371df2954fab8d610e3e"
_OPENING_PAPER = "https://hemeroteca-pdf.bn.gov.br/098086/per098086_1976_07465.pdf#page=7"
_OPENING_SHA = "c8bd49f00836bcbdd1b7a68b36ff8c709e829eff3fc4e1b56178b053092138b4"
_SECOND_PAPER = "https://hemeroteca-pdf.bn.gov.br/098086/per098086_1976_07466.pdf#page=7"
_SECOND_SHA = "3904e5adc1597df00a32365e1dfaf3187af0e34bbf2ce89a8f77f88ae8c59fe4"
_MATCHES_1976 = {
    **{
        fixture[0]: (group, "Aug 29", fixture, _OPENING_PAPER, _OPENING_SHA,
                     "contemporary_fixture_city" if fixture[0] == "Remo" else "contemporary_fixture_listing")
        for group, fixture in (
            ("B", ("Confiança", "2", "1", "Portuguesa")),
            ("C", ("Rio Negro", "0", "3", "Guarani")),
            ("C", ("Remo", "2", "0", "Ceará")),
            ("E", ("Fluminense-BA", "0", "0", "CSA")),
            ("E", ("Treze", "0", "2", "CRB")),
            ("E", ("Botafogo-PB", "1", "0", "Vitória")),
            ("F", ("Sampaio Corrêa", "0", "0", "Flamengo-PI")),
        )
    },
    "Rio Branco": ("A", "Sep 1", ("Rio Branco", "1", "4", "Grêmio"),
                   _SECOND_PAPER, _SECOND_SHA, "contemporary_fixture_listing"),
    "Uberaba": ("B", "Sep 1", ("Uberaba", "0", "0", "Atlético-PR"),
                _SECOND_PAPER, _SECOND_SHA, "contemporary_fixture_listing"),
    "Americano": ("D", "Sep 5", ("Americano", "3", "2", "Mixto"),
                  _SECOND_PAPER, _SECOND_SHA, "contemporary_fixture_city"),
    "Operário": ("D", "Sep 16", ("Operário", "5", "3", "Goiânia"),
                 "https://hemeroteca-pdf.bn.gov.br/098086/per098086_1976_07479.pdf#page=9",
                 "4a0187faa37dff6f74180f224a6574665b87f106b8413cc640b46bcd64563d95",
                 "contemporary_result"),
}
_FIXTURE_HOME = {"Goiânia": "Operário", "CRB": "Treze", "Flamengo-PI": "Sampaio Corrêa"}
_ROWS_1976 = {
    "Remo": ("Clube do Remo", "Belém-SP", "SP", "Remo", "C", "remo",
             "https://clubedoremo.com.br/contato"),
    "Operário": ("Operário FC", "Campo Grande-MT", "MT", "Operário/CG-MT", "D", "operario_campo_grande",
                 "https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-d/2026/20041"),
    "Goiânia": ("Goiânia EC", "GO", "GO", "Goiânia", "D", "goiania",
                "https://www.fgf.esp.br/media/downloads/374345.pdf#page=1"),
    "Rio Branco": ("Rio Branco AC", "Cariacica-ES", "ES", "Rio Branco-ES", "A", "rio_branco_es",
                   "https://site.riobrancoes.com.br/historia/"),
    "Confiança": ("AD Confiança", "Aracaju-SE", "SE", "Confiança", "B", "confianca",
                  "https://fsf-se.com.br/clubes/confianca/"),
    "Uberaba": ("Uberaba SC", "MG", "MG", "Uberaba", "B", "uberaba",
                "https://www.uberaba.mg.gov.br/portal/acervo/administracao/arquivos/Lei_10203.pdf#page=1"),
    "Rio Negro": ("A Rio Negro Clube", "Manaus-AM", "AM", "Rio Negro", "C", "rio_negro_am",
                  "https://sapl.cmm.am.gov.br/media/sapl/public/normajuridica/2013/4511/lei_n_1795_de_13_nov_2013_.pdf#page=1"),
    "Americano": ("Americano FC", "Campos-RJ", "RJ", "Americano", "D", "americano_campos",
                  "https://www.campos.rj.gov.br/exibirNoticia.php?id_noticia=75053"),
    "Fluminense-BA": ("Fluminense FC", "Feira de Santana-BA", "BA", "Fluminense-BA", "E", "fluminense_feira",
                      "https://fbf.org.br/noticias/detalhe/11502"),
    "Botafogo-PB": ("Botafogo FC", "João Pessoa-PB", "PB", "Botafogo-PB", "E", "botafogo_pb",
                    "https://sapl3.al.pb.leg.br/media/sapl/public/sessaoplenaria/926/ata/926_ata_sessao.pdf#page=7"),
    "Treze": ("Treze FC", "Campina Grande-PB", "PB", "Treze", "E", "treze",
              "https://trezefc.com.br/contato/"),
    "CRB": ("Clube de Regatas Brasil - CRB", "Maceió-AL", "AL", "CRB", "E", "crb",
            "https://www.cbf.com.br/futebol-brasileiro/noticias/detalhes/competicoes-campeonato-brasileiro-serie-b/crb-celebra-112-anos-de-fundacao"),
    "Sampaio Corrêa": ("Sampaio Corrêa FC", "São Luís-MA", "MA", "Sampaio Corrêa", "F", "sampaio_correa",
                        "https://www.sampaiocorreafc.com.br/historia/"),
    "Flamengo-PI": ("EC Flamengo", "Teresina-PI", "PI", "Flamengo-PI", "F", "flamengo_pi",
                    "https://www.ffp-pi.com.br/noticias/v/956"),
}


def _with_1976_evidence(prior, raw):
    """Confronta os últimos 14 candidatos de 1976 sem reescrever o roster."""
    if (prior["proposed_count"], prior["approved_results"], prior["ranking_authorized"],
            sha256(raw).hexdigest()) != (31, 0, False, _ARCHIVE_1976_HASH):
        raise ValueError("Base do fechamento de 1976 divergente")
    group = date = None
    matches = Counter()
    for line in _archive_lines(raw):
        if line.startswith("Group "):
            group, date = line.removeprefix("Group "), None
        elif match := DATE.fullmatch(line):
            date = match[1]
        elif match := GAME.fullmatch(line):
            home = match[1]
            if home in _MATCHES_1976 and (group, date, match.groups()) == _MATCHES_1976[home][:3]:
                matches[home] += 1
    if matches != dict.fromkeys(_MATCHES_1976, 1):
        raise ValueError("Partida de 1976 divergente ou repetida")

    rows, seen = [], set()
    fields = ("source_name", "source_location", "source_uf", "source_table_name", "source_group")
    for original in prior["rows"]:
        row = dict(original)
        label = row["game_label"]
        if row["year"] == 1976 and label in _ROWS_1976:
            *coordinates, candidate, anchor = _ROWS_1976[label]
            if (tuple(row[k] for k in fields) != tuple(coordinates)
                    or row["edition_id"] != "brasileirao:1976" or row["evidence_id"] != "rsssf-a-1976"
                    or row["archived_sha256"] != _ARCHIVE_1976_HASH
                    or row["club_id"] is not None or row["club_id_candidate"] is not None
                    or row["approved"] is not False or label in seen):
                raise ValueError("Identidade de 1976 divergente ou ocupada")
            if label == "Remo" and (row.get("identity_context_uf"), row.get("identity_context_source_url")) != ("PA", anchor):
                raise ValueError("Divergência de UF do Remo sem contexto separado")
            group, date, fixture, url, digest, kind = _MATCHES_1976[_FIXTURE_HOME.get(label, label)]
            if row["source_group"] != group or label not in (fixture[0], fixture[3]):
                raise ValueError("Partida sem identidade no grupo de 1976")
            row.update(club_id_candidate=candidate, identity_method="exact_edition_group_fixture_corroborated",
                       identity_anchor_url=anchor, contemporary_fixture_evidence={
                           "archive_date": date, "home": fixture[0], "away": fixture[3],
                           "url": url, "sha256": digest, "role": kind})
            if label == "Operário":
                row["historical_jurisdiction_evidence_url"] = MATO_GROSSO_DIVISION
            if label == "Rio Branco":
                row["identity_fixture_corroboration_url"] = (
                    "https://gremio.net/noticias/detalhes/27696/delegacao-gremista-recebida-com-muita-festa-no-espirito-santo-")
            seen.add(label)
        rows.append(row)
    canonical = {r["club_id"] for r in rows if r["club_id"] is not None}
    candidates = [(r["edition_id"], r["club_id_candidate"]) for r in rows if r["club_id_candidate"] is not None]
    if (seen != _ROWS_1976.keys() or len(candidates) != 45 or len(set(candidates)) != len(candidates)
            or canonical & {candidate for _, candidate in candidates}):
        raise ValueError("Cobertura ou segregação de 1976 divergente")
    return {**prior, "rows": rows, "proposed_count": 45, "remaining_unproposed_count": 9,
            "proposed_by_year": {1975: 12, 1976: 33}}


_ARCHIVE_1975_HASH = "8a3c9ccbafd6360ec511e012e97fcd22c53a69d41153630b5e7691956674db4c"
_SEPTEMBER_1975 = ("https://hemeroteca-pdf.bn.gov.br/098086/per098086_1975_07185.pdf#page=11",
                   "ce0c0fef0c15033c8ad1b7f02a1a441f50de6a0871bb01ed9d97a83d1e74bcb8",
                   "contemporary_result_no_home_inference")
_MATCHES_1975 = {
    "moto": ("Groups A and B", "Sep 28", ("Moto Clube", "1", "3", "Guarani"), _SEPTEMBER_1975),
    "comercial": ("Groups A and B", "Sep 28", ("Atlético-PR", "4", "1", "Comercial"), _SEPTEMBER_1975),
    "amazonas": ("Groups A and B", "Aug 20", ("Rio Negro", "1", "1", "Tiradentes"),
                 ("https://hemeroteca-pdf.bn.gov.br/030678/per030678_1975_06857.pdf#page=8",
                  "f4b2b4bd465019daa8e502038c78999170118c640d5be6b9c5ab2f1c2e3bb992",
                  "contemporary_cbd_fixture_city")),
    "sergipe": ("Groups C And D", "Sep 28", ("Sergipe", "1", "0", "Americano"), _SEPTEMBER_1975),
    "campinense": ("Groups C And D", "Sep 28", ("Campinense", "2", "5", "Bahia"), _SEPTEMBER_1975),
    "goiania": ("Groups C And D", "Sep 28", ("Goiânia", "4", "2", "Desportiva"), _SEPTEMBER_1975),
    "brasilia": ("Group 6", "Nov 1", ("CEUB", "0", "2", "Americano"),
                  ("https://hemeroteca-pdf.bn.gov.br/030678/per030678_1975_06919.pdf#page=8",
                   "5bf340fe1dca48631c51fddde325f29e1c1a4446c91a5b532422b00bdd6b5730",
                   "contemporary_fixture_city_later_stage")),
}
_ROWS_1975 = {
    "Moto Clube": ("Moto Clube", "São Luís-MA", "MA", "Moto Clube", "A", "moto_club_ma", "moto",
                   "https://www.cbf.com.br/futebol-brasileiro/noticias/detalhes/competicoes-campeonato-brasileiro-serie-d/moto-club-celebra-87-anos-de-historia"),
    "Comercial": ("EC Comercial", "Campo Grande-MT", "MT", "Comercial-MS", "A",
                  "comercial_campo_grande", "comercial",
                  "https://agenciadenoticias.ms.gov.br/entre-a-bola-e-enxada-jovens-veem-no-estadual-de-ms-a-chance-de-crescer-no-futebol/"),
    "Rio Negro": ("Atl. Rio Negro Clube", "Manaus-AM", "AM", "Rio Negro", "A", "rio_negro_am", "amazonas",
                  "https://sapl.cmm.am.gov.br/norma/4511"),
    "Tiradentes": ("SE Tiradentes", "Teresina-PI", "PI", "Tiradentes", "B", "tiradentes_pi", "amazonas",
                    "https://www.pm.pi.gov.br/download/202003/PM18_5c407534b5.pdf#page=41"),
    "Americano": ("Americano FC", "Campos-RJ", "RJ", "Americano", "D", "americano_campos", "brasilia",
                  "https://www.campos.rj.gov.br/exibirNoticia.php?id_noticia=75053"),
    "Campinense": ("Campinense Clube", "Campina Grande-PB", "PB", "Campinense", "C", "campinense", "campinense",
                   "https://www.al.pb.leg.br/wp-content/uploads/2025/08/DPL-06.08.2025.pdf#page=5"),
    "CEUB": ("CEUB EC", "Brasília-DF", "DF", "CEUB", "D", "ceub", "brasilia",
             "https://memoria.uniceub.br/jspui/handle/prefix/5612?mode=full"),
    "Sergipe": ("Sergipe SC", "Aracaju-SE", "SE", "Sergipe", "C", "sergipe", "sergipe",
                "https://fsf-se.com.br/fsf-e-clubes-filiados-participam-de-reuniao-na-cbf/"),
    "Goiânia": ("Goiânia EC", "GO", "GO", "Goiânia", "C", "goiania", "goiania",
                "https://www.fgf.esp.br/media/downloads/374345.pdf#page=1"),
}


def _with_1975_evidence(prior, raw):
    """Coteja blocos combinados e prova tardia de identidade sem somar presenças."""
    if (prior["proposed_count"], prior["approved_results"], prior["ranking_authorized"],
            sha256(raw).hexdigest()) != (45, 0, False, _ARCHIVE_1975_HASH):
        raise ValueError("Base do fechamento de 1975 divergente")
    expected = {(section, date, fixture): key for key, (section, date, fixture, _) in _MATCHES_1975.items()}
    section = date = None
    matches = Counter()
    for line in _archive_lines(raw):
        if line.startswith(("Group", "First Phase", "Second Phase", "Third Phase")):
            section, date = line, None
        elif match := DATE.fullmatch(line):
            date = match[1]
        elif match := GAME.fullmatch(line):
            key = expected.get((section, date, match.groups()))
            if key:
                matches[key] += 1
    if matches != dict.fromkeys(_MATCHES_1975, 1):
        raise ValueError("Partida de 1975 divergente ou repetida")

    rows, seen = [], set()
    fields = ("source_name", "source_location", "source_uf", "source_table_name", "source_group")
    for original in prior["rows"]:
        row = dict(original)
        label = row["game_label"]
        if row["year"] == 1975 and label in _ROWS_1975:
            *coords, candidate, key, anchor = _ROWS_1975[label]
            if (tuple(row[k] for k in fields) != tuple(coords)
                    or row["edition_id"] != "brasileirao:1975" or row["evidence_id"] != "rsssf-a-1975"
                    or row["archived_sha256"] != _ARCHIVE_1975_HASH
                    or row["club_id"] is not None or row["club_id_candidate"] is not None
                    or row["approved"] is not False or label in seen):
                raise ValueError("Identidade de 1975 divergente ou ocupada")
            section, date, fixture, (url, digest, role) = _MATCHES_1975[key]
            if label not in (fixture[0], fixture[3]):
                raise ValueError("Partida sem identidade no grupo de 1975")
            row.update(club_id_candidate=candidate, identity_method="exact_roster_and_press_fixture_1975",
                       identity_anchor_url=anchor, contemporary_fixture_evidence={
                           "archive_section": section, "archive_date": date, "home": fixture[0], "away": fixture[3],
                           "url": url, "sha256": digest, "role": role})
            if label == "Comercial":
                row["historical_jurisdiction_evidence_url"] = MATO_GROSSO_DIVISION
            seen.add(label)
        rows.append(row)
    canonical = {r["club_id"] for r in rows if r["club_id"] is not None}
    candidates = [(r["edition_id"], r["club_id_candidate"]) for r in rows if r["club_id_candidate"] is not None]
    if (seen != _ROWS_1975.keys() or len(candidates) != 54 or len(set(candidates)) != len(candidates)
            or canonical & {candidate for _, candidate in candidates}):
        raise ValueError("Cobertura ou segregação de 1975 divergente")
    return {**prior, "rows": rows, "proposed_count": 54, "remaining_unproposed_count": 0,
            "proposed_by_year": {1975: 21, 1976: 33}}


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
