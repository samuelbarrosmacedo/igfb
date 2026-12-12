"""Participações documentais da Taça de Ouro de 1982."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import DATE, GAME, ROSTER_ITEM, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEAR = 1982
EDITION = "brasileirao:1982"
EVIDENCE = "rsssf-a-1982"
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
TABLE_ROW = re.compile(r"^(\d+)-(.+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+\d+\s*-\s*\d+\s+\d+(?:\s+\[[^\]]+\])?(?:\s+(Qualified|Playoff|Relegated))?$")
ROUND = re.compile(r"^Round (\d+)$")
ROSTER_MAP = {
    ("SP", "Associação Atlética INTERNACIONAL"): ("Internacional-SP", None),
    ("SP", "Associação Atlética PONTE PRETA"): ("Ponte Preta", None),
    ("SP", "Esporte Clube XV DE NOVEMBRO"): ("XV de Novembro", None),
    ("SP", "SANTOS Futebol Clube"): ("Santos", "santos"),
    ("SP", "SÃO PAULO Futebol Clube"): ("São Paulo-SP", "sao_paulo"),
    ("SP", "SÃO JOSÉ Esporte Clube"): ("São José", None),
    ("RJ", "BANGU Atlético Clube"): ("Bangu", None),
    ("RJ", "BOTAFOGO de Futebol, Regatas"): ("Botafogo", "botafogo"),
    ("RJ", "Clube de Regatas FLAMENGO"): ("Flamengo", "flamengo"),
    ("RJ", "Clube de Regatas VASCO DA GAMA"): ("Vasco da Gama", "vasco"),
    ("RJ", "FLUMINENSE Futebol Clube"): ("Fluminense", "fluminense"),
    ("RS", "Esporte Clube INTERNACIONAL"): ("Internacional/SM", None),
    ("RS", "Sport Club INTERNACIONAL"): ("Internacional-RS", "internacional"),
    ("BA", "Esporte Clube BAHIA"): ("Bahia", "bahia"),
    ("BA", "Esporte Clube VITÓRIA"): ("Vitória", "vitoria"),
    ("CE", "CEARÁ Sporting Clube"): ("Ceará", "ceara"),
    ("CE", "FERROVIÁRIO Atlético Clube"): ("Ferroviário", None),
    ("GO", "GOIÁS Esporte Clube"): ("Goiás", None),
    ("GO", "Associação Atlética ANAPOLINA"): ("Anapolina", None),
    ("MG", "Clube ATLÉTICO Mineiro"): ("Atlético-MG", "atletico_mg"),
    ("MG", "CRUZEIRO Esporte Clube"): ("Cruzeiro", "cruzeiro"),
    ("PR", "GRÊMIO de Esportes MARINGÁ"): ("Grêmio Maringá", None),
    ("PR", "LONDRINA Esporte Clube"): ("Londrina", None),
    ("PE", "Clube NÁUTICO Capibaribe"): ("Náutico", None),
    ("PE", "SPORT Clube do Recife"): ("Sport", "sport"),
    ("AL", "Centro Sportivo Alagoano - CSA"): ("CSA", None),
    ("AM", "NACIONAL Futebol Clube"): ("Nacional", None),
    ("DF", "TAGUATINGA Esporte Clube"): ("Taguatinga", None),
    ("ES", "Associação DESPORTIVA Ferroviária"): ("Desportiva", None),
    ("MA", "MOTO CLUBE"): ("Moto Clube", None),
    ("MT", "MIXTO Esporte Clube"): ("Mixto", None),
    ("MS", "OPERÁRIO Futebol Clube"): ("Operário-MS", None),
    ("PA", "PAYSANDU Sport Club"): ("Paysandu", None),
    ("PB", "TREZE Futebol Clube"): ("Treze", None),
    ("PI", "RIVER Atlético Clube"): ("River", None),
    ("RN", "AMÉRICA Futebol Clube"): ("América-RN", None),
    ("SC", "JOINVILLE Esporte Clube"): ("Joinville", None),
    ("SE", "Associação Olímpica de ITABAIANA"): ("Itabaiana", None),
}
PRIOR_PRATA = {
    ("GUARANI Futebol Clube", "Campinas-SP"): ("Guarani", "SP", "guarani", "B"),
}
CURRENT_PRATA = {
    ("AMÉRICA Futebol Clube", "Rio de Janeiro-RJ"): ("América-RJ", "RJ", None, "I"),
    ("Clube ATLÉTICO Paranaense", "Curitiba-PR"): ("Atlético-PR", "PR", "athletico_pr", "O"),
    ("Sport Club CORINTHIANS Paulista", "São Paulo-SP"): ("Corinthians", "SP", "corinthians", "K"),
    ("Sport Club SÃO PAULO", "Rio Grande-RS"): ("São Paulo-RS", "RS", None, "M"),
}
PRIOR_PRATA_MARKER = "Team qualified due to record on 1981 Taça de Prata"
CURRENT_PRATA_MARKER = "Teams qualified from Taça de Prata"
PLAYOFF_HEADER = "Winners qualified to second phase, losers were relegated to 1982 Taça de Prata"
PLAYOFF_TIE = "Londrina qualified due to better first phase record"
MULTILINE_M = ("[Célio (own goal), João Paulo, Nílson Dias, Paulinho Batistote, Pita, Chicão;", "Célio]")
JAU_TABLE = "XV/Novembro (Jaú)"
JAU_LABEL = "XV de Novembro"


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
        label = JAU_LABEL if raw == JAU_TABLE and group in {"H", "L"} else raw
        expected = ("Qualified" if len(rows) < (3 if size == 5 else 2)
                    else "Playoff" if size == 5 and len(rows) == 3
                    else "Relegated" if size == 5 else None)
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
        elif key == "M" and line in MULTILINE_M:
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
            or notes != (list(MULTILINE_M) if key == "M" else [])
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
    if lines[0] != PLAYOFF_HEADER or lines[-1] != PLAYOFF_TIE:
        raise ValueError("Notas de repescagem divergentes")
    rows, seen, day = [], set(), None
    for line in lines[1:-1]:
        if marker := DATE.fullmatch(line):
            day = marker[1]
        elif line.startswith("[") and line.endswith("]"):
            continue
        else:
            m = GAME.fullmatch(line)
            if not m or not day or m[1] in seen or m[4] in seen or m[1] == m[4]:
                raise ValueError("Repescagem não reconhecida")
            a, b = int(m[2]), int(m[3])
            if a == b and (m[1], m[4], a) != ("Londrina", "Goiás", 0):
                raise ValueError("Desempate não documentado")
            winner = m[1] if a >= b else m[4]
            seen.update((m[1], m[4]))
            rows.append({"source_fixture": line, "date_label": day, "winner_in_source": winner,
                         "tie_rule_source": PLAYOFF_TIE if a == b else None})
    if seen != candidates or len(rows) != 4:
        raise ValueError("Cobertura da repescagem divergente")
    return rows


def review_lines(lines, catalog_ids):
    phase1 = lines.index("First Phase")
    phase2 = lines.index("Second Phase", phase1)
    end = lines.index("Third Phase", phase2)
    start = lines.index("Participants", 0, phase1)
    if lines[start + 1:start + 4] != ["Defending Champions", "GRÊMIO Football Porto Alegrense (Porto Alegre)",
                                      "Teams selected by record on previous state championship"]:
        raise ValueError("Coordenada do campeão defensor divergente")
    holder_name, holder_city = _literal(lines[start + 2])
    holder = {"Grêmio": {"source_name": holder_name, "source_city": holder_city, "source_uf": None,
                         "source_jurisdiction": None, "identity_context_uf": "RS", "club_id": "gremio",
                         "entry_route": "defending_champion"}}
    prior_at = lines.index(PRIOR_PRATA_MARKER, start, phase1)
    state = _state_roster(lines[start + 4:prior_at])
    prior = _prata_roster(lines[prior_at + 1:phase1], PRIOR_PRATA, "prior_year_taca_de_prata")
    if lines[phase2 + 1] != CURRENT_PRATA_MARKER:
        raise ValueError("Origem dos ingressos da segunda fase divergente")
    second_first = lines.index("Group I", phase2, end)
    current = _prata_roster(lines[phase2 + 2:second_first], CURRENT_PRATA, "current_taca_de_prata_to_second_phase")
    playoff_start = lines.index("Playoff (Repescagem)", phase1, phase2)
    first = _groups(lines[phase1 + 1:playoff_start], "ABCDEFGH", 5)
    second = _groups(lines[second_first:end], "IJKLMNOP", 4)
    initial = state | prior | holder
    first_labels = {label for group in first.values() for label in group["table"]}
    second_labels = {label for group in second.values() for label in group["table"]}
    qualified = {label for group in first.values() for label, outcome in group["table"].items()
                 if outcome == "Qualified"}
    playoff_names = {label for group in first.values() for label, outcome in group["table"].items()
                     if outcome == "Playoff"}
    playoff = _playoff(lines[playoff_start + 1:phase2], playoff_names)
    advanced = {r["winner_in_source"] for r in playoff}
    if (len(initial) != 40 or len(qualified) != 24 or first_labels != initial.keys()
            or len(second_labels) != 32 or initial.keys() & current.keys()
            or second_labels != qualified | advanced | current.keys()):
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
                if label == "Bangu":
                    if (phase, group, row["source_name"], row["source_city"], row["source_uf"], row["club_id"],
                            row["entry_route"], summary["source_table_names"][label]) != (
                                1, "E", "BANGU Atlético Clube", "Rio de Janeiro", "RJ", None,
                                "state_roster", "Bangu"):
                        raise ValueError("Coordenada documental do Bangu em 1982 divergente")
                    row.update(club_id="bangu", identity_evidence_url="https://www.fferj.com.br/Noticias/View/21454")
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
            "current_prata_to_ouro_entries": len(current), "defending_champion_entries": len(holder),
            "playoff_fixtures": playoff, "mapped_count": len(ids), "group_evidence": groups,
            "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [e for e in inventory["evidence"] if e["year"] == YEAR and e["evidence_id"] == EVIDENCE]
    if (len(entries) != 1 or entries[0]["edition_id"] != EDITION or entries[0]["file"] != ARCHIVE
            or entries[0]["source_id"] != EVIDENCE):
        raise ValueError("Inventário de 1982 divergente")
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
