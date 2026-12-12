"""Participações candidatas na Taça de Ouro de 1980, sem incorporar a Prata."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import DATE, GAME, ROSTER_ITEM, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEAR = 1980
EDITION = "brasileirao:1980"
EVIDENCE = "rsssf-a-1980"
GROUP_J_SOURCE = "https://hemeroteca-pdf.bn.gov.br/325538/per325538_1980_00814.pdf#page=15"
GROUP_J_CORROBORATION = "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1980/04/DIARIO_DA_MANHA_1980_04_13.pdf#page=17"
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
TABLE_ROW = re.compile(r"^(\d+)-(.+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+\d+\s*-\s*\d+\s+\d+(?:\s+(Qualif(?:i)?ed)(?: \(tie-breaker\))?)?$")
ROUND = re.compile(r"^Round (\d+)$")
ROSTER_MAP = {
    ("SP", "Associação Atlética PONTE PRETA"): ("Ponte Preta", None),
    ("SP", "Associação PORTUGUESA de Desportos"): ("Portuguesa", "portuguesa"),
    ("SP", "GUARANI Futebol Clube"): ("Guarani", "guarani"),
    ("SP", "SANTOS Futebol Clube"): ("Santos", "santos"),
    ("SP", "SÃO PAULO Futebol Clube"): ("São Paulo-SP", "sao_paulo"),
    ("SP", "Sociedade Esportiva PALMEIRAS"): ("Palmeiras", "palmeiras"),
    ("SP", "Sport Club CORINTHIANS Paulista"): ("Corinthians", "corinthians"),
    ("RJ", "AMÉRICA Futebol Clube"): ("América-RJ", None),
    ("RJ", "BOTAFOGO de Futebol e Regatas"): ("Botafogo-RJ", "botafogo"),
    ("RJ", "Clube de Regatas FLAMENGO"): ("Flamengo-RJ", "flamengo"),
    ("RJ", "Clube de Regatas VASCO DA GAMA"): ("Vasco da Gama", "vasco"),
    ("RJ", "FLUMINENSE Futebol Clube"): ("Fluminense", "fluminense"),
    ("RS", "GRÊMIO Foot-Ball Porto Alegrense"): ("Grêmio", "gremio"),
    ("RS", "Sport Club INTERNACIONAL"): ("Internacional", "internacional"),
    ("RS", "Sport Club SÃO PAULO"): ("São Paulo-RS", None),
    ("BA", "Esporte Clube BAHIA"): ("Bahia", "bahia"),
    ("BA", "Esporte Clube VITÓRIA"): ("Vitória", "vitoria"),
    ("CE", "CEARÁ Sporting Clube"): ("Ceará", "ceara"),
    ("CE", "FERROVIÁRIO Atlético Clube"): ("Ferroviário", None),
    ("GO", "ATLÉTICO Clube Goianiense"): ("Atlético-GO", None),
    ("GO", "VILA NOVA Futebol Clube"): ("Vila Nova", None),
    ("MG", "Clube ATLÉTICO Mineiro"): ("Atlético-MG", "atletico_mg"),
    ("MG", "CRUZEIRO Esporte Clube"): ("Cruzeiro", "cruzeiro"),
    ("PR", "COLORADO Esporte Clube"): ("Colorado", None),
    ("PR", "CORITIBA Foot Ball Club"): ("Coritiba", "coritiba"),
    ("PE", "Clube NÁUTICO Capibaribe"): ("Náutico", None),
    ("PE", "SANTA CRUZ Futebol Clube"): ("Santa Cruz", None),
    ("AL", "Clube de Regatas Brasil - CRB"): ("CRB", None),
    ("AM", "NACIONAL Futebol Clube"): ("Nacional", None),
    ("DF", "Sociedade Esportiva do GAMA"): ("Gama", None),
    ("ES", "Associação DESPORTIVA Ferroviária"): ("Desportiva", None),
    ("MA", "MARANHÃO Atlético Clube"): ("Maranhão", None),
    ("MT", "MIXTO Esporte Clube"): ("Mixto", None),
    ("MS", "OPERÁRIO Futebol Clube"): ("Operário-MS", None),
    ("PA", "Clube do REMO"): ("Remo", None),
    ("PB", "BOTAFOGO Futebol Clube"): ("Botafogo-PB", None),
    ("PI", "Esporte Clube FLAMENGO"): ("Flamengo-PI", None),
    ("RN", "AMÉRICA Futebol Clube"): ("América-RN", None),
    ("SC", "JOINVILLE Esporte Clube"): ("Joinville", None),
    ("SE", "Associação Olímpica de ITABAIANA"): ("Itabaiana", None),
}
# A UF dessa lista vem do sufixo literal da localização, não de um cabeçalho estadual.
PRATA_PATH = {
    ("AMÉRICA Futebol Clube", "São José do Rio Preto-SP"): ("América-SP", "SP", None, "L"),
    ("AMERICANO Futebol Clube", "Campos-RJ"): ("Americano", "RJ", None, "F"),
    ("BANGU Esporte Clube", "Rio de Janeiro-RJ"): ("Bangu", "RJ", None, "J"),
    ("SPORT Clube do Recife", "Recife-PE"): ("Sport", "PE", "sport", "H"),
}
ANNOTATIONS = {
    "B": ("[Amarildo]                                used an ineligible player]",
          "[Triel, Edinho-Flamengo-PI    (Own Goal).", "Flamengo-PI: Caíco."),
    "C": ("[Serginho (2), Orlando Fumaça, Zé Mário, Parraga, Deca-Bota (Own Goal);  Zé",
          "Eduardo, Nicácio]", "Moved Matches", "[Aílton-Itabaiana (Own Goal), Osvaldo, Odirlei;  Mica."),
    "K": ("[Cacildo, Botelho, Zuza;  Almir.",),
}
AWARDED_B = re.compile(r"^Vila Nova\s+awd\s+Vitória\s+\[awarded 0-1, orginally 1-0, V\.Nova$")
TIE_MARKER = "Tiebreaking mathch for second place in Group I"
PRATA_MARKER = "Teams qualified from Taça de Prata to Second Phase"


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
    if left or len(rows) != 40 or used_states != STATES.keys():
        raise ValueError("Composição estadual incompleta")
    return rows


def _prata_roster(lines):
    rows = {}
    seen = set()
    for line in lines:
        coordinate = _literal(line)
        if coordinate not in PRATA_PATH or coordinate in seen:
            raise ValueError(f"Entrada da Taça de Prata não documentada ou duplicada: {coordinate}")
        seen.add(coordinate)
        label, uf, club_id, group = PRATA_PATH[coordinate]
        rows[label] = {"source_name": coordinate[0], "source_location": coordinate[1], "source_jurisdiction": None,
                       "source_uf": uf, "club_id": club_id,
                       "entry_route": "taca_de_prata_to_second_phase", "route_context_source_url": GROUP_J_SOURCE,
                       "expected_group": group}
    if seen != PRATA_PATH.keys():
        raise ValueError("Lista de ingressos da Taça de Prata incompleta")
    return rows


def _table(lines, size, expected_played):
    rows = {}
    for line in lines:
        if re.fullmatch(r"-+", line):
            continue
        m = TABLE_ROW.fullmatch(line)
        if not m:
            raise ValueError(f"Tabela não reconhecida: {line}")
        rank, label, played, won, drawn, lost, qualified = m.groups()
        if (int(rank) != len(rows) + 1 or label in rows or int(played) != expected_played
                or sum(map(int, (won, drawn, lost))) != int(played)):
            raise ValueError("Tabela inconsistente")
        rows[label] = bool(qualified)
    if len(rows) != size or sum(rows.values()) != (7 if size == 10 else 2):
        raise ValueError("Número de equipes ou classificações divergente")
    return rows


def _games(lines, key, size):
    day, round_no = None, None
    rounds, games, notes = [], [], []
    awards = []
    for line in lines:
        if heading := ROUND.fullmatch(line):
            round_no = int(heading[1])
            rounds.append(round_no)
        elif date_marker := DATE.fullmatch(line):
            day = date_marker[1]
        elif line in ANNOTATIONS.get(key, ()):
            notes.append(line)
        elif line.startswith("[") and line.endswith("]"):
            continue
        elif key == "B" and day == "Mar 9" and AWARDED_B.fullmatch(line):
            awards.append({"date_label": day, "home_source": "Vila Nova", "away_source": "Vitória",
                           "source_line": line, "played_score_in_note": [1, 0],
                           "awarded_score_in_note": [0, 1],
                           "contemporary_source_url": "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1980/03/DIARIO_DA_MANHA_1980_03_26.pdf#page=8"})
        elif (m := GAME.fullmatch(line)) and day and round_no:
            games.append((m[1], m[4]))
        else:
            raise ValueError(f"Linha de confronto não reconhecida: {line}")
    pair_counts = Counter(frozenset(p) for p in games)
    for row in awards:
        pair_counts[frozenset((row["home_source"], row["away_source"]))] += 1
    multiplicity = 1 if size == 10 else 2
    teams = {name for pair in games for name in pair}
    if (rounds != list(range(1, (9 if size == 10 else 6) + 1))
            or notes != list(ANNOTATIONS.get(key, ())) or len(awards) != int(key == "B")
            or len(teams) != size or len(pair_counts) != size * (size - 1) // 2
            or any(len(pair) != 2 or not pair <= teams or count != multiplicity
                   for pair, count in pair_counts.items())):
        raise ValueError("Número de confrontos, grupos, rodadas ou notas divergente")
    return teams, len(games), awards


def _block(lines, key, size, source_group):
    table_at = lines.index("Table")
    match_lines = lines[:table_at]
    tie_break = None
    if key == "I":
        split = match_lines.index(TIE_MARKER)
        marker, *tail = match_lines[split:]
        if (len(tail) != 3 or tail[0] != "[May 7 - at Parque Antarctica, São Paulo (SP)]"
                or not re.fullmatch(r"Guarani\s+3-2\s+América-RJ", tail[1])
                or not tail[2].startswith("[") or not tail[2].endswith("]")):
            raise ValueError("Desempate da segunda fase divergente")
        tie_break = {"source_marker": marker, "source_match": tail[1], "date_and_place_source": tail[0]}
        match_lines = match_lines[:split]
    heading_anomaly = None
    if key == "F":
        if match_lines[-1] != "Group F":
            raise ValueError("Segunda ocorrência do cabeçalho F divergente")
        match_lines = match_lines[:-1]
        heading_anomaly = "duplicate_heading_before_table"
    if key == "J":
        heading_anomaly = "source_heading_absent"
    table = _table(lines[table_at + 1:], size, 9 if size == 10 else 6)
    names, game_count, awards = _games(match_lines, key, size)
    if key == "J" and names != {"Bangu", "Flamengo-RJ", "Palmeiras", "Santa Cruz"}:
        raise ValueError("Grupo J derivado não corresponde à fonte contemporânea")
    if key == "F" and names != {"Americano", "Botafogo-RJ", "Ceará", "São Paulo-SP"}:
        raise ValueError("Grupo F não corresponde ao cabeçalho repetido")
    if names != table.keys():
        raise ValueError("Clubes da tabela e dos jogos divergem")
    summary = {"source_group": source_group, "participants": len(names), "regular_score_fixtures": game_count,
               "awarded_records": awards, "tie_break_fixture": tie_break}
    if heading_anomaly is not None:
        summary["heading_anomaly"] = heading_anomaly
    if key == "J":
        summary["derived_group_source_urls"] = [GROUP_J_SOURCE, GROUP_J_CORROBORATION]
    return table, summary


def _phase_two(lines):
    expected = ["E", "F", "G", "H", "I", None, "K", "L"]
    by_group = {}
    start = 0
    for key, literal in zip("EFGHIJKL", expected, strict=True):
        if literal is not None:
            if lines[start] != f"Group {literal}":
                raise ValueError("Cabeçalho de segunda fase divergente")
            start += 1
        elif lines[start] != "Round 1":
            raise ValueError("Bloco sem cabeçalho de segunda fase não encontrado")
        table_at = lines.index("Table", start)
        end = table_at + 1
        while end < len(lines) and (TABLE_ROW.fullmatch(lines[end]) or re.fullmatch(r"-+", lines[end])):
            end += 1
        by_group[key] = _block(lines[start:end], key, 4, literal)
        start = end
    if start != len(lines):
        raise ValueError("Linhas de segunda fase não classificadas")
    return by_group


def review_lines(lines, catalog_ids):
    phase1 = lines.index("First Phase")
    phase2 = lines.index("Second Phase", phase1)
    phase3 = lines.index("Third Phase", phase2)
    roster_at = lines.index("Participants", 0, phase1)
    if lines[roster_at + 1] != "Teams selected by record on previous state championship-":
        raise ValueError("Origem do roster estadual divergente")
    state_roster = _state_roster(lines[roster_at + 2:phase1])
    if lines[phase2 + 1] != PRATA_MARKER:
        raise ValueError("Origem dos ingressos da segunda fase divergente")
    second_first = lines.index("Group E", phase2, phase3)
    prata_roster = _prata_roster(lines[phase2 + 2:second_first])
    first_starts = [lines.index(f"Group {k}", phase1, phase2) for k in "ABCD"] + [phase2]
    first = {k: _block(lines[a + 1:b], k, 10, k)
             for k, a, b in zip("ABCD", first_starts[:-1], first_starts[1:], strict=True)}
    second = _phase_two(lines[second_first:phase3])
    first_labels = [label for table, _ in first.values() for label in table]
    second_labels = [label for table, _ in second.values() for label in table]
    qualified = {label for table, _ in first.values() for label, qualifies in table.items() if qualifies}
    if (len(set(first_labels)) != 40 or set(first_labels) != state_roster.keys()
            or len(set(second_labels)) != 32 or len(qualified) != 28
            or qualified & prata_roster.keys() or set(second_labels) != qualified | prata_roster.keys()):
        raise ValueError("Conjunto de clubes e ingressos efetivos divergem")
    participants = []
    for phase, group_list, source in ((1, first, state_roster), (2, second, prata_roster)):
        for group, (table, _) in group_list.items():
            for label in table:
                if label not in source:
                    continue
                row = dict(source[label])
                if phase == 2 and row.pop("expected_group") != group:
                    raise ValueError("Clube vindo da Taça de Prata em grupo divergente")
                if label == "Bangu":
                    if (phase, group, group_list[group][1]["source_group"], row["source_name"],
                            row["source_location"], row["source_uf"], row["club_id"], row["entry_route"]) != (
                                2, "J", None, "BANGU Esporte Clube", "Rio de Janeiro-RJ", "RJ",
                                None, "taca_de_prata_to_second_phase"):
                        raise ValueError("Coordenada de ingresso do Bangu em 1980 divergente")
                    row.update(club_id="bangu", identity_evidence_url="https://www.fferj.com.br/Noticias/View/21454")
                participants.append({**row, "entry_group": group, "source_group": group_list[group][1]["source_group"],
                                     "group_match_label": label, "entry_phase": phase,
                                     "status": "candidate_requires_review", "approved": False})
    ids = [r["club_id"] for r in participants if r["club_id"] is not None]
    if len(set(ids)) != len(ids) or not set(ids) <= catalog_ids:
        raise ValueError("ID canônico inválido ou repetido")
    return {"competition_context": "Campeonato Brasileiro — Taça de Ouro",
            "participants": participants, "state_roster_entries": len(state_roster),
            "prata_to_ouro_entries": len(prata_roster), "mapped_count": len(ids),
            "group_evidence": {**{k: s for k, (_, s) in first.items()}, **{k: s for k, (_, s) in second.items()}},
            "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [e for e in inventory["evidence"] if e["year"] == YEAR and e["evidence_id"] == EVIDENCE]
    if (len(entries) != 1 or entries[0]["edition_id"] != EDITION or entries[0]["file"] != ARCHIVE
            or entries[0]["source_id"] != EVIDENCE):
        raise ValueError("Inventário de 1980 divergente")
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
