"""Evidência candidata de participação na primeira divisão de 1989."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import DATE, GAME, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEAR = 1989
EVIDENCE = "rsssf-a-1989"
HASH = "f89e01968e32a3283fce533af630aa9104e5e8c24ea503be74bb9174bc1cbfb8"
HEADING = "1st LEVEL"
REGULATION = "https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22429.pdf#page=43"
GROUP_A_SOURCE = "https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22436.pdf#page=42"
ROSTER = re.compile(r"^(\d+)-(.+) \((.+)-([A-Z]{2})\)$")
ROW = re.compile(r"^\d+-(.+?)\s+(\d+)\s+\d+\s+\d+\s+\d+\s+\d+\s*-")
CLUBS = (
    ("ESPORTE CLUBE BAHIA", "BA", "Bahia", "bahia"),
    ("ESPORTE CLUBE VITÓRIA", "BA", "Vitória", "vitoria"),
    ("GOIÁS ESPORTE CLUBE", "GO", "Goiás", None),
    ("CLUBE ATLÉTICO MINEIRO", "MG", "Atlético-MG", "atletico_mg"),
    ("CRUZEIRO ESPORTE CLUBE", "MG", "Cruzeiro", "cruzeiro"),
    ("CORITIBA FOOTBALL CLUB", "PR", "Coritiba", "coritiba"),
    ("CLUBE ATLÉTICO PARANAENSE", "PR", "Atlético-PR", "athletico_pr"),
    ("CLUBE NÁUTICO CAPIBARIBE", "PE", "Náutico", None),
    ("SPORT CLUB DO RECIFE", "PE", "Sport", "sport"),
    ("BOTAFOGO DE FUTEBOL E REGATAS", "RJ", "Botafogo", "botafogo"),
    ("CLUBE DE REGATAS FLAMENGO", "RJ", "Flamengo", "flamengo"),
    ("CLUBE DE REGATAS VASCO DA GAMA", "RJ", "Vasco da Gama", "vasco"),
    ("FLUMINENSE FOOTBALL CLUB", "RJ", "Fluminense", "fluminense"),
    ("GRÊMIO FOOT-BALL PORTO ALEGRENSE", "RS", "Grêmio", "gremio"),
    ("SPORT CLUB INTERNACIONAL", "RS", "Internacional-RS", "internacional"),
    ("ASSOCIAÇÃO ATLÉTICA INTERNACIONAL", "SP", "Internacional-SP", None),
    ("ASSOCIAÇÃO PORTUGUESA DE DESPORTOS", "SP", "Portuguesa", "portuguesa"),
    ("GUARANI FUTEBOL CLUBE", "SP", "Guarani", "guarani"),
    ("SANTOS FUTEBOL CLUBE", "SP", "Santos", "santos"),
    ("SÃO PAULO FUTEBOL CLUBE", "SP", "São Paulo", "sao_paulo"),
    ("SOCIEDADE ESPORTIVA PALMEIRAS", "SP", "Palmeiras", "palmeiras"),
    ("SPORT CLUB CORINTHIANS PAULISTA", "SP", "Corinthians", "corinthians"),
)



def _phase(lines, table_lines, expected, exceptions):
    table = {}
    for line in table_lines:
        if row := ROW.match(line):
            name = row[1].strip()
            if name in table:
                raise ValueError("Clube duplicado na tabela")
            table[name] = int(row[2])
    date = None
    fixtures = []
    pairs = set()
    count = Counter()
    for line in lines:
        if logged_date := DATE.fullmatch(line):
            date = logged_date[1]
        if game := GAME.fullmatch(line):
            h, a = game[1].strip(), game[4].strip()
            pair = frozenset((h, a))
            if not date or len(pair) != 2 or pair in pairs or not pair <= table.keys():
                raise ValueError("Partida jogada não corresponde à chave")
            pairs.add(pair)
            count.update(pair)
            fixtures.append({"source_date": date, "source_fixture": line, "home": h, "away": a})
    if (len(table) != 11 or len(fixtures) != expected or count.keys() != table.keys()
            or any(table[k] != 10 or count[k] + (k in exceptions) != table[k] for k in table)):
        raise ValueError("Jogos disputados e total da tabela não convergem")
    return table, count, fixtures


def review_lines(lines, catalog):
    start = lines.index("PARTICIPANTS", lines.index(HEADING))
    phase = lines.index("First Phase", start)
    roster = lines[start + 1:phase]
    if len(roster) != len(CLUBS):
        raise ValueError("Número de participantes na lista divergente")
    rows = []
    for nr, (raw, (literal, uf, name, cid)) in enumerate(zip(roster, CLUBS), 1):
        item = ROSTER.fullmatch(raw)
        if not item or (int(item[1]), item[2], item[4]) != (nr, literal, uf) or (cid and cid not in catalog):
            raise ValueError("Identidade literal de roster divergente")
        rows.append({"match_name": name, "source_roster": raw, "source_city": item[3], "source_uf": uf,
                     "club_id": cid, "status": "candidate_requires_review", "approved": False})

    a_tables = lines.index("Tables", phase)
    b = lines.index("Group B", a_tables)
    b_table = lines.index("Table", b)
    phase2 = lines.index("Second Phase", b_table)
    if "Group A" in lines[phase:a_tables + 1] or not ROW.match(lines[a_tables + 1]):
        raise ValueError("Esperava tabela sem cabeçalho literal do primeiro grupo")
    status = [i for i in range(b, b_table) if re.match(r"^Coritiba\s+dns\s+Santos\s+\[awarded 0-1,", lines[i])]
    if len(status) != 1 or lines[status[0] + 4] != "tournament]":
        raise ValueError("Registro administrativo de Coritiba–Santos divergente")
    note = lines[phase2 - 1]
    if not note.startswith("* - Lost 5 points and was eliminated"):
        raise ValueError("Nota administrativa da fonte divergente")
    a, ap, af = _phase(lines[phase + 1:a_tables], lines[a_tables + 1:b], 55, set())
    bt, bp, bf = _phase(lines[b + 1:b_table], lines[b_table + 1:phase2], 54, {"Coritiba", "Santos"})
    if a.keys() & bt.keys() or (a | bt).keys() != {r["match_name"] for r in rows}:
        raise ValueError("As duas chaves não correspondem ao roster")
    for row in rows:
        name = row["match_name"]
        in_a = name in a
        table, actual, fx = (a, ap, af) if in_a else (bt, bp, bf)
        row.update(source_group=None if in_a else "B", derived_group="A" if in_a else "B",
                   source_table_games=table[name], played_games=actual[name],
                   played_witness=next(g for g in fx if name in (g["home"], g["away"])))
    second_or_later = {"source_heading": "Second Phase", "used_for_participation": False}
    admin = {"source_record": " ".join(lines[status[0]:status[0] + 5]), "source_table_note": note,
             "treated_as_played": False}
    return {"participants": rows, "mapped_count": sum(r["club_id"] is not None for r in rows),
            "candidate_count": len(rows), "numeric_fixtures": len(af) + len(bf),
            "group_evidence": {"A": {"source_group": None, "derived_source_url": GROUP_A_SOURCE,
                                    "numeric_fixtures": len(af)},
                               "B": {"source_group": "B", "numeric_fixtures": len(bf)}},
            "context_regulation_url": REGULATION, "administrative_context": admin,
            "later_phases_context": second_or_later, "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [e for e in inventory["evidence"] if e["year"] == YEAR and e["evidence_id"] == EVIDENCE]
    if (len(entries) != 1 or entries[0]["edition_id"] != "brasileirao:1989"
            or entries[0]["file"] != ARCHIVE or entries[0]["source_id"] != EVIDENCE
            or entries[0]["archive_member"] != "br1989.bin" or entries[0]["sha256"] != HASH):
        raise ValueError("Inventário de 1989 divergente")
    validate_evidence_inventory({"schema_version": inventory["schema_version"], "evidence": entries}, root)
    entry = entries[0]
    with ZipFile(root / ARCHIVE) as bundle:
        raw = bundle.read(entry["archive_member"])
    if sha256(raw).hexdigest() != HASH:
        raise ValueError("SHA-256 do membro de 1989 divergente")
    catalog = {row["id"] for row in json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]}
    return {"schema_version": 1, "year": YEAR, "edition_id": entry["edition_id"], "evidence_id": EVIDENCE,
            "source_url": entry["source_url"], "source_heading": HEADING, "archived_sha256": HASH,
            **review_lines(_archive_lines(raw), catalog)}


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))

