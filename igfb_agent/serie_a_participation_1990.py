"""Evidência de participações na primeira fase da Série A de 1990."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import DATE, GAME, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEAR = 1990
EVIDENCE = "rsssf-a-1990"
HASH = "796407bd3df7efed70d5d14b78d8e33584cb39d7bcb7717248c3b3775436400a"
HEADING = "First Level Série A"
ROSTER = re.compile(r"^(.+) \((.+)-([A-Z]{2})\)$")
ROW = re.compile(r"^\d+-(.+?)\s+(\d+)\s+\d+\s+\d+\s+\d+\s+\d+\s*-")
ROUND = re.compile(r"^Round (\d+)$")
# Ligações literais do roster desta edição, sem novos IDs no catálogo.
CLUBS = (
    ("Esporte Clube BAHIA", "BA", "Bahia", "bahia"),
    ("Esporte Clube VITÓRIA", "BA", "Vitória", "vitoria"),
    ("Esporte Clube GOIÁS", "GO", "Goiás", None),
    ("Clube ATLÉTICO Mineiro", "MG", "Atlético-MG", "atletico_mg"),
    ("CRUZEIRO Esporte Clube", "MG", "Cruzeiro", "cruzeiro"),
    ("Clube NÁUTICO Capibaribe", "PE", "Náutico", None),
    ("BOTAFOGO de Futebol and Regatas", "RJ", "Botafogo", "botafogo"),
    ("Clube de Regatas FLAMENGO", "RJ", "Flamengo", "flamengo"),
    ("FLUMINENSE Football Club", "RJ", "Fluminense", "fluminense"),
    ("Clube de Regatas VASCO DA GAMA", "RJ", "Vasco da Gama", "vasco"),
    ("GRÊMIO Foot-Ball Porto Alegrense", "RS", "Grêmio", "gremio"),
    ("Sport Club INTERNACIONAL", "RS", "Internacional-RS", "internacional"),
    ("Clube Atlético BRAGANTINO", "SP", "Bragantino", "bragantino"),
    ("Sport Club CORINTHIANS Paulista", "SP", "Corinthians", "corinthians"),
    ("Associação Atlética INTERNACIONAL", "SP", "Internacional-SP", None),
    ("Sociedade Esportiva PALMEIRAS", "SP", "Palmeiras", "palmeiras"),
    ("Associação PORTUGUESA de Desportos", "SP", "Portuguesa", "portuguesa"),
    ("SANTOS Futebol Clube", "SP", "Santos", "santos"),
    ("SÃO JOSÉ Esporte Clube", "SP", "São José", None),
    ("SÃO PAULO Futebol Clube", "SP", "São Paulo", "sao_paulo"),
)


def _table(lines):
    rows = {}
    for line in lines:
        if row := ROW.match(line):
            name = row[1].strip()
            if name in rows:
                raise ValueError("Clube repetido na tabela")
            rows[name] = int(row[2])
    return rows


def _fixtures(lines, expected_blocks, block_size, accepted, numbered):
    fixtures = []
    pairs = set()
    count = Counter()
    blocks = []
    day = None
    for line in lines:
        match = ROUND.fullmatch(line)
        if (match and numbered) or (line == "Group B" and not numbered):
            if numbered and int(match[1]) != len(blocks) + 1:
                raise ValueError("Numeração de rodada divergente")
            blocks.append(0)
            day = None
        elif match or line in ("Group A", "Group B"):
            raise ValueError("Marcador de bloco divergente")
        if date := DATE.fullmatch(line):
            day = date[1]
        if game := GAME.fullmatch(line):
            home, away = game[1].strip(), game[4].strip()
            pair = frozenset((home, away))
            if not day or not blocks or len(pair) != 2 or pair in pairs or not accepted(home, away):
                raise ValueError("Partida sem data, duplicada ou fora da chave")
            pairs.add(pair)
            blocks[-1] += 1
            count.update(pair)
            fixtures.append({"source_date": day, "source_fixture": line, "home": home, "away": away})
    if blocks != [block_size] * expected_blocks:
        raise ValueError("Número de blocos ou cobertura por bloco divergente")
    return fixtures, count, pairs


def review_lines(lines, catalog):
    roster_start = lines.index("Participants", lines.index(HEADING))
    phase = lines.index("First Phase", roster_start)
    roster = lines[roster_start + 1:phase]
    if len(roster) != len(CLUBS):
        raise ValueError("Roster divergente")
    participants = []
    for raw, (literal, uf, name, cid) in zip(roster, CLUBS):
        item = ROSTER.fullmatch(raw)
        if not item or (item[1], item[3]) != (literal, uf) or (cid and cid not in catalog):
            raise ValueError("Identidade literal do roster divergente")
        participants.append({"match_name": name, "source_roster": raw, "source_city": item[2],
                             "source_uf": uf, "club_id": cid, "status": "candidate_requires_review",
                             "approved": False})

    fst = lines.index("Groups A and B", phase)
    tab = lines.index("Tables", fst)
    heading_a = lines.index("Group A", tab)
    heading_b = lines.index("Group B", heading_a)
    snd = lines.index("Second Stage", heading_b)
    a_start = lines.index("Group A", snd)
    a_tab = lines.index("Table", a_start)
    b_start = lines.index("Group B", a_tab)
    b_tab = lines.index("Table", b_start)
    combined = lines.index("First Phase - Final Table", b_tab)
    end = next(i for i in range(combined + 1, len(lines)) if lines[i].startswith("* - Qualified"))
    a, b, a2, b2, totals = map(_table, (lines[heading_a + 1:heading_b], lines[heading_b + 1:snd],
                                       lines[a_tab + 1:b_start], lines[b_tab + 1:combined],
                                       lines[combined + 1:end]))
    if (len(a) != 10 or len(b) != 10 or a.keys() & b.keys() or a.keys() != a2.keys()
            or b.keys() != b2.keys() or (a | b).keys() != totals.keys()
            or totals.keys() != {p["match_name"] for p in participants}):
        raise ValueError("Roster e composição das tabelas divergentes")

    def crosses(home, away):
        return (home in a and away in b) or (home in b and away in a)

    f, f_counts, f_pairs = _fixtures(lines[fst + 1:tab], 10, 10, crosses, numbered=True)
    fa, fa_counts, a_pairs = _fixtures(lines[a_start + 1:a_tab], 9, 5,
                                       lambda h, v: h in a and v in a, numbered=True)
    fb, fb_counts, b_pairs = _fixtures(lines[b_start:b_tab], 9, 5,
                                       lambda h, v: h in b and v in b, numbered=False)
    second_counts = fa_counts + fb_counts
    if (dict(f_counts) != a | b or dict(second_counts) != a2 | b2
            or dict(f_counts + second_counts) != totals or len(f_pairs | a_pairs | b_pairs) != 190
            or any(count != 19 for count in totals.values())):
        raise ValueError("Contagens de jogos e tabelas divergentes")
    for row in participants:
        name = row["match_name"]
        row.update(source_group="A" if name in a else "B", source_table_games=totals[name],
                   played_games=f_counts[name] + second_counts[name],
                   played_witness=next(g for g in f if name in (g["home"], g["away"])))
    return {"participants": participants, "candidate_count": len(participants),
            "mapped_count": sum(row["club_id"] is not None for row in participants),
            "numeric_fixtures": len(f) + len(fa) + len(fb),
            "phase_evidence": {
                "first_stage": {"numeric_fixtures": len(f), "numbered_rounds": 10},
                "second_group_a": {"numeric_fixtures": len(fa), "numbered_rounds": 9},
                "second_group_b": {"numeric_fixtures": len(fb), "numbered_rounds": None,
                                   "source_repeated_group_blocks": 9},
            }, "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [e for e in inventory["evidence"] if e["year"] == YEAR and e["evidence_id"] == EVIDENCE]
    if (len(entries) != 1 or entries[0]["edition_id"] != "brasileirao:1990" or entries[0]["file"] != ARCHIVE
            or entries[0]["source_id"] != EVIDENCE or entries[0]["archive_member"] != "br1990.bin"
            or entries[0]["sha256"] != HASH):
        raise ValueError("Inventário de 1990 divergente")
    validate_evidence_inventory({"schema_version": inventory["schema_version"], "evidence": entries}, root)
    entry = entries[0]
    with ZipFile(root / ARCHIVE) as bundle:
        raw = bundle.read(entry["archive_member"])
    if sha256(raw).hexdigest() != HASH:
        raise ValueError("SHA-256 do membro de 1990 divergente")
    catalog = {r["id"] for r in json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]}
    return {"schema_version": 1, "year": YEAR, "edition_id": entry["edition_id"],
            "source_heading": HEADING, "archived_sha256": HASH, "evidence_id": EVIDENCE,
            "source_url": entry["source_url"], **review_lines(_archive_lines(raw), catalog)}


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
