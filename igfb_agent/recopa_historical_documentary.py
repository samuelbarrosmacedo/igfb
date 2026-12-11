"""Historical Recopa evidence, separated from the modern documentary series."""
from .recopa_finals_documentary import AFA, RSSSF

# AFA edition label, RSSSF cycle, year played, champion, vice, legs, penalties.
# Preserve source labels even when the fixtures occurred in a later year.
PLAYED = (
    (1989, 1988, 1989, "Nacional", "Racing Club", ((1, 0), (0, 0)), None, AFA),
    (1990, 1989, 1990, "Boca Juniors", "Atlético Nacional", ((1, 0),), None, AFA),
    (1992, 1991, 1992, "Colo Colo", "Cruzeiro", ((0, 0),), (5, 4), AFA),
    (1993, 1992, 1993, "São Paulo", "Cruzeiro", ((0, 0), (0, 0)), (4, 2),
     "https://www.saopaulofc.net/campeao-da-recopa-sul-americana-de-1993/"),
    (1994, 1993, 1994, "São Paulo", "Botafogo", ((3, 1),), None,
     "https://www.saopaulofc.net/campeao-da-recopa-sul-americana-de-1994/"),
    (1995, 1994, 1995, "Independiente", "Vélez Sarsfield", ((1, 0),), None, AFA),
    (1996, 1995, 1996, "Grêmio", "Independiente", ((4, 1),), None, AFA),
    (1997, 1996, 1997, "Vélez Sarsfield", "River Plate", ((1, 1),), (4, 2), AFA),
    (1998, 1997, 1999, "Cruzeiro", "River Plate", ((2, 0), (3, 0)), None, AFA),
)


def build_historical_recopa():
    editions = []
    for a, cycle, played_year, winner, runner, legs, pens, source in PLAYED:
        aggregate = tuple(map(sum, zip(*legs)))
        if (winner == runner or (pens is None and aggregate[0] <= aggregate[1])
                or (pens is not None and (aggregate[0] != aggregate[1] or pens[0] <= pens[1]))):
            raise ValueError(f"Resultado histórico incompatível: {a}")
        editions.append(dict(afa_label=a, rsssf_label=cycle, played_year=played_year,
                             champion=winner, runner_up=runner, legs=legs, aggregate=aggregate,
                             penalties=pens, source=source))
    award = dict(afa_label=1991, rsssf_label=1990, champion="Olimpia",
                 runner_up=None, played_year=None, legs=(), aggregate=None,
                 penalties=None, resolution="dual_winner_no_final", source=AFA)
    if sorted([x["afa_label"] for x in editions]+[award["afa_label"]]) != list(range(1989, 1999)):
        raise ValueError("Cobertura histórica da Recopa incompatível")
    return dict(scope="documentary_only", ranking_authorized=False, approved_results=0,
                rsssf=RSSSF, afa=AFA, played_editions=editions, awarded_edition=award)
