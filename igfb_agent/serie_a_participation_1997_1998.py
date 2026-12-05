"""Participações candidatas da etapa inicial de 1997 e 1998."""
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
    1997: "889fa65d3ca0741d74f08858b671c077feb82f3c1a5419d6af86442b1f176ece",
    1998: "8eca7b274694553701d50473792f5e26a248c2faad04bd75dfce8df249fb0cb1",
}
SIZES = {1997: 26, 1998: 24}
ROW = re.compile(r"^\d+\.(.+?)\s+(\d+)\s+\d+\s+\d+\s+\d+\s+\d+\s*-")
ROSTER = re.compile(r"^(.+) \(([^)]+)\)\s+-\s+(.+?)\s+-\s+.+$")
ROUND = re.compile(r"^Round (\d+)(?: \[[^\]]+\])?$")
INLINE_DATE = re.compile(r"^(.+?)\s+\[([A-Z][a-z]{2} \d{1,2})\]$")
MOVED = re.compile(r"^Moved Matches \[([A-Z][a-z]{2} \d{1,2})\]$")
STATE_UF = {
    "Bahia": "BA", "Goiás": "GO", "Minas Gerais": "MG", "Paraná": "PR", "Pernambuco": "PE",
    "Rio de Janeiro": "RJ", "Rio Grande do Norte": "RN", "Rio Grande do Sul": "RS",
    "Santa Catarina": "SC", "São Paulo": "SP",
}
SHARED_ALIAS = {
    "Atletico/MG": "Atlético/MG", "Atletico/PR": "Atlético/PR", "Criciuma": "Criciúma",
    "Goias": "Goiás", "Gremio": "Grêmio", "Parana": "Paraná", "Sao Paulo": "São Paulo",
    "Uniao Sao Joao": "União São João", "Vitoria": "Vitória", "Vasco": "Vasco da Gama",
    "America/RN": "América/RN",
}
EDITION_ALIAS = {
    1997: {"America": "América/RN"},
    1998: {"Atletico-MG": "Atlético/MG", "Atletico-PR": "Atlético/PR", "America/MG": "América/MG",
           "America-MG": "América/MG", "America-RN": "América/RN", "Brangantino": "Bragantino"},
}
ROSTER_NAMES = {
    ("AMÉRICA", "Natal", "Rio Grande do Norte"): "América/RN",
    ("ATLÉTICO", "Belo Horizonte", "Minas Gerais"): "Atlético/MG",
    ("ATLÉTICO PARANAENSE", "Curitiba", "Paraná"): "Atlético/PR",
    ("VASCO", "Rio de Janeiro", "Rio de Janeiro"): "Vasco da Gama",
}
COMMON_ROSTER = {
    "BAHIA": "Bahia", "BOTAFOGO": "Botafogo", "BRAGANTINO": "Bragantino", "CORINTHIANS": "Corinthians",
    "CORITIBA": "Coritiba", "CRICIÚMA": "Criciúma", "CRUZEIRO": "Cruzeiro", "FLAMENGO": "Flamengo",
    "FLUMINENSE": "Fluminense", "GOIÁS": "Goiás", "GRÊMIO": "Grêmio", "GUARANI": "Guarani",
    "INTERNACIONAL": "Internacional", "JUVENTUDE": "Juventude", "PALMEIRAS": "Palmeiras",
    "PARANÁ": "Paraná", "PORTUGUESA": "Portuguesa", "SANTOS": "Santos", "SÃO PAULO": "São Paulo",
    "SPORT": "Sport", "UNIÃO SÃO JOÃO": "União São João", "VITÓRIA": "Vitória",
}
CANONICAL = {
    "Atlético/MG": "atletico_mg", "Atlético/PR": "athletico_pr", "Bahia": "bahia", "Botafogo": "botafogo",
    "Bragantino": "bragantino", "Corinthians": "corinthians", "Coritiba": "coritiba", "Cruzeiro": "cruzeiro",
    "Flamengo": "flamengo", "Fluminense": "fluminense", "Grêmio": "gremio", "Guarani": "guarani",
    "Internacional": "internacional", "Juventude": "juventude", "Palmeiras": "palmeiras",
    "Portuguesa": "portuguesa", "Santos": "santos", "Sport": "sport", "São Paulo": "sao_paulo",
    "Vasco da Gama": "vasco", "Vitória": "vitoria",
}


def _table(lines):
    result = {}
    for line in lines:
        if row := ROW.match(line):
            name = row[1].strip()
            if name in result:
                raise ValueError("Clube repetido na tabela")
            result[name] = int(row[2])
    return result


