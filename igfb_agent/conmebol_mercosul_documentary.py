"""Finals classified by original competition; no export or scoring side effects."""
CONMEBOL = "copa_conmebol"
MERCOSUL = "copa_mercosul"
ARCHIVES = {
    CONMEBOL: "https://www.rsssf.org/sacups/conmebol.html",
    MERCOSUL: "https://www.rsssf.org/sacups/mercosur.html",
}
CLUB = {
    "galo": ("Atlético-MG", "BR"), "olimpia": ("Olimpia", "PY"),
    "botafogo": ("Botafogo", "BR"), "penarol": ("Peñarol", "UY"),
    "sao_paulo": ("São Paulo", "BR"), "rosario": ("Rosario Central", "AR"),
    "lanus": ("Lanús", "AR"), "santa_fe": ("Independiente Santa Fe", "CO"),
    "santos": ("Santos", "BR"), "talleres": ("Talleres de Córdoba", "AR"),
    "csa": ("CSA", "BR"), "palmeiras": ("Palmeiras", "BR"),
    "cruzeiro": ("Cruzeiro", "BR"), "flamengo": ("Flamengo", "BR"),
    "vasco": ("Vasco da Gama", "BR"), "san_lorenzo": ("San Lorenzo", "AR"),
}
# Leg scores in champion × vice order, not home × away. Shootouts excluded.
FINALS = (
    (CONMEBOL, 1992, 1992, "galo", "olimpia", ((2, 0), (0, 1)), None,
     ("https://atletico.com.br/titulo/copa-conmebol-1992/",)),
    (CONMEBOL, 1993, 1993, "botafogo", "penarol", ((1, 1), (2, 2)), (3, 1),
     ("https://www.botafogo.com.br/noticias/conquista-que-inspira",)),
    (CONMEBOL, 1994, 1994, "sao_paulo", "penarol", ((6, 1), (0, 3)), None,
     ("https://www.saopaulofc.net/campeao-da-copa-conmebol-de-1994/",)),
    (CONMEBOL, 1995, 1995, "rosario", "galo", ((0, 4), (4, 0)), (4, 3),
     ("https://rosariocentral.com/noticia/central-recibira-a-atletico-mineiro/",)),
    (CONMEBOL, 1996, 1996, "lanus", "santa_fe", ((2, 0), (0, 1)), None,
     ("https://estadisticas.clublanus.com/torneos/copa-conmebol-1996",)),
    (CONMEBOL, 1997, 1997, "galo", "lanus", ((4, 1), (1, 1)), None,
     ("https://atletico.com.br/titulo/copa-conmebol-1997/",)),
    (CONMEBOL, 1998, 1998, "santos", "rosario", ((1, 0), (0, 0)), None,
     ("https://www.santosfc.com.br/115108-2/",)),
    (CONMEBOL, 1999, 1999, "talleres", "csa", ((2, 4), (3, 0)), None,
     ("https://www.clubtalleres.com.ar/a-23-anos-de-talleres-campeon-de-la-copa-conmebol-99/",)),
    (MERCOSUL, 1998, 1998, "palmeiras", "cruzeiro", ((1, 2), (3, 1), (1, 0)), None,
     ("https://www.palmeiras.com.br/principais_titulos/mercosul/",)),
    (MERCOSUL, 1999, 1999, "flamengo", "palmeiras", ((4, 3), (3, 3)), None,
     ("https://www.flamengo.com.br/es/clube/titulos",
      "https://www.palmeiras.com.br/linha-do-tempo/1991-2000-era-parmalat-e-campeao-do-seculo/")),
    (MERCOSUL, 2000, 2000, "vasco", "palmeiras", ((2, 0), (0, 1), (4, 3)), None,
     ("https://vasco.com.br/vasco/ha-23-anos-vasco-aplicava-a-virada-do-seculo-e-se-sagrava-campeao-da-mercosul/",)),
    (MERCOSUL, 2001, 2002, "san_lorenzo", "flamengo", ((0, 0), (1, 1)), (4, 3),
     ("https://sanlorenzo.com.ar/futbol-profesional/titulos/mercosur-2001",)),
)
EXPECTED = {(CONMEBOL, y) for y in range(1992, 2000)} | {(MERCOSUL, y) for y in range(1998, 2002)}
PLAYOFFS = {(MERCOSUL, 1998), (MERCOSUL, 2000)}


def build_conmebol_mercosul():
    keys = [(r[0], r[1]) for r in FINALS]
    if len(keys) != len(EXPECTED) or set(keys) != EXPECTED:
        raise ValueError("Edições ausentes, duplicadas ou fora do escopo")
    editions = []
    for cup, year, decided, first, second, legs, penalties, primary in FINALS:
        key = cup, year
        a, b = CLUB[first], CLUB[second]
        extra = key in PLAYOFFS
        if (first == second or len(legs) != (3 if extra else 2)
                or not primary or not all(url.startswith("https://") for url in primary)
                or decided != (2002 if key == (MERCOSUL, 2001) else year)
                or any(min(score) < 0 for score in legs)):
            raise ValueError(f"Registro incompatível: {key}")
        gf, ga = map(sum, zip(*legs))
        if extra:
            proper = ((legs[0][0] - legs[0][1]) * (legs[1][0] - legs[1][1]) < 0
                      and legs[2][0] > legs[2][1] and penalties is None)
        elif penalties:
            proper = gf == ga and penalties[0] > penalties[1] >= 0
        else:
            proper = gf > ga
        if not proper:
            raise ValueError(f"Decisão incompatível: {key}")
        editions.append(dict(cup=cup, year=year, decided_year=decided, champion=a[0],
                             runner_up=b[0], brazilian_results=int(a[1]=="BR")+int(b[1]=="BR"),
                             legs=legs, penalties=penalties, third_game=extra,
                             primary=primary, archive=ARCHIVES[cup]))
    return dict(scope="documentary_only", ranking_authorized=False, approved_results=0,
                editions=editions)
