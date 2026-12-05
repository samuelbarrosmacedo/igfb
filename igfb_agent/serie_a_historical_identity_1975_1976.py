"""Propostas conservadoras de continuidade de identidade; sem efeitos públicos."""
from collections import Counter, defaultdict
import json

from .serie_a_historical_identity_completion import build_review as prior_review
from .serie_a_historical_identity_extension import IDENTITY_SOURCES as EARLY_SOURCES
from .serie_a_participation_1975_1976 import ROOT, build_review as participation_review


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
    return _overlay(prior_review(root=root), participation_review(root=root))


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
