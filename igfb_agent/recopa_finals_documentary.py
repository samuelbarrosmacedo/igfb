"""Documentary Recopa results; not a ranking input."""

RSSSF = "https://rsssf.org/sacups/recopa.html"
# Edition, RSSSF cycle, champion, runner-up, Brazilian ids in that order,
# first and second legs oriented champion × runner-up, penalties, sources.
AFA = "https://www.afa.com.ar/s/posts/historial-de-la-recopa-sudamericana-que-racing-club-obtuvo-por-primera-vez"
BOCA = "https://www.bocajuniors.com.ar/copas/copa-recopa-sudamericana"

ROWS = (
    (2003, 2002, "Olimpia", "San Lorenzo", (None, None), (2, 0), None, None, (AFA,)),
    (2004, 2003, "Cienciano", "Boca Juniors", (None, None), (1, 1), None, (4, 2), (AFA,)),
    (2005, 2004, "Boca Juniors", "Once Caldas", (None, None), (3, 1), (1, 2), None, (AFA, BOCA)),
    (2006, 2005, "Boca Juniors", "São Paulo", (None, "sao_paulo"), (2, 1), (2, 2), None, (AFA, BOCA)),
    (2007, 2006, "Internacional", "Pachuca", ("internacional", None), (1, 2), (4, 0), None,
     (AFA, "https://internacional.com.br/clube/titulos/campeao-da-recopa-sul-americana")),
    (2008, 2007, "Boca Juniors", "Arsenal", (None, None), (3, 1), (2, 2), None, (AFA, BOCA)),
    (2009, 2008, "LDU Quito", "Internacional", (None, "internacional"), (1, 0), (3, 0), None, (AFA,)),
    (2010, 2009, "LDU Quito", "Estudiantes de La Plata", (None, None), (2, 1), (0, 0), None, (AFA,)),
    (2011, 2010, "Internacional", "Independiente", ("internacional", None), (1, 2), (3, 1), None,
     (AFA, "https://internacional.com.br/clube/titulos/bicampeao-da-recopa-sul-americana")),
    (2012, 2011, "Santos", "Universidad de Chile", ("santos", None), (0, 0), (2, 0), None,
     (AFA, "https://www.santosfc.com.br/memoria-em-2012-santos-fc-conquistava-a-recopa-sulamericana/")),
    (2013, 2012, "Corinthians", "São Paulo", ("corinthians", "sao_paulo"), (2, 1), (2, 0), None,
     ("https://www.saopaulofc.net/sao-paulo-e-derrotado-mas-segue-vivo-na-recopa/",
      "https://www.saopaulofc.net/no-pacaembu-sao-paulo-e-derrotado-na-recopa-2013/")),
    (2014, 2013, "Atlético Mineiro", "Lanús", ("atletico_mg", None), (1, 0), (4, 3), None,
     (AFA, "https://atletico.com.br/titulo/recopa-sul-americana-2014/")),
    (2015, 2014, "River Plate", "San Lorenzo", (None, None), (1, 0), (1, 0), None, (AFA,)),
    (2016, 2015, "River Plate", "Independiente Santa Fe", (None, None), (0, 0), (2, 1), None,
     ("https://www.afa.com.ar/es/posts/a-diez-anos-de-una-nueva-conquista-internacional",)),
    (2017, 2016, "Atlético Nacional", "Chapecoense", (None, "chapecoense"), (1, 2), (4, 1), None,
     ("https://atlnacional.com.co/septima-corona-internacional/",)),
    (2018, 2017, "Grêmio", "Independiente", ("gremio", None), (1, 1), (0, 0), (5, 4),
     ("https://www.gremio.net/noticias/detalhes/21220",
      "https://www.afa.com.ar/11984/posts/independiente-perdio-ante-gremio")),
    (2019, 2018, "River Plate", "Athletico Paranaense", (None, "athletico_pr"), (0, 1), (3, 0), None,
     ("https://www.afa.com.ar/s/posts/historial-de-la-recopa-sudamericana-que-racing-club-obtuvo-por-primera-vez",)),
    (2020, 2019, "Flamengo", "Independiente del Valle", ("flamengo", None), (2, 2), (3, 0), None,
     ("https://images.flamengo.com.br/public/arquivos/transparencia/112/1620491851038.pdf#page=3",
      "https://www.independientedelvalle.com/noticias-novedades/idv-salvo-el-empate-ante-flamengo/",
      "https://www.afa.com.ar/s/posts/historial-de-la-recopa-sudamericana-que-racing-club-obtuvo-por-primera-vez")),
    (2021, 2020, "Defensa y Justicia", "Palmeiras", (None, "palmeiras"), (1, 2), (2, 1), (4, 3),
     ("https://www.palmeiras.com.br/noticias/nos-penaltis-palmeiras-e-superado-na-final-da-recopa-pelo-defensa-y-justicia/",
      "https://palmeiras.com.br/noticias/palmeiras-supera-flamengo-em-brasilia-e-conquista-inedita-supercopa-do-brasil/")),
    (2022, 2021, "Palmeiras", "Athletico Paranaense", ("palmeiras", "athletico_pr"), (2, 2), (2, 0), None,
     ("https://www.palmeiras.com.br/noticias/palmeiras-bate-athletico-pr-em-casa-por-2-a-0-e-conquista-inedita-recopa/",
      "https://palmeiras.com.br/noticias/palmeiras-empata-no-fim-com-athletico-em-curitiba-e-decide-titulo-inedito-em-casa/")),
    (2023, 2022, "Independiente del Valle", "Flamengo", (None, "flamengo"), (1, 0), (0, 1), (5, 4),
     ("https://www.independientedelvalle.com/noticias-novedades/victoria-de-idv-frente-a-flamengo/",
      "https://www.independientedelvalle.com/noticias-novedades/idv-campeon-de-la-recopa-2023/")),
    (2024, 2023, "Fluminense", "LDU Quito", ("fluminense", None), (0, 1), (2, 0), None,
     ("https://www.fluminense.com.br/noticia/fluminense-e-superado-na-altitude-e-vai-decidir-a-recopa-no-maracana",
      "https://fluminense.com.br/noticia/fluminense-vence-a-ldu-e-e-campeao-da-recopa-no-maracana")),
    (2025, 2024, "Racing Club", "Botafogo", (None, "botafogo"), (2, 0), (2, 0), None,
     ("https://www.racingclub.com.ar/palmares/recopa-sudamericana-2025/",
      "https://gol.conmebol.com/sudamericana/es/news/botafogo-quebro-una-racha-historica-de-racing")),
)


def build_recopa_finals():
    editions, results = [], []
    for year, cycle, winner, runner, ids, first, last, pens, sources in ROWS:
        aggregate = first if last is None else tuple(map(sum, zip(first, last)))
        if (winner == runner
            or (pens is None and aggregate[0] <= aggregate[1])
            or (pens is not None and (aggregate[0] != aggregate[1] or pens[0] <= pens[1]))):
            raise ValueError(f"Resultado incompatível com o campeão da Recopa {year}")
        editions.append(dict(year=year, rsssf_label=cycle, champion=winner, runner_up=runner,
                             first_leg=first, return_leg=last, aggregate=aggregate,
                             penalties=pens, sources=sources))
        results += [dict(year=year, club_id=club, placing=placing)
                    for club, placing in zip(ids, ("champion", "runner_up")) if club]
    if [(e["year"], e["rsssf_label"]) for e in editions] != list(zip(range(2003, 2026), range(2002, 2025))):
        raise ValueError("Mapeamento das 23 edições modernas da Recopa alterado")
    return dict(scope="documentary_only", approved_results=0, ranking_authorized=False,
                rsssf=RSSSF, editions=editions, brazilian_results=results)
