"""Evidência candidata da fase regular da II Copa União de 1988."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import DATE, GAME, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEAR = 1988
EVIDENCE = "rsssf-a-1988"
HASH = "33a66e450bc518f2ea62675769a1fbfb9025cd07b98c90b5bd7ae1ca5dd1e34e"
HEADING = "Brazil 1988 Championship - II Copa União (1st level)"
CONTEMPORARY = "https://placar.com.br/revista/edicao-954/"
ROSTER = re.compile(r"^(\d+)-(.+) \((.+)-([A-Z]{2})\)$")
ROW = re.compile(r"^\d+-(.+?)\s+(\d+)\s+\d+\s+\d+\s*/\s*\d+\s+\d+\s+\d+-\s*\d+")
SHOOTOUT = re.compile(r"^(.+?)\s+\[pen (\d+)-(\d+)\]$")
# Literal do roster, UF, rótulo dos jogos e ID já existente (se conhecido).
CLUBS = (
    ("ESPORTE CLUBE BAHIA", "BA", "Bahia", "bahia"),
    ("ESPORTE CLUBE VITÓRIA", "BA", "Vitória", "vitoria"),
    ("GOIÁS ESPORTE CLUBE", "GO", "Goiás", None),
    ("CLUBE ATLÉTICO MINEIRO", "MG", "Atlético-MG", "atletico_mg"),
    ("CRUZEIRO ESPORTE CLUBE", "MG", "Cruzeiro", "cruzeiro"),
    ("CORITIBA FOOTBALL CLUB", "PR", "Coritiba", "coritiba"),
    ("CLUBE ATLÉTICO PARANAENSE", "PR", "Atlético-PR", "athletico_pr"),
    ("SANTA CRUZ FUTEBOL CLUBE", "PE", "Santa Cruz", None),
    ("SPORT CLUB DO RECIFE", "PE", "Sport", "sport"),
    ("AMÉRICA FUTEBOL CLUBE", "RJ", "América", None),
    ("BANGU ATLÉTICO CLUBE", "RJ", "Bangu", "bangu"),
    ("BOTAFOGO DE FUTEBOL E REGATAS", "RJ", "Botafogo", "botafogo"),
    ("CLUBE DE REGATAS FLAMENGO", "RJ", "Flamengo", "flamengo"),
    ("CLUBE DE REGATAS VASCO DA GAMA", "RJ", "Vasco da Gama", "vasco"),
    ("FLUMINENSE FOOTBALL CLUB", "RJ", "Fluminense", "fluminense"),
    ("GRÊMIO DE FOOTBALL PORTO ALEGRENSE", "RS", "Grêmio", "gremio"),
    ("SPORT CLUB INTERNACIONAL", "RS", "Internacional", "internacional"),
    ("CRICIÚMA ESPORTE CLUBE", "SC", "Criciúma", None),
    ("ASSOCIAÇÃO PORTUGUESA DE DESPORTOS", "SP", "Portuguesa", "portuguesa"),
    ("GUARANI FUTEBOL CLUBE", "SP", "Guarani", "guarani"),
    ("SANTOS FUTEBOL CLUBE", "SP", "Santos", "santos"),
    ("SÃO PAULO FUTEBOL CLUBE", "SP", "São Paulo", "sao_paulo"),
    ("SOCIEDADE ESPORTIVA PALMEIRAS", "SP", "Palmeiras", "palmeiras"),
    ("SPORT CLUB CORINTHIANS PAULISTA", "SP", "Corinthians", "corinthians"),
)


def _fixtures(lines):
    result = []
    date = None
    for line in lines:
        if logged_date := DATE.fullmatch(line):
            date = logged_date[1]
        if game := GAME.fullmatch(line):
            home, away = game[1].strip(), game[4].strip()
            goals = [int(game[2]), int(game[3])]
            shootout = None
            if pens := SHOOTOUT.fullmatch(away):
                away, shootout = pens[1].strip(), [int(pens[2]), int(pens[3])]
            if not date or home == away or (goals[0] == goals[1]) != (shootout is not None):
                raise ValueError("Placar regular ou decisão por pênaltis inválida")
            if shootout is not None and shootout[0] == shootout[1]:
                raise ValueError("Disputa por pênaltis sem vencedor")
            result.append({"source_date": date, "source_fixture": line, "home": home, "away": away,
                           "score_90": goals, "shootout": shootout})
    return result


def _table(lines):
    result = {}
    for line in lines:
        if row := ROW.match(line):
            literal = row[1].strip()
            name = "América" if literal == "América-RJ" else literal
            if name in result:
                raise ValueError("O clube aparece duas vezes na mesma tabela")
            result[name] = {"source_table_name": literal, "source_table_games": int(row[2])}
    return result


def _validate(games, table, expected_count, draws, per_club):
    pairs = {frozenset((game["home"], game["away"])) for game in games}
    counts = Counter(name for game in games for name in (game["home"], game["away"]))
    if (len(pairs) != len(games) or len(games) != expected_count or counts.keys() != table.keys()
            or sum(game["shootout"] is not None for game in games) != draws
            or any(counts[k] != per_club or row["source_table_games"] != counts[k]
                   for k, row in table.items())):
        raise ValueError("Jogos disputados e total por clube divergentes da tabela")


def review_lines(lines, catalog):
    start = lines.index("PARTICIPANTS", lines.index(HEADING))
    phase = lines.index("First Phase", start)
    roster = lines[start + 1:phase]
    if len(roster) != len(CLUBS):
        raise ValueError("Número de participantes na fonte original divergente")
    rows = []
    for number, (raw, (literal, uf, name, cid)) in enumerate(zip(roster, CLUBS), 1):
        item = ROSTER.fullmatch(raw)
        if not item or (int(item[1]), item[2], item[4]) != (number, literal, uf):
            raise ValueError("Identidade de roster divergente")
        if cid and cid not in catalog:
            raise ValueError("ID ausente no catálogo canônico")
        rows.append({"match_name": name, "source_roster": raw, "source_city": item[3], "source_uf": uf,
                     "club_id": cid, "status": "candidate_requires_review", "approved": False})
    first = lines.index("First Stage", phase)
    first_table = lines.index("Tables", first)
    group_a = lines.index("Group A", first_table)
    group_b = lines.index("Group B", group_a)
    second = lines.index("Second Stage", group_b)
    second_a = lines.index("Group A", second)
    second_a_table = lines.index("Table", second_a)
    second_b = lines.index("Group B", second_a_table)
    second_b_table = lines.index("Table", second_b)
    final_table = lines.index("Final Table - First Phase", second_b_table)
    final_end = lines.index("Quarterfinals", final_table)
    tables = (_table(lines[group_a:group_b]), _table(lines[group_b:second]),
              _table(lines[second_a_table:second_b]), _table(lines[second_b_table:final_table]),
              _table(lines[final_table:final_end]))
    a, b, a2, b2, combined = tables
    if (len(a) != 12 or len(b) != 12 or a.keys() & b.keys() or a.keys() != a2.keys()
            or b.keys() != b2.keys() or (a | b).keys() != combined.keys()
            or combined.keys() != {row["match_name"] for row in rows}):
        raise ValueError("Composição dos grupos não coincide ao longo das tabelas")
    stages = {
        "first_stage": _fixtures(lines[first:first_table]),
        "second_group_a": _fixtures(lines[second_a:second_a_table]),
        "second_group_b": _fixtures(lines[second_b:second_b_table]),
    }
    fst, sa, sb = stages.values()
    _validate(fst, a | b, 144, 47, 12)
    _validate(sa, a2, 66, 27, 11)
    _validate(sb, b2, 66, 22, 11)
    if any((g["home"] in a) == (g["away"] in a) for g in fst):
        raise ValueError("Primeira etapa inclui jogo no mesmo grupo")
    _validate(fst + sa + sb, combined, 276, 96, 23)
    for row in rows:
        name = row["match_name"]
        row.update(**combined[name], source_group="A" if name in a else "B",
                   played_witness=next(g for g in fst if name in (g["home"], g["away"])))
    return {"participants": rows, "mapped_count": sum(row["club_id"] is not None for row in rows),
            "candidate_count": len(rows), "phase_fixtures": stages, "numeric_fixtures": 276,
            "shootout_count": 96, "contemporary_context_url": CONTEMPORARY,
            "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [e for e in inventory["evidence"] if e["year"] == YEAR and e["evidence_id"] == EVIDENCE]
    if (len(entries) != 1 or entries[0]["edition_id"] != "brasileirao:1988"
            or entries[0]["file"] != ARCHIVE or entries[0]["source_id"] != EVIDENCE
            or entries[0]["archive_member"] != "br1988.bin" or entries[0]["sha256"] != HASH):
        raise ValueError("Inventário de 1988 divergente")
    validate_evidence_inventory({"schema_version": inventory["schema_version"], "evidence": entries}, root)
    entry = entries[0]
    with ZipFile(root / ARCHIVE) as bundle:
        raw = bundle.read(entry["archive_member"])
    if sha256(raw).hexdigest() != HASH:
        raise ValueError("SHA-256 do membro de 1988 divergente")
    catalog = {row["id"] for row in json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]}
    return {"schema_version": 1, "year": YEAR, "edition_id": entry["edition_id"], "evidence_id": EVIDENCE,
            "source_url": entry["source_url"], "source_heading": HEADING, "archived_sha256": HASH,
            **review_lines(_archive_lines(raw), catalog)}


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
