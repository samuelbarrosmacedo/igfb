"""Participações documentais da Taça de Ouro de 1984."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import DATE, GAME, ROSTER_ITEM, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEAR = 1984
EDITION = "brasileirao:1984"
EVIDENCE = "rsssf-a-1984"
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
TABLE_ROW = re.compile(r"^(\d+)(?:-|\s+)(.+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+\d+\s*-\s*\d+\s+\d+(?:\s+\[[^\]]+\])?(?:\s+(Qualified|Repescagem))?(?:\s+\* - Qualified \(as best 3rd place\))?$")
ROUND = re.compile(r"^Round (\d+)$")
ROSTER_MAP = {
    ("SP", "Associação PORTUGUESA de Desportos"): ("Portuguesa", "portuguesa"),
    ("SP", "Esporte Clube SANTO ANDRÉ"): ("Santo André", None),
    ("SP", "SANTOS Futebol Clube"): ("Santos", "santos"),
    ("SP", "SÃO PAULO Futebol Clube"): ("São Paulo", "sao_paulo"),
    ("SP", "Sociedade Esportiva PALMEIRAS"): ("Palmeiras", "palmeiras"),
    ("SP", "Sport Club CORINTHIANS Paulista"): ("Corinthians", "corinthians"),
    ("RJ", "AMÉRICA Futebol Clube"): ("América-RJ", None),
    ("RJ", "BANGU Atlético Clube"): ("Bangu", "bangu"),
    ("RJ", "BOTAFOGO de Futebol e Regatas"): ("Botafogo", "botafogo"),
    ("RJ", "Clube de Regatas FLAMENGO"): ("Flamengo", "flamengo"),
    ("RJ", "FLUMINENSE Football Clube"): ("Fluminense", "fluminense"),
    ("RS", "Grêmio Esportivo BRASIL"): ("Brasil", None),
    ("RS", "Sport Club INTERNACIONAL"): ("Internacional", "internacional"),
    ("BA", "Esporte Clube BAHIA"): ("Bahia", "bahia"),
    ("BA", "Associação Esportiva CATUENSE"): ("Catuense", None),
    ("CE", "FERROVIÁRIO Atlético Clube"): ("Ferroviário", None),
    ("CE", "FORTALEZA Esporte Clube"): ("Fortaleza", "fortaleza"),
    ("GO", "Associação Atlética ANAPOLINA"): ("Anapolina", None),
    ("GO", "GOIÁS Esporte Clube"): ("Goiás", None),
    ("MG", "Clube ATLÉTICO Mineiro"): ("Atlético-MG", "atletico_mg"),
    ("MG", "CRUZEIRO Esporte Clube"): ("Cruzeiro", "cruzeiro"),
    ("PR", "Clube ATLÉTICO Paranaense"): ("Atlético-PR", "athletico_pr"),
    ("PR", "CORITIBA Football Club"): ("Coritiba", "coritiba"),
    ("PE", "Clube NÁUTICO Capibaribe"): ("Náutico", None),
    ("PE", "SANTA CRUZ Futebol Clube"): ("Santa Cruz", None),
    ("AL", "Clube de Regatas Brasil - CRB"): ("CRB", None),
    ("AM", "NACIONAL Futebol Clube"): ("Nacional-AM", None),
    ("DF", "BRASÍLIA Esporte Clube"): ("Brasília", None),
    ("ES", "RIO BRANCO Atlético Clube"): ("Rio Branco", None),
    ("MA", "MOTO CLUBE"): ("Moto Clube", None),
    ("MT", "Clube Esportivo OPERÁRIO Varzeograndense"): ("Operário-MT", None),
    ("MS", "OPERÁRIO Futebol Clube"): ("Operário-MS", None),
    ("PA", "TUNA LUSO Brasileira"): ("Tuna Luso", None),
    ("PB", "TREZE Futebol Clube"): ("Treze", None),
    ("PI", "AUTO ESPORTE Clube"): ("Auto Esporte", None),
    ("RN", "ABC Futebol Clube"): ("ABC", None),
    ("SC", "JOINVILLE Esporte Clube"): ("Joinville", None),
    ("SE", "Associação Desportiva CONFIANÇA"): ("Confiança", None),
}
HISTORICAL_RANK_MARKER = "Team qualified according to CBF's historical ranking"
TAÇA_CBF_MARKER = "Qualified to Third Phase from Taça CBF"
HISTORICAL_RANK = {
    ("Clube de Regatas VASCO DA GAMA", "Rio de Janeiro-RJ"): ("Vasco da Gama", "RJ", "vasco", "A"),
    ("GRÊMIO Football Portoalegrense", "Porto Alegre-RS"): ("Grêmio", "RS", "gremio", "D"),
}
TACA_CBF = {
    ("UBERLÂNDIA Esporte Clube", "Uberlândia-MG"): ("Uberlândia", "MG", None, "Q"),
}
NOTES = {
    "D": ("[Tarciso (2), Renato Gaúcho, Neto (own goal); Arnaldo, Marajó, Jaime Bôni,", "Esquerdinha]"),
    "P": ("[Gérson Sodré (2), Roberto César; Vandinho, Lima",),
}
UBERLANDIA_CONTEXT = {
    "institutional_title": "https://www.cbf.com.br/futebol-brasileiro/noticias/campeonato-brasileiro-serie-d/a/titulo-da-serie-d-eleva-o-uberlandia-a-bicampeao-nacional",
    "newspaper_fixture_schedule": "https://hemeroteca-pdf.bn.gov.br/581577/per581577_1984_01169.pdf#page=8",
    "contemporary_magazine": "https://placar.com.br/revista/edicao-724/",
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
            name, city = _literal(line) if line.endswith(")") else (line, None)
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


def _route_roster(lines, mapping, route):
    rows = {}
    seen = set()
    for line in lines:
        coordinate = _literal(line)
        if coordinate not in mapping or coordinate in seen:
            raise ValueError(f"Entrada de rota especial não documentada ou duplicada: {coordinate}")
        seen.add(coordinate)
        label, uf, club_id, group = mapping[coordinate]
        rows[label] = {"source_name": coordinate[0], "source_location": coordinate[1], "source_jurisdiction": None,
                       "source_uf": uf, "club_id": club_id,
                       "entry_route": route,
                       "expected_group": group}
    if seen != mapping.keys():
        raise ValueError("Lista de ingressos da rota especial incompleta")
    return rows


def _table(lines, size, group):
    rows, literals = {}, {}
    for line in lines:
        if re.fullmatch(r"(?:-\s*)+", line):
            continue
        m = TABLE_ROW.fullmatch(line)
        if not m:
            raise ValueError(f"Tabela não reconhecida: {line}")
        rank, raw, played, won, drawn, lost, outcome = m.groups()
        label = "Brasil" if raw == "Brasil (Pelotas)" and group in {"F", "M"} else raw
        if line.endswith("* - Qualified (as best 3rd place)"):
            if (group, label, rank) != ("L", "Operário-MS", "3"):
                raise ValueError("Melhor terceiro fora da coordenada exata")
            outcome = "Qualified"
        expected = ("Qualified" if len(rows) < (3 if size == 5 else 2)
                    or (group, label, rank) == ("L", "Operário-MS", "3")
                    else "Repescagem" if size == 5 and len(rows) == 3 else None)
        if (int(rank) != len(rows) + 1 or label in rows or int(played) != 2 * (size - 1)
                or sum(map(int, (won, drawn, lost))) != int(played) or outcome != expected):
            raise ValueError("Tabela inconsistente")
        rows[label] = outcome
        literals[label] = raw
    if len(rows) != size:
        raise ValueError("Número de equipes na tabela divergente")
    return rows, literals


def _games(lines, key, size):
    day = None
    rounds, fixtures, notes, exceptions = [], [], [], []
    for line in lines:
        if heading := ROUND.fullmatch(line):
            rounds.append(int(heading[1]))
        elif marker := DATE.fullmatch(line):
            day = marker[1]
        elif line in NOTES.get(key, ()):
            notes.append(line)
        elif line.startswith("[") and line.endswith("]"):
            continue
        elif (m := GAME.fullmatch(line)) and day and rounds:
            home, away = m[1], m[4]
            if (key, day, home, m[2], m[3], away) == ("E", "Jan 29", "Brasília", "0", "2", "Operario-MS"):
                away = "Operário-MS"
                exceptions.append({"source_fixture": line, "date_label": day, "derived_away_label": away})
            fixtures.append((home, away, day, int(m[2]), int(m[3])))
        else:
            raise ValueError(f"Confronto não reconhecido: {line}")
    pairs = Counter(frozenset(pair[:2]) for pair in fixtures)
    teams = {name for pair in fixtures for name in pair[:2]}
    if (rounds != list(range(1, (10 if size == 5 else 6) + 1))
            or notes != list(NOTES.get(key, ())) or len(exceptions) != int(key == "E")
            or len(teams) != size or len(pairs) != size * (size - 1) // 2
            or any(len(pair) != 2 or count != 2 for pair, count in pairs.items())):
        raise ValueError("Cobertura dos jogos divergente")
    if key == "Q" and not ({("Uberlândia", "Fortaleza", "Apr 11", 1, 0),
                            ("Fortaleza", "Uberlândia", "Apr 18", 0, 2)} <= set(fixtures)):
        raise ValueError("Jogos efetivos do Uberlândia com Fortaleza divergentes")
    return teams, len(fixtures), exceptions


def _groups(lines, names, size):
    starts = [lines.index(f"Group {group}") for group in names] + [len(lines)]
    groups, union = {}, set()
    for group, a, b in zip(names, starts[:-1], starts[1:], strict=True):
        block = lines[a + 1:b]
        at = block.index("Table")
        table, literals = _table(block[at + 1:], size, group)
        participants, count, exceptions = _games(block[:at], group, size)
        if participants != table.keys() or union & participants:
            raise ValueError("Tabela e jogos divergem ou repetem clube")
        union.update(participants)
        groups[group] = {"table": table, "source_table_names": literals, "score_fixtures": count,
                         "fixture_exceptions": exceptions}
    return groups


def _playoff(lines, candidates):
    rows, seen, day = [], set(), None
    for line in lines:
        if marker := DATE.fullmatch(line):
            day = marker[1]
        elif line.startswith("[") and line.endswith("]"):
            continue
        else:
            m = GAME.fullmatch(line)
            if not m or not day or m[1] in seen or m[4] in seen or m[1] == m[4] or m[2] == m[3]:
                raise ValueError("Repescagem não reconhecida")
            winner = m[1] if int(m[2]) > int(m[3]) else m[4]
            seen.update((m[1], m[4]))
            rows.append({"source_fixture": line, "date_label": day, "winner_from_archive": winner})
    if seen != candidates or len(rows) != 4:
        raise ValueError("Cobertura da repescagem divergente")
    return rows


def review_lines(lines, catalog_ids):
    p1 = lines.index("First Phase")
    p2 = lines.index("Second Phase", p1)
    p3 = lines.index("Third Phase", p2)
    end = lines.index("Quarterfinals", p3)
    start = lines.index("Participants", 0, p1)
    if lines[start + 1] != "Teams selected by record on previous state championship":
        raise ValueError("Coordenada estadual divergente")
    ranking_at = lines.index(HISTORICAL_RANK_MARKER, start, p1)
    state = _state_roster(lines[start + 2:ranking_at])
    historical = _route_roster(lines[ranking_at + 1:p1], HISTORICAL_RANK, "source_historical_ranking_route")
    initial = state | historical
    playoff_at = lines.index("Repescagem", p1, p2)
    if lines[p3 + 1] != TAÇA_CBF_MARKER:
        raise ValueError("Origem de entrada tardia divergente")
    third_first = lines.index("First Stage", p3, end)
    taca_cbf = _route_roster(lines[p3 + 2:third_first], TACA_CBF, "current_taca_cbf_to_third_phase")

    first = _groups(lines[p1 + 1:playoff_at], "ABCDEFGH", 5)
    second = _groups(lines[p2 + 1:p3], "IJKLMNO", 4)
    third = _groups(lines[third_first + 1:end], "PQRS", 4)
    first_labels = {label for group in first.values() for label in group["table"]}
    second_labels = {label for group in second.values() for label in group["table"]}
    third_labels = {label for group in third.values() for label in group["table"]}
    direct_p2 = {label for group in first.values() for label, outcome in group["table"].items() if outcome == "Qualified"}
    direct_p3 = {label for group in second.values() for label, outcome in group["table"].items() if outcome == "Qualified"}
    playoff_names = {label for group in first.values() for label, outcome in group["table"].items()
                     if outcome == "Repescagem"}
    playoff = _playoff(lines[playoff_at + 1:p2], playoff_names)
    if (len(initial) != 40 or len(direct_p2) != 24 or len(direct_p3) != 15 or first_labels != initial.keys()
            or len(second_labels) != 28 or len(third_labels) != 16 or initial.keys() & taca_cbf.keys()
            or second_labels != direct_p2 | {r["winner_from_archive"] for r in playoff}
            or third_labels != direct_p3 | taca_cbf.keys()):
        raise ValueError("Conjunto de clubes e ingressos efetivos divergem")
    participants = []
    for phase, group_list, source in ((1, first, initial), (3, third, taca_cbf)):
        for group, summary in group_list.items():
            for label in summary["table"]:
                if label not in source:
                    continue
                row = dict(source[label])
                if "expected_group" in row and row.pop("expected_group") != group:
                    raise ValueError("Equipe em grupo divergente")
                participants.append({**row, "entry_group": group, "group_match_label": label,
                                     "source_table_name": summary["source_table_names"][label],
                                     "entry_phase": phase, "status": "candidate_requires_review", "approved": False})
    ids = [r["club_id"] for r in participants if r["club_id"] is not None]
    if len(set(ids)) != len(ids) or not set(ids) <= catalog_ids:
        raise ValueError("ID canônico inválido ou repetido")
    groups = {key: {"score_fixtures": g["score_fixtures"], "participants": len(g["table"]),
                    "fixture_exceptions": g["fixture_exceptions"]} for key, g in (first | second | third).items()}
    return {"competition_context": "Campeonato Brasileiro — Copa Brasil",
            "participants": participants, "state_roster_entries": len(state),
            "historical_ranking_source_entries": len(historical), "current_taca_cbf_entries": len(taca_cbf),
            "playoff_fixtures": playoff, "mapped_count": len(ids), "group_evidence": groups,
            "third_phase_context": UBERLANDIA_CONTEXT, "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [e for e in inventory["evidence"] if e["year"] == YEAR and e["evidence_id"] == EVIDENCE]
    if (len(entries) != 1 or entries[0]["edition_id"] != EDITION or entries[0]["file"] != ARCHIVE
            or entries[0]["source_id"] != EVIDENCE):
        raise ValueError("Inventário de 1984 divergente")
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