def _roster(lines):
    result = {}
    for line in lines:
        row = ROSTER.fullmatch(line)
        if not row or row[3] not in STATE_UF:
            raise ValueError("Linha do roster sem origem explícita")
        alias = ROSTER_NAMES.get(row.groups(), COMMON_ROSTER.get(row[1]))
        if not alias or alias in result:
            raise ValueError("Nome de roster desconhecido ou duplicado")
        result[alias] = {"source_roster": line[:row.end(3)].rstrip(),
                         "source_city": row[2], "source_state_literal": row[3], "source_uf": STATE_UF[row[3]]}
    return result


def _fixtures(lines, year, table):
    pairs = {}
    dates_missing = 0
    round_head = None
    day = None
    rounds = []
    alias = SHARED_ALIAS | EDITION_ALIAS[year]
    numbered_count = 0
    for line in lines:
        if round_match := ROUND.fullmatch(line):
            numbered_count += 1
            if int(round_match[1]) != numbered_count + (year == 1998):
                raise ValueError("Sequência de rodadas divergente")
            rounds.append([])
            round_head = line
            day = None
        if moved := MOVED.fullmatch(line):
            round_head = line
            day = moved[1]
        if marker := DATE.fullmatch(line):
            day = marker[1]
        if game := GAME.fullmatch(line):
            home, away = game[1].strip(), game[4].strip()
            explicit = day
            if inline := INLINE_DATE.fullmatch(away):
                away, explicit = inline.groups()
            key = frozenset(alias.get(n, n) for n in (home, away))
            if len(key) != 2 or key in pairs or not key <= table.keys():
                raise ValueError(f"Par fora da tabela, repetido ou desconhecido: {line}")
            if year == 1997:
                if not rounds:
                    raise ValueError("Partida de 1997 sem rodada literal")
                rounds[-1].extend(key)
            dates_missing += explicit is None
            pairs[key] = {"source_fixture": line, "source_home_name": home, "source_away_name": away,
                          "source_date": explicit, "source_round_heading": round_head}
    if pairs.keys() != {frozenset(p) for p in combinations(table, 2)}:
        raise ValueError("Faltam pares numéricos na primeira etapa")
    if year == 1997 and (len(rounds) != 25 or any(not r for r in rounds)):
        raise ValueError("Cobertura das rodadas de 1997 divergente")
    if year == 1998 and numbered_count != 22:
        raise ValueError("Esperavam-se 22 cabeçalhos literais, de Round 2 a Round 23")
    return pairs, dates_missing, numbered_count, [len(r) // 2 for r in rounds] if year == 1997 else None


def review_lines(lines, year, catalog):
    size = SIZES[year]
    if year == 1997:
        team_header = next(i for i, l in enumerate(lines) if l.startswith("Teams (City)"))
        phase = lines.index("First Stage:", team_header)
        roster = _roster(lines[team_header + 1:phase])
        start_table = lines.index("Table:", phase)
        begin = next(i for i in range(start_table, len(lines)) if lines[i].startswith("Round 1 "))
        limit = lines.index("Second Stage:", begin)
    else:
        roster = {}
        title = lines.index("Brazil 1998 Championship")
        start_table = lines.index("Table:", title)
        begin = lines.index("[Jul 25]", start_table)
        limit = lines.index("Championship Playoff", begin)
    end_table = lines.index("Table:", begin, limit)
    initial = _table(lines[start_table + 1:begin])
    final = _table(lines[end_table + 1:limit])
    if (len(initial) != size or initial != final or set(initial.values()) != {size - 1}
            or (year == 1997 and roster.keys() != initial.keys())):
        raise ValueError("As tabelas da etapa inicial ou o roster não convergem")
    fixtures, missing, numbered, block_counts = _fixtures(lines[begin:end_table], year, initial)
    counts = Counter(n for pair in fixtures for n in pair)
    if dict(counts) != initial:
        raise ValueError("Contagem da tabela diverge das partidas")
    participants = []
    for name in initial:
        cid = CANONICAL.get(name)
        if cid is not None and cid not in catalog:
            raise ValueError("ID fora do catálogo")
        empty = dict.fromkeys(("source_roster", "source_city", "source_state_literal", "source_uf"))
        participants.append({"match_name": name, "club_id": cid, "raw_roster_present": name in roster,
                             **roster.get(name, empty), "source_table_name": name, "source_table_games": initial[name],
                             "played_games": counts[name],
                             "played_witness": next(v for key, v in fixtures.items() if name in key),
                             "status": "candidate_requires_review", "approved": False})
    return {"participants": participants, "candidate_count": len(participants),
            "mapped_count": sum(row["club_id"] is not None for row in participants),
            "numeric_fixtures": len(fixtures), "dates_missing": missing,
            "source_numbered_rounds": numbered, "source_block_fixture_counts_1997": block_counts,
            "approved_results": 0, "ranking_authorized": False}


def build_review(year, *, root=ROOT):
    root = Path(root)
    digest = HASHES[year]
    evidence = f"rsssf-a-{year}"
    member = f"br{year}.bin"
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [e for e in inventory["evidence"] if e["year"] == year and e["evidence_id"] == evidence]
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
