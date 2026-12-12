"""Aceite interno de oito Supercopas com arquivos originais; sem publicação."""
import json
from html import unescape
from pathlib import Path
import re

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .supercopa_brasil_documentary import CBF, RSSSF, build_supercopa_brasil

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_ID = "rsssf-supercopa-brasil-1990-2024"
ARCHIVE = f"docs/evidence/{EVIDENCE_ID}.bin"
DIGEST = "34498a4bb561fd62853b508498ed03cca5a9beba921b8b5f78a7c578cde30213"
EVIDENCE_2025 = "rsssf-supercopa-brasil-2025"
ARCHIVE_2025 = f"docs/evidence/{EVIDENCE_2025}.bin"
DIGEST_2025 = "428f1df877f9f544955f349dbcbeb54d7615e89d5206f7f1324989294dddd694"
HISTORICAL_YEARS = {1990, 1991, *range(2020, 2025)}
YEARS = HISTORICAL_YEARS | {2025}
CLUBS = {
    "Grêmio": ("gremio", "RS"), "Vasco da Gama": ("vasco", "RJ"),
    "Corinthians": ("corinthians", "SP"), "Flamengo": ("flamengo", "RJ"),
    "Athletico-PR": ("athletico_pr", "PR"), "Palmeiras": ("palmeiras", "SP"),
    "Atlético-MG": ("atletico_mg", "MG"), "São Paulo": ("sao_paulo", "SP"),
    "Botafogo": ("botafogo", "RJ"),
}
PRIMARY_OVERRIDES = {
    1990: CBF + "noticias/supercopa/a/cbf-homenageia-gremio-com-trofeu-da-supercopa-do-brasil-de-1990",
    1991: CBF + "noticias/supercopa/a/corinthians-quer-titulo-da-supercopa-rei-superbet-apos-35-anos",
}


def read_archive(raw):
    # A tabela fixa da RSSSF lista primeiro o campeão da liga, não o vencedor desta copa.
    source = raw.decode("latin-1")
    table = re.search(r"<pre>(.*?)</pre>", source, re.I | re.S)
    if not table:
        raise ValueError("Tabela da Supercopa não encontrada")
    rows = {}
    for line in unescape(re.sub(r"<[^>]*>", "", table[1])).splitlines():
        header = re.match(r"^[IVX]+\s+(\d{4})\s+", line)
        if not header:
            continue
        first, second, score, winner = re.split(r"\s{2,}|\t+", line[header.end():], maxsplit=3)
        year = int(header[1])
        match = re.fullmatch(r"(\d-\d(?:, \d-\d)?)(?: \((\d-\d)\)| \[\*\])?", score)
        if winner not in (first, second) or first == second or not match or year in rows:
            raise ValueError("Linha inesperada ou duplicada na Supercopa")
        def pair(text):
            a, b = map(int, text.split("-"))
            return (a, b) if winner == first else (b, a)
        runner = second if winner == first else first
        rows[year] = (winner, runner, tuple(map(pair, match[1].split(", "))),
                      pair(match[2]) if match[2] else None)
    if set(rows) != HISTORICAL_YEARS:
        raise ValueError("Cobertura inesperada no original da Supercopa")
    return rows


def read_archive_2025(raw):
    table = re.search(r"<pre>(.*?)</pre>", raw.decode("utf-8"), re.I | re.S)
    if not table:
        raise ValueError("Ficha da Supercopa de 2025 não encontrada")
    plain = unescape(re.sub(r"<[^>]*>", "", table[1]))
    scores = re.findall(r"^Botafogo/RJ[ \t]+(\d+)-(\d+)[ \t]+Flamengo/RJ[ \t]*\r?$", plain, re.M)
    if len(scores) != 1 or not re.search(
        r"^Flamengo/RJ are champions of Supercopa do Brasil 2025[ \t]*\r?$", plain, re.M
    ):
        raise ValueError("Ficha da Supercopa de 2025 sem resultado único confirmado")
    a, b = map(int, scores[0])
    return ("Flamengo", "Botafogo", ((b, a),), None)


def load_accepted_supercopa_brasil(root=ROOT):
    root = Path(root)
    archived = read_archive((root / ARCHIVE).read_bytes())
    archived[2025] = read_archive_2025((root / ARCHIVE_2025).read_bytes())
    documentary = build_supercopa_brasil()
    if documentary["approved_results"] != 0 or documentary["ranking_authorized"] is not False:
        raise ValueError("O arquivo documental não concede aceite")
    club_rows = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]
    editions, decisions = [], []
    for row in documentary["editions"]:
        year = row["year"]
        if year not in YEARS:
            continue
        champion, runner, legs, penalties = archived[year]
        if (champion, runner, legs, penalties) != (row["champion"], row["runner_up"], row["legs"], row["penalties"]):
            raise ValueError(f"Supercopa {year}: dossier e acervo divergem")
        if row["shared_fixtures_with"] != ("libertadores_1990_group" if year == 1990 else None):
            raise ValueError("Escopo das partidas compartilhadas não preservado")
        eid = f"supercopa:{year}"
        editions.append(Edition(eid, "supercopa", year, "CBF", "BR"))
        for name, role in ((champion, "champion"), (runner, "runner_up")):
            club, state = CLUBS[name]
            display_name = "Vasco" if club == "vasco" else name
            observed = [(c.get("name"), c.get("state")) for c in club_rows if c["id"] == club]
            if observed != [(display_name, state)]:
                raise ValueError(f"Identidade sem vínculo único no catálogo: {name}")
            decisions.append(Decision(f"supercopa-brasil-{year}-{role}-documental-v1", eid, club, role,
                                      EVIDENCE_2025 if year == 2025 else EVIDENCE_ID,
                                      "igfb:validacao-documental-v1", "2026-12-12T16:00:00Z",
                                      f"Resultado da Supercopa doméstica: {PRIMARY_OVERRIDES.get(year, row['source'])}"))
    if {e.year for e in editions} != YEARS or len(editions) != len(YEARS):
        raise ValueError("Aceite não cobre as oito edições arquivadas")
    evidence = [
        Evidence(EVIDENCE_ID, RSSSF, DIGEST, "historical_archive"),
        Evidence(EVIDENCE_2025, "https://rsssfbrasil.com/tablesae/br2025sc.htm", DIGEST_2025, "historical_archive"),
    ]
    return materialize_approved(decisions, editions, evidence, archive_root=(root / ARCHIVE).parent)
