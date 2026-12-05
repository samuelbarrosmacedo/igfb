"""Contexto documental dos módulos de 1987, fora do agregado de participações."""
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import DATE, GAME, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEAR = 1987
HASH = "a1bbad713334ab18fcc3490f63419af0497dcb812595134faab7aaa86f86374c"
EVIDENCE = "rsssf-a-1987"
GREEN = "I COPA UNIÃO/GREEN MODULE (Taça João Havelange)"
YELLOW = "Yellow Module (Taça Roberto Gomes Pedrosa)"
WHITE = "Brazilian Championship 1987 - White Module (Taça Rubens Moreira)"
WO_SOURCE = "https://hemeroteca-pdf.bn.gov.br/325538/per325538_1987_01906.pdf#page=9"
PLACAR_TABLES = "https://placar.com.br/revista/edicao-916/pagina/61/"
TABLE = re.compile(r"^\d+-(.+?)\s+(\d+)\s+\d+\s+\d+\s+\d+\s+\d+\s*-")
LOCATION = re.compile(r"^(.+) \((.+)-([A-Z]{2})\)$")
WO = re.compile(r"^.+?\s+(?:0-WO|WO-0)\s+.+?\s+\[awarded \d+-\d+\]$")

# Vínculos por ordem no roster desta cópia, não aliases do catálogo global.
GREEN_NAMES = ("Bahia", "Goiás", "Atlético-MG", "Cruzeiro", "Santa Cruz", "Coritiba",
               "Botafogo", "Flamengo", "Fluminense", "Vasco da Gama", "Grêmio", "Internacional",
               "Corinthians", "Palmeiras", "Santos", "São Paulo")
YELLOW_NAMES = ("CSA", "Vitória", "Ceará", "Rio Branco", "Atlético-GO", "Treze", "Náutico",
                "Sport", "Atlético-PR", "Bangu", "Criciúma", "Joinville", "Guarani",
                "Internacional", "Portuguesa")


def _module(lines, heading, names, phase, stage, table, table_end, table_alias,
            expected_games, expected_groups, fixture_end=None):
    roster_start = lines.index("Participants") + 1
    phase_start = lines.index(phase, roster_start)
    roster = lines[roster_start:phase_start]
    if len(roster) != len(names) or len(set(roster)) != len(roster):
        raise ValueError("Lista do módulo incompatível com o arquivo")
    stage_start = lines.index(stage, phase_start)
    table_start = lines.index(table, stage_start)
    end = lines.index(table_end, table_start)
    g = None
    table_rows = {}
    group_counts = {"A": 0, "B": 0}
    for line in lines[table_start + 1:end]:
        if line in ("Group A", "Group B"):
            g = line[-1]
        if match := TABLE.match(line):
            raw_name = match[1].strip()
            name = table_alias.get(raw_name, raw_name)
            if name in table_rows or g is None:
                raise ValueError("Tabela de etapa duplicada ou sem grupo")
            table_rows[name] = (raw_name, g, int(match[2]))
            group_counts[g] += 1
    dates = None
    fixtures = {name: [] for name in names}
    played = set()
    wo = []
    stop = lines.index(fixture_end, stage_start, table_start) if fixture_end else table_start
    for line in lines[stage_start + 1:stop]:
        if date := DATE.fullmatch(line):
            dates = date[1]
        if WO.fullmatch(line):
            wo.append(line)
        if game := GAME.fullmatch(line):
            home, away = game[1].strip(), game[4].strip()
            pair = frozenset((home, away))
            if not dates or home not in fixtures or away not in fixtures or len(pair) != 2 or pair in played:
                raise ValueError("Partida numérica fora do roster, sem data ou duplicada")
            played.add(pair)
            for name in pair:
                fixtures[name].append({"source_date": dates, "source_fixture": line})
    if (len(played) != expected_games or tuple(group_counts.values()) != expected_groups
            or table_rows.keys() != set(names) or any(not rows for rows in fixtures.values())):
        raise ValueError("Roster, jogos e primeira tabela do módulo não convergem")
    rows = []
    for source_roster, name in zip(roster, names):
        location = LOCATION.fullmatch(source_roster)
        if not location or name.lower().replace("-mg", "").replace("-go", "").replace("-pr", "") not in location[1].lower():
            raise ValueError("Vínculo literal do roster divergente")
        if name == "Internacional" and (location[2], location[3]) != (
            ("Porto Alegre", "RS") if heading == GREEN else ("Limeira", "SP")
        ):
            raise ValueError("Internacional do roster não corresponde ao módulo")
        if name == "Rio Branco" and (location[2], location[3]) != ("Cariacica", "ES"):
            raise ValueError("Rio Branco do roster não corresponde ao módulo")
        source_table_name, group, table_games = table_rows[name]
        if len(fixtures[name]) != table_games:
            raise ValueError("Número de jogos realizados diverge da tabela")
        rows.append({"match_name": name, "source_roster": source_roster, "source_city": location[2],
                     "source_uf": location[3], "source_table_name": source_table_name,
                     "source_group": group, "source_table_games": table_games,
                     "played_fixture_count": len(fixtures[name]), "played_witness": fixtures[name][0],
                     "approved": False})
    return {"source_heading": heading, "played_club_count": len(rows), "scope": "first_stage",
            "numeric_fixtures": len(played), "source_table_groups": group_counts, "played_clubs": rows}, wo


