"""Generate the public read-only cup finals view; independent of scoring and approvals."""

import argparse
from importlib import import_module
import json
from pathlib import Path
from urllib.parse import urlparse

from .m07_documentary_summary import CUP_RANGES
from .copa_do_brasil_catalog_crosswalk import build_crosswalk

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "web/src/data/editorial-cups.json"
ROLES = (("champion", "Campeão"), ("runner_up", "Vice-campeão"))
COMPETITIONS = {
    "copa_do_brasil": (
        "copa_do_brasil_final_review",
        "copa_do_brasil_historical_final_review",
    ),
    "libertadores": tuple(f"libertadores_{start}_{end}_final_review" for start, end in CUP_RANGES)
        + ("libertadores_final_review",),
}
EXPECTED_YEARS = {
    "copa_do_brasil": set(range(1989, 2026)),
    "libertadores": set(range(1971, 2026)),
}


def _name(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Nome editorial ausente")
    return value


def _final_rows(edition, clubs, editorial_links):
    final = edition["final"]
    if "champion" in final or "runner_up" in final:
        finalists = {key: final[key] for key, _ in ROLES}
    else:
        finalists = {c["outcome_claim"]: c for c in edition["claims"]}
        if len(finalists) != len(edition["claims"]):
            raise ValueError(f"Papéis repetidos em {edition['edition_id']}")
        if "external_runner_up" in final:
            if "runner_up" in finalists or "club_id" in final["external_runner_up"]:
                raise ValueError(f"Vice externo já identificado em {edition['edition_id']}")
            finalists["runner_up"] = final["external_runner_up"]
        if set(finalists) != {key for key, _ in ROLES}:
            raise ValueError(f"Campeão e vice não identificados em {edition['edition_id']}")
    rows = []
    for key, role in ROLES:
        row = finalists[key]
        club_id = row.get("club_id")
        if club_id is not None:
            name = _name(clubs[club_id])
        else:
            name = _name(row.get("name"))
        resolved = editorial_links.pop((edition["edition_id"], key), None)
        if resolved is not None:
            if club_id is not None or resolved["club_id"] not in clubs or resolved["identity_only"] is not True:
                raise ValueError("Vínculo editorial não corresponde à final histórica")
            club_id = resolved["club_id"]
        rows.append({"name": name, "clubId": club_id, "role": role})
    if len({(row["clubId"], row["name"]) for row in rows}) != 2:
        raise ValueError(f"Finalistas duplicados em {edition['edition_id']}")
    return rows


def _source(evidence):
    if "sources" in evidence:
        source = evidence["sources"][0]
        label, url = source["publisher"], source["url"]
    elif "cbf_url" in evidence:
        label, url = "CBF", evidence["cbf_url"]
    else:
        label, url = evidence["publisher"], evidence["url"]
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("Fonte editorial exige HTTPS")
    return {"label": _name(label), "url": url}


def build_editorial_cups(*, root=ROOT):
    root = Path(root)
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    clubs = {club["id"]: club["name"] for club in catalog["clubs"]}
    items = []
    crosswalk = build_crosswalk(root)
    editorial_links = {(x["edition_id"], x["outcome"]): x for x in crosswalk}
    if len(editorial_links) != len(crosswalk):
        raise ValueError("Vínculo editorial duplicado")
    for competition, modules in COMPETITIONS.items():
        seasons = {}
        for module in modules:
            report = import_module(f".{module}", __package__).build_review(root=root)
            if report["ranking_authorized"] is not False or report["approved_results"] != 0:
                raise ValueError("Relatório editorial precisa manter ranking e homologação separados")
            for edition in report["editions"]:
                year = edition["year"]
                if edition["edition_id"] != f"{competition}:{year}" or year in seasons:
                    raise ValueError(f"Edição editorial inválida ou duplicada: {competition}/{year}")
                seasons[year] = {
                    "competition": competition,
                    "year": year,
                    "source": _source(edition["evidence"]),
                    "rows": _final_rows(edition, clubs, editorial_links),
                }
        if set(seasons) != EXPECTED_YEARS[competition]:
            raise ValueError(f"Cobertura editorial divergente: {competition}")
        items.extend(seasons[year] for year in sorted(seasons))
    if editorial_links:
        raise ValueError("Final da trilha editorial não localizada")
    # A edição de 2026 é editorial e não amplia o intervalo homologável.
    items.extend([
        {"competition": "libertadores", "year": 2026,
         "source": {"label": "CBF", "url": "https://www.cbf.com.br/futebol-brasileiro/noticias/campeonato-brasileiro-serie-a/a/palmeiras-e-campeao-da-conmebol-libertadores-pela-quarta-vez"},
         "rows": [{"name": clubs["palmeiras"], "clubId": "palmeiras", "role": "Campeão"},
                  {"name": "Estudiantes", "clubId": None, "role": "Vice-campeão"}]},
        {"competition": "copa_do_brasil", "year": 2026,
         "source": {"label": "CBF", "url": "https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/palmeiras-e-penta-da-copa-do-brasil"},
         "rows": [{"name": clubs["palmeiras"], "clubId": "palmeiras", "role": "Campeão"},
                  {"name": clubs["gremio"], "clubId": "gremio", "role": "Vice-campeão"}]},
    ])
    # Finalistas estaduais verificados nas federações e vinculados ao catálogo.
    # Identidades históricas não são fundidas com clubes modernos homônimos.
    states = [
        ("carioca", 2024, "FERJ", "https://www.fferj.com.br/Noticias/View/21437", ("flamengo", None), ("nova_iguacu", None)),
        ("carioca", 2025, "FERJ", "https://www.fferj.com.br/noticias/flamengo-conquista-o-bicampeonato-do-carioca-superbet", ("flamengo", None), ("fluminense", None)),
        ("carioca", 2026, "FERJ", "https://www.fferj.com.br/noticias/flamengo-e-tricampeao-do-campeonato-carioca-superbet", ("flamengo", None), ("fluminense", None)),
        ("paulista", 2024, "FPF", "https://futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=26948", ("palmeiras", None), ("santos", None)),
        ("mineiro", 2024, "CBF", "https://www.cbf.com.br/futebol-brasileiro/noticias/index/a/estaduais-definem-campeoes-com-muita-festa-pelo-brasil", ("atletico_mg", None), ("cruzeiro", None)),
        ("gaucho", 2024, "FGF", "https://fgf.com.br/jogo/gremioxjuventude-gauchao-06-04-2024", ("gremio", None), ("juventude", None)),
        ("baiano", 2024, "FBF", "https://fbf.org.br/noticias/detalhe/11681", ("vitoria", None), ("bahia", None)),
        ("pernambucano", 2024, "FPF-PE", "https://www.fpf-pe.com.br/pt/conteudo/?q=85&sc=14", ("sport", None), ("nautico", None)),
        ("cearense", 2024, "FCF-CE", "https://futebolcearense.com.br/2020/campeoes.asp?cod_categoria=3", ("ceara", None), ("fortaleza", None)),
        ("paranaense", 2024, "FPF-PR", "https://federacaopr.com.br/noticias/paranaense/athletico-vence-e-e-bicampeao-paranaense-no-ano-do-centenario/", ("athletico_pr", None), ("maringa_fc", None)),
        ("catarinense", 2024, "FCF-SC", "https://fcf.com.br/criciuma-e-bicampeao-do-catarinense-fort-atacadista/", ("criciuma", None), ("brusque", None)),
        ("paulista", 2025, "FPF", "https://www.futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=29006", ("corinthians", None), ("palmeiras", None)),
        ("mineiro", 2025, "FMF", "https://esumula.fmf.com.br/Arquivos/Oficios/OficioDCO_493.pdf#page=1", ("atletico_mg", None), ("america_mg", None)),
        ("gaucho", 2025, "FGF", "https://fgf.com.br/noticia/inter-e-campeao-invicto-do-gauchao-superbet-2025", ("internacional", None), ("gremio", None)),
        ("baiano", 2025, "FBF", "https://www.fbf.org.br/noticias/detalhe/12307", ("bahia", None), ("vitoria", None)),
        ("pernambucano", 2025, "FPF-PE", "https://www.fpf-pe.com.br/pt/conteudo/?q=85&sc=14", ("sport", None), ("retro_pe", None)),
        ("cearense", 2025, "FCF-CE", "https://futebolcearense.com.br/2020/campeoes.asp?cod_categoria=3", ("ceara", None), ("fortaleza", None)),
        ("paranaense", 2025, "FPF-PR", "https://federacaopr.com.br/noticias/paranaense/operario-vence-o-maringa-nos-penaltis-e-conquista-o-bicampeonato-paranaense/", ("operario_pr", None), ("maringa_fc", None)),
        ("catarinense", 2025, "FCF-SC", "https://fcf.com.br/avai-e-o-campeao-do-catarinense-fort-atacadista-2025/", ("avai", None), ("chapecoense", None)),
        ("paulista", 2026, "FPF", "https://futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=32103", ("palmeiras", None), ("novorizontino", None)),
        ("mineiro", 2026, "FMF", "https://esumula.fmf.com.br/Arquivos/Oficios/OficioDCO_533.pdf#page=1", ("cruzeiro", None), ("atletico_mg", None)),
        ("gaucho", 2026, "FGF", "https://www.fgf.com.br/public/uploads/noticias/6a5a97979bc4e-PORTARIA_DCO_001_2026_GAUCHAO%20SUPERBET_A1%20-%20OK.pdf#page=1", ("gremio", None), ("internacional", None)),
        ('baiano', 2026, 'FBF', 'https://www.fbf.org.br/noticias/detalhe/12818', ('bahia', None), ('vitoria', None)),
        ('pernambucano', 2026, 'FPF-PE', 'https://www.fpf-pe.com.br/pt/noticias/view.php?q=12134', ('sport', None), ('nautico', None)),
        ('cearense', 2026, 'FCF-CE', 'https://futebolcearense.com.br/2020/campeoes.asp?cod_categoria=3', ('fortaleza', None), ('ceara', None)),
        ('paranaense', 2026, 'FPF-PR', 'https://federacaopr.com.br/boletins-oficiais/ato-da-presidencia/ato-da-presidencia-no-14-2026/', ('operario_pr', None), ('londrina', None)),
        ('catarinense', 2026, 'FCF-SC', 'https://fcf.com.br/barra-fc-e-o-campeao-do-catarinense-fort-atacadista-2026/', ('barra_fc', None), ('chapecoense', None)),
        ("paraense", 2024, "FPF-PA", "https://www.fpfpara.com.br/noticia/3299", ("paysandu", None), ("remo", None)),
        ("paraense", 2025, "FPF-PA", "https://www.fpfpara.com.br/noticia/4200", ("remo", None), ("paysandu", None)),
        ("paraense", 2026, "FPF-PA", "https://www.fpfpara.com.br/noticia/4289", ("paysandu", None), ("remo", None)),
        ("goiano", 2024, "FGF-GO", "https://www.fgf.esp.br/pt/noticias/view.php?q=24282", ("atletico_go", None), ("vila_nova_go", None)),
        ("goiano", 2025, "FGF-GO", "https://www.fgf.esp.br/pt/noticias/view.php?q=24793", ("vila_nova_go", None), ("anapolis_go", None)),
        ("goiano", 2026, "FGF-GO", "https://www.fgf.esp.br/pt/noticias/view.php?q=25209", ("goias", None), ("atletico_go", None)),
        ("alagoano", 2024, "FAF-AL", "https://www.futeboldealagoas.net/assets/uploads/173341999075.pdf#page=1", ("crb", None), ("asa", None)),
        ("alagoano", 2025, "FAF-AL", "https://futeboldealagoas.net/assets/uploads/176410121082.pdf#page=1", ("crb", None), ("asa", None)),
        ("alagoano", 2026, "FAF-AL", "https://www.futeboldealagoas.net/assets/uploads/177309333721.pdf#page=1", ("crb", None), ("asa", None)),
        ("amazonense", 2024, "FAF-AM", "https://fafamazonas.com.br/site/noticia/manaus-vence-o-amazonas-nos-penaltis-e-conquista-o-titulo-do-barezao-2024/", ("manaus", None), ("amazonas_saf", None)),
        ("amazonense", 2025, "FAF-AM", "https://www.fafamazonas.com.br/site/noticia/onca-campea--amazonas-vence-o-nacional-e-conquista-titulo-do-barezao-2025/", ("amazonas_saf", None), ("nacional_am", None)),
        ("amazonense", 2026, "FAF-AM", "https://fafamazonas.com.br/site/noticia/e-campeao--nacional-vence-amazonas-por-2-a-1-e-conquista-o-barezao-sicredi-2026/", ("nacional_am", None), ("amazonas_saf", None)),
        ("candangao", 2024, "FFDF", "https://www.ffdf.com.br/assets/uploads/171330798197.pdf?v=17178611528#page=1", ("ceilandia_df", None), ("capital_df", None)),
        ("candangao", 2025, "FFDF", "https://www.ffdf.com.br/assets/uploads/176184148233.pdf?v=176327164249#page=1", ("gama_df", None), ("capital_df", None)),
        ("candangao", 2026, "FFDF", "https://www.ffdf.com.br/pt/noticias/view.php?q=1187", ("gama_df", None), ("sobradinho_df", None)),
        ("mato_grossense", 2024, "FMF-MT", "https://www.fmfmt.com.br/pt/noticias/view.php?id=1179", ("cuiaba", None), ("uniao_rondonopolis", None)),
        ("mato_grossense", 2025, "FMF-MT", "https://www.fmfmt.com.br/assets/uploads/174354310198.pdf?v=174355201259#page=1", ("primavera_mt", None), ("cuiaba", None)),
        ("mato_grossense", 2026, "FMF-MT", "https://www.fmfmt.com.br/assets/uploads/177333877044.pdf?v=177335431563#page=1", ("mixto", None), ("luverdense", None)),
        ("potiguar", 2024, "FNF", "https://fnf.org.br/america-e-campeao-potiguar-2024", ("america_rn", None), ("santa_cruz_natal", None)),
        ("potiguar", 2025, "FNF", "https://fnf.org.br/classificacao-final-do-campeonato-potiguar", ("america_rn", None), ("abc_rn", None)),
        ("potiguar", 2026, "FNF", "https://www.fnf.org.br/files/RESOLUCAO_No_010_2026_Homologac_a_o_da_classificacao_final_da_1a_Divisa_o_do_Campeonato_Potiguar_2026.pdf#page=1", ("america_rn", None), ("abc_rn", None)),
        ("sergipano", 2024, "FSF/CBF", "https://fsf-se.com.br/jogo/33029/sumula/", ("confianca", None), ("sergipe", None)),
        ("sergipano", 2025, "FSF", "https://fsf-se.com.br/confianca-e-bicampeao-do-sergipao-superbet/", ("confianca", None), ("itabaiana_se", None)),
        ("sergipano", 2026, "FSF", "https://fsf-se.com.br/wp-content/uploads/2026/12/regulamento-sergipano-serie-a1-2027.pdf#page=24", ("sergipe", None), ("confianca", None)),
        ("capixabao", 2024, "FES", "https://futebolcapixaba.com/2024/04/rio-branco-saf-comemora-o-titulo-do-capixabao-superbet-2024/", ("rio_branco_es", None), ("rio_branco_fc_es", None)),
        ("capixabao", 2025, "FES", "https://futebolcapixaba.com/2025/04/rio-branco-ac-saf-comemora-o-titulo-do-capixabao-superbet-pelo-segundo-ano-consecutivo/", ("rio_branco_es", None), ("porto_vitoria_es", None)),
        ("capixabao", 2026, "FES", "https://futebolcapixaba.com/2026/03/porto-vitoria-celebra-titulo-inedito-do-capixabao-e-vagas-para-competicoes-nacionais/", ("porto_vitoria_es", None), ("serra_es", None)),
        ("paraibano", 2024, "CBF", "https://www.cbf.com.br/futebol-brasileiro/noticias/detalhes/competicoes-campeonato-brasileiro-serie-a/sousa-completa-34-anos-de-historia", ("sousa_pb", None), ("botafogo_pb", None)),
        ("paraibano", 2025, "CBF", "https://www.cbf.com.br/futebol-brasileiro/noticias/detalhes/competicoes-campeonato-brasileiro-serie-a/sousa-completa-34-anos-de-historia", ("sousa_pb", None), ("botafogo_pb", None)),
        ("paraibano", 2026, "A União", "https://www.auniao.pb.gov.br/noticias/caderno_esporte/sousa-estreia-diante-do-confianca/", ("botafogo_pb", None), ("sousa_pb", None)),
        ("piauiense", 2024, "FFP", "https://ffp-pi.com.br/noticias/view.php?id=1141", ("altos", None), ("parnahyba_pi", None)),
        ("piauiense", 2025, "FFP", "https://www.ffp-pi.com.br/noticias/v/1272", ("piaui_ec", None), ("fluminense_pi", None)),
        ("piauiense", 2026, "FFP", "https://ffp-pi.com.br/noticias/view.php?id=1492", ("piaui_ec", None), ("atletico_piauiense", None)),
        ("maranhense", 2024, "Sampaio Corrêa FC", "https://www.sampaiocorreafc.com.br/37-vezes/", ("sampaio_correa_ma", None), ("maranhao_ac", None)),
        ("maranhense", 2025, "FMF", "https://futebolmaranhense.com.br/noticias/v/84", ("maranhao_ac", None), ("imperatriz_ma", None)),
        ("maranhense", 2026, "FMF", "https://www.futebolmaranhense.com.br/noticias/view.php?id=128", ("iape_ma", None), ("maranhao_ac", None)),
        ("sul_mato_grossense", 2024, "Fundesporte MS", "https://www.fundesporte.ms.gov.br/com-apoio-do-governo-campeonato-estadual-2024-termina-com-titulo-do-operario/", ("operario_campo_grande", None), ("dourados_ms", None)),
        ("sul_mato_grossense", 2025, "CBF", "https://www.cbf.com.br/a-cbf/pelos-estados/informes-pelos-estados/a/operario-vence-ivinhema-fora-de-casa-e-conquista-o-bicampeonato-sul-mato-grossense", ("operario_campo_grande", None), ("ivinhema_ms", None)),
        ("sul_mato_grossense", 2026, "ge", "https://ge.globo.com/ms/futebol/campeonato-sul-mato-grossense/jogo/02-04-2026/operario-ms-bataguassu.ghtml", ("operario_campo_grande", None), ("bataguassu_ms", None)),
        ("acreano", 2024, "FFAC", "https://www.ffac.com.br/noticia/especial-futebol-profissional", ("independencia_ac", None), ("humaita_ac", None)),
        ("acreano", 2025, "FFAC", "https://ffac.com.br/noticia/independencia-supera-o-galvez-e-conquista-o-seu-2o-bicampeonato", ("independencia_ac", None), ("galvez_ac", None)),
        ("acreano", 2026, "FFAC", "https://ffac.com.br/noticia/santa-cruz-bate-o-rio-branco-e-conquista-titulo-inedito-do-estadual-2026", ("santa_cruz_ac", None), ("rio_branco_ac", None)),
        ("amapaense", 2024, "ge", "https://ge.globo.com/ap/noticia/2024/07/24/trem-vence-o-oratorio-e-conquista-o-tetra-do-amapazao.ghtml", ("trem_ap", None), ("oratorio_ap", None)),
        ("amapaense", 2025, "Trem Desportivo Clube", "https://tremdesportivoclub.com/trem-e-pentacampeao-amapense/", ("trem_ap", None), ("oratorio_ap", None)),
        ("amapaense", 2026, "FAF", "https://fafamapa.com.br/wp-content/uploads/2026/05/Sao-Jose-x-Santos.pdf", ("santos_ap", None), ("sao_jose_ap", None)),
        ("rondoniense", 2024, "ge", "https://ge.globo.com/ro/futebol/times/porto-velho/noticia/2024/06/05/porto-velho-e-tetracampeao-rondoniense-relembre-trajetoria.ghtml", ("porto_velho_ro", None), ("barcelona_ro", None)),
        ("rondoniense", 2025, "FFER", "https://ffer.com.br/Publicacao.aspx?id=584890", ("porto_velho_ro", None), ("guapore_ro", None)),
        ("rondoniense", 2026, "FFER", "https://ffer.com.br/Publicacao.aspx?id=659400", ("guapore_ro", None), ("rondoniense_ro", None)),
        ("roraimense", 2024, "Folha BV", "https://www.folhabv.com.br/esporte/sampaio-vence-sao-raimundo-por-3-a-2-e-conquista-roraimao-2024/", ("gas_rr", None), ("sao_raimundo_rr", None)),
        ("roraimense", 2025, "Futebol Interior", "https://www.futebolinterior.com.br/roraimense-gas-monte-roraima/", ("gas_rr", None), ("monte_roraima_rr", None)),
        ("roraimense", 2026, "Folha BV", "https://www.folhabv.com.br/esporte/gas-supera-bare-com-um-a-menos-e-conquista-o-tricampeonato-roraimense/", ("gas_rr", None), ("bare_rr", None)),
        ("tocantinense", 2024, "Jornal do Tocantins", "https://www.jornaldotocantins.com.br/editorias/esporte/uni%C3%A3o-vence-o-tocantin%C3%B3polis-e-conquista-o-bicampeonato-30-anos-depois-1.2782266", ("uniao_to", None), ("tocantinopolis_to", None)),
        ("tocantinense", 2025, "ge", "https://ge.globo.com/to/futebol/campeonato-tocantinense/noticia/2025/12/30/confira-como-fica-o-ranking-de-campeoes-tocantinense-apos-a-conquista-do-araguaina.ghtml", ("araguaina_to", None), ("tocantinopolis_to", None)),
        ("tocantinense", 2026, "O Coletivo", "https://ocoletivo.com.br/tocantinopolis-vence-uniao-de-virada-com-dois-gols-de-romulo-e-conquista-o-campeonato-tocantinense-202/", ("tocantinopolis_to", None), ("uniao_to", None)),
    ]
    for competition, year, label, url, (champion_id, champion_name), (runner_id, runner_name) in states:
        items.append({
            "competition": competition, "year": year,
            "source": _source({"publisher": label, "url": url}),
            "rows": [{"name": clubs[champion_id] if champion_id else champion_name, "clubId": champion_id, "role": "Campeão"},
                     {"name": clubs[runner_id] if runner_id else runner_name, "clubId": runner_id, "role": "Vice-campeão"}],
        })
    return items


def render(items):
    return "[\n" + ",\n".join(
        json.dumps(item, ensure_ascii=False, separators=(",", ":")) for item in items
    ) + "\n]\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="confere se o JSON foi gerado deste código")
    args = parser.parse_args()
    body = render(build_editorial_cups())
    if args.check:
        if OUTPUT.read_text(encoding="utf-8") != body:
            parser.exit(1, "Arquivo editorial das copas está desatualizado.\n")
    else:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(body, encoding="utf-8")


if __name__ == "__main__":
    main()
