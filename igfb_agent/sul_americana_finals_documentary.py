"""Conferência das finais disputadas da Sul-Americana até 2025, sem pontuação."""
from hashlib import sha256
from html import unescape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = "docs/evidence/rsssf-sul-americana-finais.bin"
DIGEST = "69047f22b1d0b2036f608be2144a0f83623533cb408212518d01a024ab8fbb8d"
RSSSF = "https://rsssf.org/sacups/sudamcup.html"
CLUBS = {
    "Internacional (PA)": "internacional", "Fluminense": "fluminense",
    "Goiás": "goias", "Ponte Preta": "ponte_preta",
    "Athletico Paranaense": "athletico_pr", "RB Bragantino": "bragantino",
    "São Paulo": "sao_paulo", "Fortaleza": "fortaleza",
    "Flamengo": "flamengo", "Cruzeiro": "cruzeiro", "Atlético Mineiro": "atletico_mg",
}
# Vencedor × vencido. Placar da partida e disputa por pênaltis separados.
# Algumas linhas da RSSSF começam pelo vice ou têm a volta primeiro.
AFA = "https://www.afa.com.ar/a/posts/todos-los-campeoes-argentinos-de-la-copa-sudamericana-"
CONMEBOL_HISTORY = "https://cdn.conmebol.com/wp-content/uploads/documents/SUDAMERICANA-2020.pdf#page=21"
AWAY_GOALS_FINAL_2007 = (3, 2)
TWO_LEGS = {
    2002: ("San Lorenzo", "Atlético Nacional", ((4, 0), (0, 0)), None, AFA),
    2003: ("Cienciano", "River Plate", ((3, 3), (1, 0)), None, CONMEBOL_HISTORY),
    2004: ("Boca Juniors", "Bolívar", ((0, 1), (2, 0)), None, AFA),
    2005: ("Boca Juniors", "Pumas UNAM", ((1, 1), (1, 1)), (4, 3),
           "https://www.bocajuniors.com.ar/copas/copa-sudamericana"),
    2006: ("Pachuca", "Colo Colo", ((1, 1), (2, 1)), None, CONMEBOL_HISTORY),
    2007: ("Arsenal", "América (Cd. México)", ((3, 2), (1, 2)), None, AFA),
    2008: ("Internacional (PA)", "Estudiantes (LP)", ((1, 0), (1, 1)), None,
           "https://internacional.com.br/clube/titulos/campeao-invicto-da-copa-sul-americana"),
    2009: ("LDU (Quito)", "Fluminense", ((5, 1), (0, 3)), None,
           "https://www.fluminense.com.br/noticia/meia-marquinho-recorda-atmosfera-sensacional-no-ultimo-jogo-com-ldu"),
    2010: ("Independiente", "Goiás", ((0, 2), (3, 1)), (5, 3),
           "https://antigo.goiasec.com.br/o-clube/goias-esporte-clube/apresentacao/"),
    2011: ("Universidad de Chile", "LDU (Quito)", ((1, 0), (3, 0)), None, CONMEBOL_HISTORY),
    2013: ("Lanús", "Ponte Preta", ((1, 1), (2, 0)), None,
           "https://www.conmebol.com/wp-content/uploads/documents/SUDAMERICANA-2020-port.pdf#page=21"),
    2014: ("River Plate", "Atlético Nacional", ((1, 1), (2, 0)), None, AFA),
    2015: ("Ind. Santa Fe", "Huracan (Bs. Aires)", ((0, 0), (0, 0)), (3, 1), CONMEBOL_HISTORY),
    2017: ("Independiente", "Flamengo", ((2, 1), (1, 1)), None,
           "https://cdn.conmebol.com/wp-content/uploads/documents/SUDAMERICANA-2020.pdf#page=22"),
    2018: ("Athletico Paranaense", "Junior (Barranquilla)", ((1, 1), (1, 1)), (4, 3),
           "https://gol.conmebol.com/sudamericana/es/news/barranquilla-sede-de-la-final-de-la-conmebol-sudamericana-2026"),
}
FINALS = {
    2019: ("Independiente del Valle", "Colón (Santa Fe)", (3, 1), None, "https://gol.conmebol.com/libertadores/es/news/independiente-del-valle-avisa-elimino-a-tolima-y-va-por-el-campeon-defensor-en-cuartos"),
    2020: ("Defensa y Justicia", "Lanús", (3, 0), None, "https://gol.conmebol.com/libertadores/es/news/la-formula-de-lanus-para-sonar-con-la-gloria-eterna"),
    2021: ("Athletico Paranaense", "RB Bragantino", (1, 0), None, "https://gol.conmebol.com/sudamericana/en/news/red-bull-bragantino-en-la-conmebol-sudamericana-2026-resultados-plantel-y-calendario"),
    2022: ("Independiente del Valle", "São Paulo", (2, 0), None, "https://cdn.conmebol.com/wp-content/uploads/2023/01/Informe-Medico-Antidopaje-2022-POR-CONMEBOL.pdf#page=14"),
    2023: ("LDU (Quito)", "Fortaleza", (1, 1), (4, 3), "https://fortaleza1918.com.br/fortaleza-e-vice-campeao-da-conmebol-sudamericana/"),
    2024: ("Racing Club", "Cruzeiro", (3, 1), None, "https://gol.conmebol.com/sudamericana/pt-br/fixture/view/506"),
    2025: ("Lanús", "Atlético Mineiro", (0, 0), (5, 4), "https://gol.conmebol.com/sudamericana/es/news/lanus-campeon-de-la-conmebol-sudamericana"),
}
ROW = re.compile(r"^(2019|202[0-5]) +(.+?) +([0-9]+)-([0-9]+) +(.+?)(?: +\[([0-9]+)-([0-9]+) pen\])? *$")