def review_lines(lines):
    i = lines.index(GREEN)
    j = lines.index(YELLOW, i + 1)
    k = lines.index(WHITE, j + 1)
    green, green_wo = _module(lines[i:j], GREEN, GREEN_NAMES, "FIRST PHASE", "First Stage",
                              "Table", "Second Stage", {}, 64, (8, 8))
    yellow, yellow_wo = _module(lines[j:k], YELLOW, YELLOW_NAMES, "First Phase", "1st Stage",
                                "Tables", "2nd Stage",
                                {"Internacional-SP": "Internacional", "Rio Branco-ES": "Rio Branco"},
                                56, (8, 7), "Tie-Braking match for first place in Group A")
    if (green_wo or len(yellow_wo) != 8 or any("América-RJ" not in line for line in yellow_wo)
            or not any("withdrew from the competition" in line
                       for line in lines[j:lines.index("2nd Stage", j)])):
        raise ValueError("Registros de W.O. e retirada divergentes")
    yellow["invited_not_played"] = [{"source_name": "América-RJ", "source_uf": "RJ",
                                    "source_wo_count": len(yellow_wo),
                                    "source_wo_witness": yellow_wo[0], "contemporary_source_url": WO_SOURCE}]
    return {"scope": "module_context_only", "included_in_standard_participation": False,
            "modules": {"verde": green, "amarelo": yellow}, "excluded_modules": ["azul", "branco"],
            "context_source_url": PLACAR_TABLES, "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [e for e in inventory["evidence"] if e["year"] == YEAR and e["evidence_id"] == EVIDENCE]
    if (len(entries) != 1 or entries[0]["edition_id"] != "brasileirao:1987"
            or entries[0]["file"] != ARCHIVE or entries[0]["source_id"] != EVIDENCE
            or entries[0]["archive_member"] != "br1987.bin" or entries[0]["sha256"] != HASH):
        raise ValueError("Inventário de 1987 divergente")
    validate_evidence_inventory({"schema_version": inventory["schema_version"], "evidence": entries}, root)
    entry = entries[0]
    with ZipFile(root / ARCHIVE) as bundle:
        raw = bundle.read(entry["archive_member"])
    if sha256(raw).hexdigest() != HASH:
        raise ValueError("SHA-256 do membro de 1987 divergente")
    return {"schema_version": 1, "year": YEAR, "edition_id": entry["edition_id"], "evidence_id": EVIDENCE,
            "source_url": entry["source_url"], "archived_sha256": HASH, **review_lines(_archive_lines(raw))}


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
