"""Conferência das finais únicas da Sul-Americana 2021–25, sem pontuação."""
from hashlib import sha256
from html import unescape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = "docs/evidence/rsssf-sul-americana-finais.bin"
DIGEST = "69047f22b1d0b2036f608be2144a0f83623533cb408212518d01a024ab8fbb8d"
RSSSF = "https://rsssf.org/sacups/sudamcup.html"
CLUBS = {
    "Athletico Paranaense": "athletico_pr", "RB Bragantino": "bragantino",
    "São Paulo": "sao_paulo", "Fortaleza": "fortaleza",
    "Cruzeiro": "cruzeiro", "Atlético Mineiro": "atletico_mg",
}
# Vencedor × vencido. Placar da partida e disputa por pênaltis separados.
FINALS = {
    2021: ("Athletico Paranaense", "RB Bragantino", (1, 0), None, "https://gol.conmebol.com/sudamericana/en/news/red-bull-bragantino-en-la-conmebol-sudamericana-2026-resultados-plantel-y-calendario"),
    2022: ("Independiente del Valle", "São Paulo", (2, 0), None, "https://cdn.conmebol.com/wp-content/uploads/2023/01/Informe-Medico-Antidopaje-2022-POR-CONMEBOL.pdf#page=14"),
    2023: ("LDU (Quito)", "Fortaleza", (1, 1), (4, 3), "https://fortaleza1918.com.br/fortaleza-e-vice-campeao-da-conmebol-sudamericana/"),
    2024: ("Racing Club", "Cruzeiro", (3, 1), None, "https://gol.conmebol.com/sudamericana/pt-br/fixture/view/506"),
    2025: ("Lanús", "Atlético Mineiro", (0, 0), (5, 4), "https://gol.conmebol.com/sudamericana/es/news/lanus-campeon-de-la-conmebol-sudamericana"),
}
ROW = re.compile(r"^(202[1-5]) +(.+?) +([0-9]+)-([0-9]+) +(.+?)(?: +\[([0-9]+)-([0-9]+) pen\])? *$")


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
        if not re.match(r"^202[1-5]\b", line):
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
    if sorted(rows) != list(FINALS):
        raise ValueError("Cobertura de finais incompleta")
    return rows


def build_documentary_finals(root=ROOT):
    rows = decode_finals((Path(root) / ARCHIVE).read_bytes())
    editions = []
    for year, (*result, url) in FINALS.items():
        if rows[year] != tuple(result):
            raise ValueError(f"Fontes divergem na final de {year}")
        winner, runner, score, penalties = result
        if penalties is None and score[0] <= score[1] or penalties is not None and (
            score[0] != score[1] or penalties[0] <= penalties[1]
        ):
            raise ValueError(f"Desempate inconsistente em {year}")
        clubs = [{"club_id": CLUBS[club], "outcome": outcome}
                 for club, outcome in ((winner, "champion"), (runner, "runner_up"))
                 if club in CLUBS]
        editions.append({"year": year, "winner": winner, "runner_up": runner,
                         "score": score, "penalties": penalties, "source_url": url,
                         "brazilian_results": clubs})
    return {"editions": editions, "approved_results": 0, "ranking_authorized": False,
            "brazilian_results_documented": sum(len(e["brazilian_results"]) for e in editions)}
