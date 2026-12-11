"""Documentary finals of the men's domestic Supercopa, not scoring inputs."""
RSSSF = "https://rsssfbrasil.com/tablesae/brsccamp.htm"
CBF = "https://www.cbf.com.br/futebol-brasileiro/"
HISTORY = CBF + "noticias/supercopa/a/cbf-inicia-venda-de-ingressos-da-supercopa-rei"
CORINTHIANS = CBF + "noticias/supercopa-do-brasil/profissional/corinthians-vence-flamengo-e-conquista-supercopa-rei-superbet-2026"

# Scores use champion × runner-up order in all legs; penalties are separate.
FINALS = (
    (1990, "Grêmio", "Vasco da Gama", ((2, 0), (0, 0)), None,
     "https://www.gremio.net/noticias/detalhes/23325/ha-30-anos--gremio-se-tornou-o-primeiro-supercampeao-brasileiro-da-historia"),
    (1991, "Corinthians", "Flamengo", ((1, 0),), None, CORINTHIANS),
    (2020, "Flamengo", "Athletico-PR", ((3, 0),), None,
     CBF + "noticias/supercopa-masculino/a/2020-1026-4-1"),
    (2021, "Flamengo", "Palmeiras", ((2, 2),), (6, 5),
     CBF + "jogos/supercopa-do-brasil/masculino/2021/flamengo-x-palmeiras/817252"),
    (2022, "Atlético-MG", "Flamengo", ((2, 2),), (8, 7),
     "https://atletico.com.br/titulo/supercopa-do-brasil-2022/"),
    (2023, "Palmeiras", "Flamengo", ((4, 3),), None,
     CBF + "jogos/supercopa-do-brasil/masculino/2023/palmeiras-x-flamengo/823603"),
    (2024, "São Paulo", "Palmeiras", ((0, 0),), (4, 2),
     "https://www.saopaulofc.net/campeao-da-supercopa-rei-de-2024/"),
    (2025, "Flamengo", "Botafogo", ((3, 1),), None,
     CBF + "noticias/jogosdehoje-supercopa/a/flamengo-e-tricampeao-da-supercopa-rei"),
    (2026, "Corinthians", "Flamengo", ((2, 0),), None, CORINTHIANS),
)


def build_supercopa_brasil():
    if tuple(row[0] for row in FINALS) != (1990, 1991, *range(2020, 2027)):
        raise ValueError("Cobertura da Supercopa do Brasil incompatível")
    editions = []
    for year, champion, runner, legs, penalties, source in FINALS:
        aggregate = tuple(map(sum, zip(*legs)))
        if (champion == runner or len(legs) != (2 if year == 1990 else 1)
                or not source.startswith("https://")
                or any(min(score) < 0 for score in legs)
                or (penalties is None and aggregate[0] <= aggregate[1])
                or (penalties is not None and
                    (aggregate[0] != aggregate[1] or not penalties[0] > penalties[1] >= 0))):
            raise ValueError(f"Resultado incompatível: {year}")
        editions.append(dict(year=year, champion=champion, runner_up=runner, legs=legs,
                             aggregate=aggregate, penalties=penalties, source=source,
                             shared_fixtures_with="libertadores_1990_group" if year == 1990 else None,
                             corroboration=RSSSF if year <= 2024 else None))
    return dict(scope="documentary_only", competition="supercopa_brasil_masculina",
                ranking_authorized=False, approved_results=0, history=HISTORY, editions=editions)
