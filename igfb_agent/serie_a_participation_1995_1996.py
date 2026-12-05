"""Participações candidatas de 1995 e 1996, sem validar desfechos."""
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
    1995: "acb9a2fa54fa0dff3d41db56bc13f7c0a7dfe878a2cb4d021de64b007d65f76b",
    1996: "49c7c804f998efcc6cc533edd2c781e4f75093199eaf5a7ca950a4ed38b968a5",
}
ROW = re.compile(r"^\d+\.(.+?)\s+(\d+)\s+\d+\s+\d+\s+\d+\s+\d+\s*-")
ROSTER_PAIR = re.compile(r"(.+? \([^)]+\))\s+(.+? \([^)]+\))")
LOCATION = re.compile(r"(.+) \((?:(.+)-)?([A-Z]{2})\)")
INLINE_DATE = re.compile(r"^\[([A-Z][a-z]{2} \d{1,2})\](?:\s+|$)")
CONTEXT_1995 = "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1995/09/DIARIO_DA_MANHA_1995_09_22.pdf#page=16"
CANONICAL = {
    "Atlético-MG": "atletico_mg", "Atlético-PR": "athletico_pr", "Bahia": "bahia",
    "Botafogo": "botafogo", "Bragantino": "bragantino", "Corinthians": "corinthians",
    "Coritiba": "coritiba", "Cruzeiro": "cruzeiro", "Flamengo": "flamengo", "Fluminense": "fluminense",
    "Grêmio": "gremio", "Guarani": "guarani", "Internacional": "internacional", "Juventude": "juventude",
    "Palmeiras": "palmeiras", "Portuguesa": "portuguesa", "Santos": "santos", "Sport": "sport",
    "São Paulo": "sao_paulo", "Vasco da Gama": "vasco", "Vitória": "vitoria",
}
FIXTURE_ALIAS = {
    1995: {"Atlético": "Atlético-MG"},
    1996: {"Atletico MG": "Atlético-MG", "Atletico PR": "Atlético-PR", "Criciuma": "Criciúma",
           "Goias": "Goiás", "Gremio": "Grêmio", "Parana": "Paraná", "Sao Paulo": "São Paulo",
           "Vitoria": "Vitória"},
}
TABLE_ALIAS = {
    1995: {"Sport Recife": "Sport"},
    1996: {"Atlético Mineiro": "Atlético-MG", "Atlético Paranaense": "Atlético-PR",
           "Sport Club Recife": "Sport"},
}
ROSTER_NAMES = {
    "C Atlético Mineiro": "Atlético-MG", "Grêmio FBPA": "Grêmio",
    "C Atlético Paranaense": "Atlético-PR", "Guarani FC": "Guarani",
    "EC Bahia": "Bahia", "SC Internacional": "Internacional",
    "CA Bragantino": "Bragantino", "EC Juventude": "Juventude",
    "Botafogo FR": "Botafogo", "SE Palmeiras": "Palmeiras",
    "SC Corinthians Paulista": "Corinthians", "Paraná Clube": "Paraná",
    "Coritiba FC": "Coritiba", "A Portuguesa de Desportos": "Portuguesa",
    "Criciúma EC": "Criciúma", "Santos FC": "Santos",
    "Cruzeiro EC": "Cruzeiro", "São Paulo FC": "São Paulo",
    "CR Flamengo": "Flamengo", "Sport Club do Recife": "Sport",
    "Fluminense FC": "Fluminense", "CR Vasco da Gama": "Vasco da Gama",
    "Goiás EC": "Goiás", "EC Vitória": "Vitória",
}
VENUE_1995 = {"[played in Fortaleza]", "[played in Cariacica]"}
TAILS_1996 = {
    "Fluminense     2-3 Atletico PR     [Nov 10] [following the disturbances after": "[following the disturbances after",
    "Guarani        0-1 Portuguesa                the match, Fluminense have been": "the match, Fluminense have been",
    "Santos         1-0 Vitoria                   condemned to play its next 5 home": "condemned to play its next 5 home",
    "Bahia          4-2 Bragantino      [Nov 10]  matches in other stadiums]": "matches in other stadiums]",
}


def _table(lines, year):
    result = {}
    for line in lines:
        if row := ROW.match(line):
            label = row[1].strip()
            name = TABLE_ALIAS[year].get(label, label)
            if name in result:
                raise ValueError("Clube duplicado na tabela")
            result[name] = (label, int(row[2]))
    return result