TIE_ROW = re.compile(
    r"^(\d{4}) +(.+?) +(\d+)-(\d+) +(\d+)-(\d+) +(.+?)(?: +\[(\d+)-(\d+) pen\])? *$"
)
YEARS = tuple(sorted(TWO_LEGS.keys() | FINALS.keys()))


def decode_finals(raw):
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Hash do acervo da Sul-Americana diverge")
    html = raw.decode("latin-1")
    if "Author: Karel Stokkermans" not in html or "free to copy this document" not in html:
        raise ValueError("Atribuição ou permissão do acervo não localizada")
    section = html.split("<h4>Finals</h4>", 1)[1].split("</pre>", 1)[0]
    rows = {}
    for line in section.splitlines():
        line = unescape(re.sub(r"<[^>]*>", "", line)).strip()
        year_prefix = re.match(r"^(\d{4})\b", line)
        if year_prefix and int(year_prefix[1]) in TWO_LEGS:
            match = TIE_ROW.fullmatch(line)
            if not match:
                raise ValueError(f"Final de ida e volta ambígua: {line}")
            year, first, g1, a1, g2, a2, second, p1, p2 = match.groups()
            year = int(year)
            if year in rows:
                raise ValueError(f"Final duplicada: {year}")
            legs = ((int(g1), int(a1)), (int(g2), int(a2)))
            pens = (int(p1), int(p2)) if p1 is not None else None
            if year == 2008:
                # O resumo lista a volta primeiro; a ficha do Inter confirma a ordem.
                legs = legs[::-1]
            if year in {2007, 2010, 2011, 2013, 2014, 2015, 2018}:
                first, second = second, first
                legs = tuple((b, a) for a, b in legs)
                pens = pens[::-1] if pens is not None else None
            rows[year] = (first, second, legs, pens)
            continue
        if not re.match(r"^(2019|202[0-5])\b", line):
            continue
        match = ROW.fullmatch(line)
        if not match:
            raise ValueError(f"Linha ambígua no acervo: {line}")
        year, winner, goals_for, goals_against, runner, pen_for, pen_against = match.groups()
        year = int(year)
        if year in rows:
            raise ValueError(f"Final duplicada: {year}")
        pens = (int(pen_for), int(pen_against)) if pen_for is not None else None
        rows[year] = (winner, runner, (int(goals_for), int(goals_against)), pens)
    if tuple(sorted(rows)) != YEARS:
        raise ValueError("Cobertura de finais incompleta")
    return rows


def build_documentary_finals(root=ROOT):
    rows = decode_finals((Path(root) / ARCHIVE).read_bytes())
    editions = []
    for year, (*result, url) in (TWO_LEGS | FINALS).items():
        if rows[year] != tuple(result):
            raise ValueError(f"Fontes divergem na final de {year}")
        winner, runner, score, penalties = result
        legs = score if year in TWO_LEGS else None
        if legs is not None:
            score = tuple(sum(goals) for goals in zip(*legs))
        away_goals = None
        if year == 2007:
            # AFA registra a ida na casa do América e a volta na Argentina.
            away_goals = (legs[0][0], legs[1][1])
            valid = score == (4, 4) and penalties is None and away_goals == AWAY_GOALS_FINAL_2007
        elif penalties is not None:
            valid = score[0] == score[1] and penalties[0] > penalties[1]
        else:
            valid = score[0] > score[1]
        if not valid:
            raise ValueError(f"Desempate inconsistente em {year}")
        clubs = [{"club_id": CLUBS[club], "outcome": outcome,
                  "identity_scope": "documentary_only" if club == "Ponte Preta" else "catalog"}
                 for club, outcome in ((winner, "champion"), (runner, "runner_up"))
                 if club in CLUBS]
        editions.append({"year": year, "winner": winner, "runner_up": runner,
                         "score": score, "legs": legs, "penalties": penalties,
                         "away_goals": away_goals, "source_url": url,
                         "brazilian_results": clubs})
    return {"editions": editions, "approved_results": 0, "ranking_authorized": False,
            "brazilian_results_documented": sum(len(e["brazilian_results"]) for e in editions)}
