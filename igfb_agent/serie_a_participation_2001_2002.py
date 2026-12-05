"""Participações candidatas da primeira fase da Série A de 2001 e 2002."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import DATE, GAME, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

HASHES = {
    2001: "dc5ba46cc9b5f3133603d50f9d1d1bb16ddac5e74bb68f7be0d87c88f38b2be7",
    2002: "3d320024f1f90e508a5e235584e90dac5cc2a3daf872e46da36df58bebfa1a63",
}
COUNTS = {2001: (28, 27), 2002: (26, 29)}
PAIR = re.compile(r"(.+? \([^)]+\))\s+(.+? \([^)]+\))")
LOCATION = re.compile(r"(.+) \((?:(.+)-)?([A-Z]{2})\)")
ROW = re.compile(r"^\d+\.(.+?)\s+(\d+)\s+\d+\s+\d+\s+\d+\s+\d+\s*-")
ROUND = re.compile(r"^Round (\d+)$")
VENUE = re.compile(r"^(.+?)\s+\[played in (Joinville|Curitiba|Jundiaí)\]$")
ROSTER_NAMES = {
    "América FC": "América-MG", "Guarani FC": "Guarani", "C Atlético Mineiro": "Atlético-MG",
    "SC Internacional": "Internacional", "C Atlético Paranaense": "Atlético-PR", "EC Juventude": "Juventude",
    "EC Bahia": "Bahia", "SE Palmeiras": "Palmeiras", "Botafogo FR": "Botafogo-RJ",
    "Paraná Clube": "Paraná", "Botafogo FC": "Botafogo-SP", "AA Ponte Preta": "Ponte Preta",
    "SC Corinthians Paulista": "Corinthians", "A Portuguesa de Desportos": "Portuguesa",
    "Coritiba FC": "Coritiba", "Santa Cruz FC": "Santa Cruz", "Cruzeiro EC": "Cruzeiro",
    "Santos FC": "Santos", "CR Flamengo": "Flamengo", "AD São Caetano": "São Caetano",
    "Fluminense FC": "Fluminense", "São Paulo FC": "São Paulo", "SE Gama": "Gama",
    "Sport Club Recife": "Sport", "Goiás EC": "Goiás", "CR Vasco da Gama": "Vasco da Gama",
    "Grêmio FBPA": "Grêmio", "EC Vitória": "Vitória", "Paysandu SC": "Paysandu",
    "Figueirense FC": "Figueirense",
}
CANONICAL = {
    "Atlético-MG": "atletico_mg", "Atlético-PR": "athletico_pr", "Bahia": "bahia", "Botafogo-RJ": "botafogo",
    "Corinthians": "corinthians", "Coritiba": "coritiba", "Cruzeiro": "cruzeiro", "Flamengo": "flamengo",
    "Fluminense": "fluminense", "Grêmio": "gremio", "Guarani": "guarani", "Internacional": "internacional",
    "Juventude": "juventude", "Palmeiras": "palmeiras", "Portuguesa": "portuguesa", "Santos": "santos",
    "Sport": "sport", "São Caetano": "sao_caetano", "São Paulo": "sao_paulo", "Vasco da Gama": "vasco",
    "Vitória": "vitoria",
}
ALIASES = {2001: {"América": "América-MG", "Sport Recife": "Sport"}, 2002: {"Botafogo": "Botafogo-RJ"}}
BOT_ORIGINS = {"Botafogo-RJ": ("Rio de Janeiro", "RJ"), "Botafogo-SP": ("Ribeirão Preto", "SP")}


def _roster(lines, size):
    roster = {}
    if len(lines) * 2 != size:
        raise ValueError("Roster não corresponde ao número esperado de linhas duplas")
    for line in lines:
        pair = PAIR.fullmatch(line)
        if not pair:
            raise ValueError("Linha de roster não tem duas colunas")
        for literal in pair.groups():
            row = LOCATION.fullmatch(literal)
            if not row or row[1] not in ROSTER_NAMES:
                raise ValueError("Identidade literal de roster divergente")
            name = ROSTER_NAMES[row[1]]
            if name in roster or (name in BOT_ORIGINS and row.groups()[1:] != BOT_ORIGINS[name]):
                raise ValueError("Clube repetido ou Botafogo de outra origem")
            roster[name] = {"source_roster": literal, "source_city": row[2], "source_uf": row[3]}
    return roster


def _table(lines, year):
    result = {}
    for line in lines:
        if row := ROW.match(line):
            literal = row[1].strip()
            name = ALIASES[year].get(literal, literal)
            if name in result:
                raise ValueError("Clube repetido na tabela")
            result[name] = (literal, int(row[2]))
    return result


def _fixtures(lines, year, table, expected_blocks):
    pairs = {}
    blocks = []
    sites = []
    day = None
    for line in lines:
        if rd := ROUND.fullmatch(line):
            if int(rd[1]) != len(blocks) + 1:
                raise ValueError("Sequência de rodadas da fonte divergente")
            blocks.append(0)
            day = None
        if stamp := DATE.fullmatch(line):
            day = stamp[1]
        if game := GAME.fullmatch(line):
            home, away = game[1].strip(), game[4].strip()
            site = None
            if venue := VENUE.fullmatch(away):
                if year != 2002:
                    raise ValueError("Local anotado fora da edição esperada")
                away, site = venue.groups()
                sites.append(site)
            key = frozenset(ALIASES[year].get(n, n) for n in (home, away))
            if not day or not blocks or len(key) != 2 or key in pairs or not key <= table.keys():
                raise ValueError(f"Partida repetida, sem data literal ou fora da tabela: {line}")
            pairs[key] = {"source_fixture": line, "source_home_name": home, "source_away_name": away,
                          "source_date": day, "source_numbered_block": len(blocks), "source_played_in": site}
            blocks[-1] += 1
    if (len(blocks) != expected_blocks or any(not n for n in blocks)
            or pairs.keys() != {frozenset(pair) for pair in combinations(table, 2)}
            or sites != (["Joinville", "Curitiba", "Jundiaí"] if year == 2002 else [])):
        raise ValueError("Cobertura de blocos, pares numéricos ou locais anotados divergente")
    return pairs, blocks


def review_lines(lines, year, catalog):
    size, nblocks = COUNTS[year]
    start = lines.index("Participants")
    phase = lines.index("First Phase", start)
    roster = _roster(lines[start + 1:phase], size)
    first = lines.index("Table", phase)
    opening = lines.index("Round 1", first)
    end = next(i for i in range(opening, len(lines)) if lines[i].startswith("Quarterfinals"))
    second = lines.index("Table", opening, end)
    initial = _table(lines[first + 1:opening], year)
    if (len(initial) != size or initial != _table(lines[second + 1:end], year)
            or roster.keys() != initial.keys() or {n for _, n in initial.values()} != {size - 1}):
        raise ValueError("Roster e as duas tabelas da primeira fase não convergem")
    fixtures, blocks = _fixtures(lines[opening:second], year, initial, nblocks)
    counts = Counter(name for pair in fixtures for name in pair)
    participants = []
    for name, (literal, played) in initial.items():
        club_id = CANONICAL.get(name)
        if counts[name] != played or (club_id and club_id not in catalog):
            raise ValueError("Total por clube ou ID existente divergente")
        participants.append({"match_name": name, "club_id": club_id, **roster[name],
                             "source_table_name": literal, "source_table_games": played, "played_games": counts[name],
                             "played_witness": next(value for key, value in fixtures.items() if name in key),
                             "status": "candidate_requires_review", "approved": False})
    return {"participants": participants, "candidate_count": len(participants),
            "mapped_count": sum(r["club_id"] is not None for r in participants),
            "numeric_fixtures": len(fixtures), "source_numbered_blocks": len(blocks),
            "source_block_fixture_counts": blocks, "approved_results": 0, "ranking_authorized": False}


def build_review(year, *, root=ROOT):
    root = Path(root)
    digest, evidence, member = HASHES[year], f"rsssf-a-{year}", f"br{year}.bin"
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [r for r in inventory["evidence"] if r["year"] == year and r["evidence_id"] == evidence]
    if (len(entries) != 1 or entries[0]["edition_id"] != f"brasileirao:{year}" or entries[0]["file"] != ARCHIVE
            or entries[0]["source_id"] != evidence or entries[0]["archive_member"] != member
            or entries[0]["sha256"] != digest):
        raise ValueError("Inventário da edição divergente")
    validate_evidence_inventory({"schema_version": inventory["schema_version"], "evidence": entries}, root)
    entry = entries[0]
    with ZipFile(root / ARCHIVE) as bundle:
        raw = bundle.read(member)
    if sha256(raw).hexdigest() != digest:
        raise ValueError("SHA-256 do membro divergente")
    catalog = {c["id"] for c in json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]}
    return {"schema_version": 1, "year": year, "edition_id": entry["edition_id"], "evidence_id": evidence,
            "source_url": entry["source_url"], "archived_sha256": digest,
            **review_lines(_archive_lines(raw), year, catalog)}


if __name__ == "__main__":
    import sys

    print(json.dumps(build_review(int(sys.argv[1])), ensure_ascii=False, indent=2))