def _fixtures(lines, table, year, count_per_club):
    pairs = {}
    dates_missing = 0
    headed_day = None
    round_no = 0
    rounds = []
    round_heading = None
    observed_tail = set()
    for line in lines:
        if head := DATE.fullmatch(line):
            headed_day = head[1]
        if year == 1996 and (round_line := re.fullmatch(r"Round (\d+)(?: \[[^\]]+\])?", line)):
            round_no += 1
            if int(round_line[1]) != round_no:
                raise ValueError("Numeração de rodada divergente")
            rounds.append([])
            round_heading = line
        if game := GAME.fullmatch(line):
            home, away = game[1].strip(), game[4].strip()
            if line in TAILS_1996 and year == 1996:
                away = away.removesuffix(TAILS_1996[line]).rstrip()
                observed_tail.add(line)
            pieces = re.split(r"\s+(?=\[)", away, maxsplit=1)
            away, suffix = pieces[0].strip(), pieces[1] if len(pieces) == 2 else ""
            day = headed_day if year == 1995 else None
            if year == 1995 and suffix and suffix not in VENUE_1995:
                raise ValueError("Anotação de partida de 1995 não reconhecida")
            if year == 1996 and suffix:
                match = INLINE_DATE.match(suffix)
                if not match or match[0].strip() != suffix:
                    raise ValueError("Data de partida de 1996 não reconhecida")
                day = match[1]
            left, right = (FIXTURE_ALIAS[year].get(n, n) for n in (home, away))
            key = frozenset((left, right))
            if len(key) != 2 or key in pairs or not key <= table.keys() or (year == 1995 and day is None):
                raise ValueError("Par repetido, fora da tabela ou sem marcador obrigatório")
            if year == 1996:
                if not rounds:
                    raise ValueError("Partida sem rodada literal")
                rounds[-1].extend(key)
            dates_missing += day is None
            pairs[key] = {"fixture_home_name": home, "fixture_away_name": away, "source_date": day,
                          "source_round": round_no or None, "source_round_heading": round_heading, "source_fixture": line}
    counts = Counter(name for key in pairs for name in key)
    if (pairs.keys() != {frozenset(p) for p in combinations(table, 2)}
            or any(counts[name] != played or played != count_per_club for name, (_, played) in table.items())
            or (year == 1996 and (len(rounds) != 23 or any(len(r) != 24 or set(r) != table.keys() for r in rounds)
                                  or observed_tail != TAILS_1996.keys()))):
        raise ValueError("Cobertura de jogos, rodadas ou tabelas divergente")
    return pairs, dates_missing


def _rows(table, fixtures, roster, group, catalog):
    result = []
    for name, (literal, played) in table.items():
        raw, city, uf = roster.get(name, (None, None, None))
        cid = CANONICAL.get(name)
        if cid is not None and cid not in catalog:
            raise ValueError("ID canônico não reconhecido")
        result.append({"match_name": name, "club_id": cid, "raw_roster_present": name in roster,
                       "source_roster": raw, "source_city": city, "source_uf": uf, "source_group": group,
                       "source_table_name": literal, "source_table_games": played, "played_games": played,
                       "played_witness": next(v for k, v in fixtures.items() if name in k),
                       "status": "candidate_requires_review", "approved": False})
    return result


def review_lines(lines, year, catalog):
    rows = []
    evidence = {}
    if year == 1995:
        heading = lines.index("Brazil 1995 Championship (Série A)")
        first = lines.index("First Phase", heading)
        stage = lines.index("First Stage", first)
        start_a = lines.index("Group A", stage)
        start_b = lines.index("Group B", start_a)
        stop = lines.index("Second Stage", start_b)
        if lines[heading + 1:first]:
            raise ValueError("Cabeçalho/lista antes da fase divergiu")
        for group, start, end in (("A", start_a, start_b), ("B", start_b, stop)):
            table_start = lines.index("Table", start, end)
            table = _table(lines[table_start + 1:end], year)
            if len(table) != 12:
                raise ValueError("Chave de 1995 não tem 12 clubes")
            fx, missing = _fixtures(lines[start + 1:table_start], table, year, 11)
            rows.extend(_rows(table, fx, {}, group, catalog))
            evidence[group] = {"numeric_fixtures": len(fx), "dates_missing": missing}
    elif year == 1996:
        start = lines.index("Participants")
        phase = lines.index("First Phase:", start)
        roster = {}
        if phase - start != 13:
            raise ValueError("Roster não contém 12 linhas de duas colunas")
        for line in lines[start + 1:phase]:
            pair = ROSTER_PAIR.fullmatch(line)
            if not pair:
                raise ValueError("Linha de roster sem duas colunas")
            for literal in pair.groups():
                location = LOCATION.fullmatch(literal)
                if not location or location[1] not in ROSTER_NAMES:
                    raise ValueError("Identidade literal do roster divergente")
                name = ROSTER_NAMES[location[1]]
                if name in roster:
                    raise ValueError("Roster duplicado")
                roster[name] = (literal, location[2], location[3])
        first_table = lines.index("Table:", phase)
        first_round = lines.index("Round 1", first_table)
        end_table = lines.index("Table:", first_round)
        end = next(i for i in range(end_table, len(lines)) if lines[i].startswith("Quarterfinals ("))
        first = _table(lines[first_table + 1:first_round], year)
        last = _table(lines[end_table + 1:end], year)
        if len(first) != 24 or first != last or roster.keys() != first.keys():
            raise ValueError("Roster e as duas cópias da tabela de 1996 divergem")
        fx, missing = _fixtures(lines[first_round:end_table], first, year, 23)
        rows = _rows(first, fx, roster, None, catalog)
        evidence["first_phase"] = {"numeric_fixtures": len(fx), "dates_missing": missing,
                                   "repeated_table_checked": True}
    else:
        raise ValueError("Edição fora deste piloto")
    if len(rows) != 24 or len({r["match_name"] for r in rows}) != len(rows):
        raise ValueError("Identidades de edição duplicadas ou incompletas")
    return {"participants": rows, "candidate_count": len(rows),
            "mapped_count": sum(r["club_id"] is not None for r in rows),
            "numeric_fixtures": sum(x["numeric_fixtures"] for x in evidence.values()),
            "phase_evidence": evidence, "approved_results": 0, "ranking_authorized": False}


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
            **({"source_alias_url": CONTEXT_1995} if year == 1995 else {}),
            **review_lines(_archive_lines(raw), year, catalog)}


if __name__ == "__main__":
    import sys

    print(json.dumps(build_review(int(sys.argv[1])), ensure_ascii=False, indent=2))
