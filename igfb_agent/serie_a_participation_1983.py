"""Participações documentais da Taça de Ouro de 1983."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import DATE, GAME, ROSTER_ITEM, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEAR = 1983
EDITION = "brasileirao:1983"
EVIDENCE = "rsssf-a-1983"
STATES = {
    "São Paulo": "SP",
    "Rio de Janeiro": "RJ",
    "Rio Grande do Sul": "RS",
    "Bahia": "BA",
    "Ceará": "CE",
    "Goiás": "GO",
    "Minas Gerais": "MG",
    "Paraná": "PR",
    "Pernambuco": "PE",
    "Alagoas": "AL",
    "Amazonas": "AM",
    "Distrito Federal": "DF",
    "Espírito Santo": "ES",
    "Maranhão": "MA",
    "Mato Grosso": "MT",
    "Mato Grosso do Sul": "MS",
    "Pará": "PA",
    "Paraíba": "PB",
    "Piauí": "PI",
    "Rio Grande do Norte": "RN",
    "Santa Catarina": "SC",
    "Sergipe": "SE",
}
STATE_TITLE = re.compile(r"^(.+) \((\d+)(?: berths)?\)$")
TABLE_ROW = re.compile(r"^(\d+)-(.+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+\d+\s*-\s*\d+\s+\d+(?:\s+\[[^\]]+\])?(?:\s+(Qualified|Playoff|To Taça de Prata))?$")
ROUND = re.compile(r"^Round (\d+)$")
ROSTER_MAP = {
    ("SP", "Associação Atlética PONTE PRETA"): ("Ponte Preta", None),
    ("SP", "Associação FERROVIÁRIA de Esportes"): ("Ferroviária", None),
    ("SP", "CLUBE Atlético JUVENTUS"): ("Juventus", None),
    ("SP", "SÃO PAULO Futebol Clube"): ("São Paulo", "sao_paulo"),
    ("SP", "Sociedade Esportiva PALMEIRAS"): ("Palmeiras", "palmeiras"),
    ("SP", "Sport Club CORINTHIANS Paulista"): ("Corinthians", "corinthians"),
    ("RJ", "AMÉRICA Futebol Clube"): ("América-RJ", None),
    ("RJ", "BOTAFOGO de Futebol e Regatas"): ("Botafogo-RJ", "botafogo"),
    ("RJ", "Clube de Regatas FLAMENGO"): ("Flamengo", "flamengo"),
    ("RJ", "Clube de Regatas VASCO DA GAMA"): ("Vasco da Gama", "vasco"),
    ("RJ", "FLUMINENSE Futebol Clube"): ("Fluminense", "fluminense"),
    ("RS", "GRÊMIO Foot-Ball Porto Alegrense"): ("Grêmio", "gremio"),
    ("RS", "Sport Club INTERNACIONAL"): ("Internacional", "internacional"),
    ("BA", "Esporte Clube BAHIA"): ("Bahia", "bahia"),
    ("BA", "Esporte Clube GALÍCIA"): ("Galícia", None),
    ("CE", "FERROVIÁRIO Atlético Clube"): ("Ferroviário", None),
    ("CE", "FORTALEZA Esporte Clube"): ("Fortaleza", "fortaleza"),
    ("GO", "GOIÁS Esporte Clube"): ("Goiás", None),
    ("GO", "VILA NOVA Futebol Clube"): ("Vila Nova", None),
    ("MG", "Clube ATLÉTICO Mineiro"): ("Atlético-MG", "atletico_mg"),
    ("MG", "CRUZEIRO Esporte Clube"): ("Cruzeiro", "cruzeiro"),
    ("PR", "Clube ATLÉTICO Paranaense"): ("Atlético-PR", "athletico_pr"),
    ("PR", "COLORADO Esporte Clube"): ("Colorado", None),
    ("PE", "Clube NÁUTICO Capibaribe"): ("Náutico", None),
    ("PE", "SPORT Clube do Recife"): ("Sport", "sport"),
    ("AL", "Centro Sportivo Alagoano - CSA"): ("CSA", None),
    ("AM", "Atlético RIO NEGRO Clube"): ("Rio Negro", None),
    ("DF", "BRASÍLIA Esporte Clube"): ("Brasília", None),
    ("ES", "RIO BRANCO Atlético Clube"): ("Rio Branco", None),
    ("MA", "MOTO CLUBE"): ("Moto Clube", None),
    ("MT", "MIXTO Esporte Clube"): ("Mixto", None),
    ("MS", "Esporte Clube COMERCIAL"): ("Comercial", None),
    ("PA", "PAYSANDU Sport Club"): ("Paysandu", None),
    ("PB", "TREZE Futebol Clube"): ("Treze", None),
    ("PI", "Sociedade Esportiva TIRADENTES"): ("Tiradentes", None),
    ("RN", "AMÉRICA Futebol Clube"): ("América-RN", None),
    ("SC", "JOINVILLE Esporte Clube"): ("Joinville", None),
    ("SE", "Clube Sportivo SERGIPE"): ("Sergipe", None),
}
PRIOR_PRATA_MARKER = "Team qualified due to record on 1981 Taça de Prata"
HISTORICAL_RANK_MARKER = "Team qualified according to CBF's historical ranking"
CURRENT_PRATA_MARKER = "Qualified from Taça de Prata to the Second Phase"
PLAYOFF_TAIL = "Teams eliminated in the playoff disputed the 1983 Taça de Prata"
CURRENT_PRATA = {
    ("AMERICANO Futebol Clube", "Campos-RJ"): ("Americano", "RJ", None, "M"),
    ("BOTAFOGO Futebol Clube", "Ribeirão Preto-SP"): ("Botafogo-SP", "SP", None, "O"),
    ("GUARANI Futebol Clube", "Campinas-SP"): ("Guarani", "SP", "guarani", "I"),
    ("UBERABA Sport Clube", "Uberaba-MG"): ("Uberaba", "MG", None, "K"),
}
PRIOR_PRATA = {
    ("CAMPO GRANDE Atlético Clube", "Rio de Janeiro-RJ"): ("Campo Grande", "RJ", None, "B"),
}
HISTORICAL_RANK = {
    ("SANTOS Futebol Clube", "Santos-SP"): ("Santos", "SP", "santos", "A"),
}
MULTILINE_D = ("[Sócrates (4), Paulo Egídio (2), Biro-Biro, Ataliba, Wladimir, Vidotti;", "Sabará]")
SOURCE_CONFLICT = "https://hemeroteca-pdf.bn.gov.br/325538/per325538_1984_01037.pdf#page=9"
SECOND_CONTEXT = {
    "published_fixtures": "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1983/03/DIARIO_DA_MANHA_1983_03_11.pdf#page=15",
    "later_standings": "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1983/03/DIARIO_DA_MANHA_1983_03_22.pdf#page=15",
}

def _literal(line):
    m = ROSTER_ITEM.fullmatch(line)
    if not m:
        raise ValueError(f"Clube e cidade do roster não reconhecidos: {line}")
    return tuple(v.strip() for v in m.groups())


def _state_roster(lines):
    rows = {}
    state = uf = None
    left = 0
    used_states = set()
    for line in lines:
        if heading := STATE_TITLE.fullmatch(line):
            state = heading[1]
            if left or state not in STATES or state in used_states:
                raise ValueError("Bloco estadual divergente")
            used_states.add(state)
            uf = STATES[state]
            left = int(heading[2])
        else:
            name, city = _literal(line)
            if left <= 0 or (uf, name) not in ROSTER_MAP:
                raise ValueError(f"Linha estadual sem alias exato: {name} ({uf})")
            label, club_id = ROSTER_MAP[(uf, name)]
            if label in rows:
                raise ValueError("Clube repetido no roster estadual")
            rows[label] = {"source_name": name, "source_city": city, "source_jurisdiction": state,
                           "source_uf": uf, "club_id": club_id, "entry_route": "state_roster"}
            left -= 1
    if left or len(rows) != 38 or used_states != STATES.keys():
        raise ValueError("Composição estadual incompleta")
    return rows


def _prata_roster(lines, mapping, route):
    rows = {}
    seen = set()
    for line in lines:
        coordinate = _literal(line)
        if coordinate not in mapping or coordinate in seen:
            raise ValueError(f"Entrada da Taça de Prata não documentada ou duplicada: {coordinate}")
        seen.add(coordinate)
        label, uf, club_id, group = mapping[coordinate]
        rows[label] = {"source_name": coordinate[0], "source_location": coordinate[1], "source_jurisdiction": None,
                       "source_uf": uf, "club_id": club_id,
                       "entry_route": route,
                       "expected_group": group}
    if seen != mapping.keys():
        raise ValueError("Lista de ingressos da Taça de Prata incompleta")
    return rows


def _table(lines, size, expected_played, group):
    rows = {}
    literals = {}
    for line in lines:
        if re.fullmatch(r"(?:-\s*)+", line):
            continue
        m = TABLE_ROW.fullmatch(line)
        if not m:
            raise ValueError(f"Tabela não reconhecida: {line}")
        rank, raw, played, won, drawn, lost, outcome = m.groups()
        label = raw
        expected = ("Qualified" if len(rows) < (3 if size == 5 else 2)
                    else "Playoff" if size == 5 and len(rows) == 3
                    else "To Taça de Prata" if size == 5 else None)
        if (int(rank) != len(rows) + 1 or label in rows or int(played) != expected_played
                or sum(map(int, (won, drawn, lost))) != int(played) or outcome != expected):
            raise ValueError("Tabela inconsistente")
        rows[label] = outcome
        literals[label] = raw
    if len(rows) != size:
        raise ValueError("Número de equipes na tabela divergente")
    return rows, literals


def _games(lines, key, size):
    day = None
    rounds, fixtures, notes = [], [], []
    for line in lines:
        if heading := ROUND.fullmatch(line):
            rounds.append(int(heading[1]))
        elif marker := DATE.fullmatch(line):
            day = marker[1]
        elif key == "D" and line in MULTILINE_D:
            notes.append(line)
        elif line.startswith("[") and line.endswith("]"):
            continue
        elif (m := GAME.fullmatch(line)) and day and rounds:
            fixtures.append((m[1], m[4]))
        else:
            raise ValueError(f"Confronto não reconhecido: {line}")
    pairs = Counter(frozenset(pair) for pair in fixtures)
    teams = {name for pair in fixtures for name in pair}
    if (rounds != list(range(1, (10 if size == 5 else 6) + 1))
            or notes != (list(MULTILINE_D) if key == "D" else [])
            or len(teams) != size or len(pairs) != size * (size - 1) // 2
            or any(len(pair) != 2 or count != 2 for pair, count in pairs.items())):
        raise ValueError("Cobertura dos jogos divergente")
    return teams, len(fixtures)


def _groups(lines, names, size):
    starts = [lines.index(f"Group {group}") for group in names] + [len(lines)]
    groups = {}
    union = set()
    for group, a, b in zip(names, starts[:-1], starts[1:], strict=True):
        block = lines[a + 1:b]
        at = block.index("Table")
        table, literals = _table(block[at + 1:], size, 8 if size == 5 else 6, group)
        participants, count = _games(block[:at], group, size)
        if participants != table.keys() or union & participants:
            raise ValueError("Tabela e jogos divergem ou repetem clube")
        union.update(participants)
        groups[group] = {"table": table, "source_table_names": literals, "score_fixtures": count}
    return groups


def _playoff(lines, candidates):
    if lines[-1] != PLAYOFF_TAIL:
        raise ValueError("Nota de repescagem divergente")
    rows, seen, day, extra_count = [], set(), None, 0
    for line in lines[:-1]:
        if marker := DATE.fullmatch(line):
            day = marker[1]
        elif line.startswith("[") and line.endswith("]"):
            continue
        else:
            raw = line
            note = None
            if re.fullmatch(r"Goiás\s+2-2\s+Juventus\s+\[aet 1-0\]", line):
                line = line.removesuffix("[aet 1-0]").rstrip()
                note = "aet 1-0"
                extra_count += 1
            m = GAME.fullmatch(line)
            if not m or not day or m[1] in seen or m[4] in seen or m[1] == m[4]:
                raise ValueError("Repescagem não reconhecida")
            a, b = int(m[2]), int(m[3])
            if (a == b) != (note is not None):
                raise ValueError("Desempate não documentado")
            winner = m[1] if a >= b else m[4]
            seen.update((m[1], m[4]))
            rows.append({"source_fixture": raw, "date_label": day, "winner_from_archive": winner,
                         "extra_time_source_note": note})
    if seen != candidates or len(rows) != 4 or extra_count != 1:
        raise ValueError("Cobertura da repescagem divergente")
    return rows


def review_lines(lines, catalog_ids):
    phase1 = lines.index("First Phase")
    phase2 = lines.index("Second Phase", phase1)
    end = lines.index("Third Phase", phase2)
    start = lines.index("Participants", 0, phase1)
    if lines[start + 1] != "Teams selected by record on previous state championship":
        raise ValueError("Coordenada estadual divergente")
    prior_at = lines.index(PRIOR_PRATA_MARKER, start, phase1)
    historical_at = lines.index(HISTORICAL_RANK_MARKER, prior_at, phase1)
    state = _state_roster(lines[start + 2:prior_at])
    prior = _prata_roster(lines[prior_at + 1:historical_at], PRIOR_PRATA, "prior_taca_de_prata_year_disputed")
    prior["Campo Grande"].update(source_qualification_heading=PRIOR_PRATA_MARKER,
                                 verified_qualification_year=None, qualification_year_conflict_source_url=SOURCE_CONFLICT)
    historical = _prata_roster(lines[historical_at + 1:phase1], HISTORICAL_RANK, "source_historical_ranking_route")
    start_playoff = lines.index("Playoff", phase1, phase2)
    current_at = lines.index(CURRENT_PRATA_MARKER, start_playoff, phase2)
    current = _prata_roster(lines[current_at + 1:phase2], CURRENT_PRATA, "current_taca_de_prata_to_second_phase")
    second_first = lines.index("Group I", phase2, end)
    first = _groups(lines[phase1 + 1:start_playoff], "ABCDEFGH", 5)
    second = _groups(lines[second_first:end], "IJKLMNOP", 4)
    initial = state | prior | historical
    first_labels = {label for group in first.values() for label in group["table"]}
    second_labels = {label for group in second.values() for label in group["table"]}
    qualified = {label for group in first.values() for label, outcome in group["table"].items() if outcome == "Qualified"}
    playoff_names = {label for group in first.values() for label, outcome in group["table"].items() if outcome == "Playoff"}
    playoff = _playoff(lines[start_playoff + 1:current_at], playoff_names)
    if (len(initial) != 40 or len(qualified) != 24 or first_labels != initial.keys()
            or len(second_labels) != 32 or initial.keys() & current.keys()
            or second_labels != qualified | {r["winner_from_archive"] for r in playoff} | current.keys()):
        raise ValueError("Conjunto de clubes e ingressos efetivos divergem")
    participants = []
    for phase, group_list, source in ((1, first, initial), (2, second, current)):
        for group, summary in group_list.items():
            for label in summary["table"]:
                if label not in source:
                    continue
                row = dict(source[label])
                if "expected_group" in row and row.pop("expected_group") != group:
                    raise ValueError("Clube vindo da Taça de Prata em grupo divergente")
                participants.append({**row, "entry_group": group, "group_match_label": label,
                                     "source_table_name": summary["source_table_names"][label],
                                     "entry_phase": phase, "status": "candidate_requires_review", "approved": False})
    ids = [r["club_id"] for r in participants if r["club_id"] is not None]
    if len(set(ids)) != len(ids) or not set(ids) <= catalog_ids:
        raise ValueError("ID canônico inválido ou repetido")
    groups = {key: {"score_fixtures": g["score_fixtures"], "participants": len(g["table"])}
              for key, g in (first | second).items()}
    return {"competition_context": "Campeonato Brasileiro — Taça de Ouro", "participants": participants,
            "state_roster_entries": len(state), "prior_prata_entries": len(prior),
            "current_prata_to_ouro_entries": len(current), "historical_ranking_source_entries": len(historical),
            "playoff_fixtures": playoff, "mapped_count": len(ids), "group_evidence": groups,
            "second_phase_context": SECOND_CONTEXT, "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [e for e in inventory["evidence"] if e["year"] == YEAR and e["evidence_id"] == EVIDENCE]
    if (len(entries) != 1 or entries[0]["edition_id"] != EDITION or entries[0]["file"] != ARCHIVE
            or entries[0]["source_id"] != EVIDENCE):
        raise ValueError("Inventário de 1983 divergente")
    validate_evidence_inventory({"schema_version": inventory["schema_version"], "evidence": entries}, root)
    entry = entries[0]
    with ZipFile(root / ARCHIVE) as bundle:
        raw = bundle.read(entry["archive_member"])
    if sha256(raw).hexdigest() != entry["sha256"]:
        raise ValueError("SHA-256 do membro não corresponde ao inventário")
    clubs = {c["id"] for c in json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]}
    return {"schema_version": 1, "year": YEAR, "edition_id": EDITION, "evidence_id": EVIDENCE,
            "source_url": entry["source_url"], "archived_sha256": entry["sha256"],
            **review_lines(_archive_lines(raw), clubs)}


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
