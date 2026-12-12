"""Participações documentais da Taça de Ouro de 1981."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import DATE, GAME, ROSTER_ITEM, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEAR = 1981
EDITION = "brasileirao:1981"
EVIDENCE = "rsssf-a-1981"
GROUP_G_SOURCE = "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1981/03/DIARIO_DA_MANHA_1981_03_28.pdf#page=17"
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
TABLE_ROW = re.compile(r"^(\d+)-(.+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+\d+\s*-\s*\d+\s+\d+(?:\s+\[[^\]]+\])?(?:\s+(Qualified))?$")
ROUND = re.compile(r"^Round (\d+)$")
ROSTER_MAP = {
    ("SP", "Associação Atlética INTERNACIONAL"): ("Internacional-SP", None),
    ("SP", "Associação Atlética PONTE PRETA"): ("Ponte Preta", None),
    ("SP", "Associação PORTUGUESA de Desportos"): ("Portuguesa", "portuguesa"),
    ("SP", "SANTOS Futebol Clube"): ("Santos", "santos"),
    ("SP", "SÃO PAULO Futebol Clube"): ("São Paulo", "sao_paulo"),
    ("SP", "Sport Club CORINTHIANS Paulista"): ("Corinthians", "corinthians"),
    ("RJ", "BANGU Atlético Clube"): ("Bangu", "bangu"),
    ("RJ", "BOTAFOGO de Futebol e Regatas"): ("Botafogo", "botafogo"),
    ("RJ", "Clube de Regatas FLAMENGO"): ("Flamengo", "flamengo"),
    ("RJ", "Clube de Regatas VASCO DA GAMA"): ("Vasco da Gama", "vasco"),
    ("RJ", "FLUMINENSE Futebol Clube"): ("Fluminense", "fluminense"),
    ("RS", "GRÊMIO Foot-Ball Porto Alegrense"): ("Grêmio", "gremio"),
    ("RS", "Sport Club INTERNACIONAL"): ("Internacional-RS", "internacional"),
    ("BA", "Esporte Clube GALÍCIA"): ("Galícia", None),
    ("BA", "Esporte Clube VITÓRIA"): ("Vitória", "vitoria"),
    ("CE", "FORTALEZA Esporte Clube"): ("Fortaleza", "fortaleza"),
    ("CE", "FERROVIÁRIO Atlético Clube"): ("Ferroviário", None),
    ("GO", "GOIÁS Esporte Clube"): ("Goiás", None),
    ("GO", "VILA NOVA Futebol Clube"): ("Vila Nova", None),
    ("MG", "Clube ATLÉTICO Mineiro"): ("Atlético-MG", "atletico_mg"),
    ("MG", "CRUZEIRO Esporte Clube"): ("Cruzeiro", "cruzeiro"),
    ("PR", "COLORADO Esporte Clube"): ("Colorado", None),
    ("PR", "Esporte Clube PINHEIROS"): ("Pinheiros", None),
    ("PE", "SANTA CRUZ Futebol Clube"): ("Santa Cruz", None),
    ("PE", "SPORT Clube do Recife"): ("Sport", "sport"),
    ("AL", "Clube de Regatas Brasil - CRB"): ("CRB", None),
    ("AM", "NACIONAL Futebol Clube"): ("Nacional", None),
    ("DF", "BRASÍLIA Esporte Clube"): ("Brasília", None),
    ("ES", "Associação DESPORTIVA Ferroviária"): ("Desportiva", None),
    ("MA", "SAMPAIO CORRÊA Futebol Clube"): ("Sampaio Corrêa", None),
    ("MT", "MIXTO Esporte Clube"): ("Mixto", None),
    ("MS", "OPERÁRIO Futebol Clube"): ("Operário-MS", None),
    ("PA", "PAYSANDU Sport Club"): ("Paysandu", None),
    ("PB", "CAMPINENSE Clube"): ("Campinense", None),
    ("PI", "RIVER Atlético Clube"): ("River", None),
    ("RN", "AMÉRICA Futebol Clube"): ("América-RN", None),
    ("SC", "JOINVILLE Esporte Clube"): ("Joinville", None),
    ("SE", "Associação Olímpica de ITABAIANA"): ("Itabaiana", None),
}
PRIOR_PRATA = {
    ("LONDRINA Esporte Clube", "Londrina-PR"): ("Londrina", "PR", None, "A"),
    ("Centro Sportivo Alagoano - CSA", "Maceió-AL"): ("CSA", "AL", None, "C"),
}
CURRENT_PRATA = {
    ("Clube NÁUTICO Capibaribe", "Recife-PE"): ("Náutico", "PE", None, "H"),
    ("Esporte Clube BAHIA", "Salvador-BA"): ("Bahia", "BA", "bahia", "F"),
    ("Sociedade Esportiva PALMEIRAS", "São Paulo-SP"): ("Palmeiras", "SP", "palmeiras", "J"),
    ("UBERABA Sport Club", "Uberaba-MG"): ("Uberaba", "MG", None, "L"),
}
PRIOR_PRATA_MARKER = "Teams qualified due to record on 1980 Taça de Prata"
CURRENT_PRATA_MARKER = "Teams qualified from Taça de Prata"
RAW_FIXTURE_LABELS = {
    ("D", "Feb 14", "CRB", "2", "3", "Flamengo]"): "Flamengo",
    ("F", "Mar 15", "Ponte Preta", "2", "1", "Corinthiians"): "Corinthians",
    ("J", "Apr 4", "Sport", "0", "0", "Internacional"): "Internacional-RS",
}
MULTILINE_D = ("[Roberto Biônico (2), Miro, João Paulo, Carlos Silva;  Miro, Joãozinho", "Paulista]")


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
    rounds, fixtures, notes, literal_exceptions = [], [], [], []
    for line in lines:
        if heading := ROUND.fullmatch(line):
            round_no = int(heading[1])
            rounds.append(round_no)
        elif marker := DATE.fullmatch(line):
            day = marker[1]
        elif key == "D" and line in MULTILINE_D:
            notes.append(line)
        elif line.startswith("[") and line.endswith("]"):
            continue
        elif (m := GAME.fullmatch(line)) and day and round_no:
            home, away = m[1], m[4]
            coordinate = (key, day, home, m[2], m[3], away)
            if coordinate in RAW_FIXTURE_LABELS:
                away = RAW_FIXTURE_LABELS[coordinate]
                literal_exceptions.append({"source_fixture": line, "derived_away_label": away, "date_label": day})
            fixtures.append((home, away))
        else:
            raise ValueError(f"Confronto não reconhecido: {line}")
    pairs = Counter(frozenset(pair) for pair in fixtures)
    teams = {name for pair in fixtures for name in pair}
    if (rounds != list(range(1, (9 if size == 10 else 6) + 1))
            or notes != (list(MULTILINE_D) if key == "D" else [])
            or len(literal_exceptions) != int(key in {"D", "F", "J"}) or len(teams) != size
            or len(pairs) != size * (size - 1) // 2
            or any(len(pair) != 2 or count != (1 if size == 10 else 2) for pair, count in pairs.items())):
        raise ValueError("Cobertura de jogos ou grafias literais divergente")
    return teams, len(fixtures), literal_exceptions


def _block(lines, key, size, source_group):
    at = lines.index("Table")
    table = _table(lines[at + 1:], size, 9 if size == 10 else 6)
    names, count, exceptions = _games(lines[:at], key, size)
    if names != table.keys():
        raise ValueError("Clubes nas partidas e tabelas divergem")
    summary = {"source_group": source_group, "participants": len(names), "score_fixtures": count,
               "literal_fixture_exceptions": exceptions}
    if key == "G":
        if names != {"Vitória", "Paysandu", "Portuguesa", "Fluminense"}:
            raise ValueError("Composição do Grupo G derivado diverge da fonte contemporânea")
        summary.update(heading_anomaly="source_heading_absent", derived_group_source_url=GROUP_G_SOURCE)
    return table, summary


def _phase_two(lines):
    expected = ["E", "F", None, "H", "I", "J", "K", "L"]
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
    end = lines.index("1/8 Finals", phase2)
    start = lines.index("Participants", 0, phase1)
    if lines[start + 1] != "Teams selected by record on previous state championship":
        raise ValueError("Origem do roster estadual divergente")
    prior_at = lines.index(PRIOR_PRATA_MARKER, start, phase1)
    state = _state_roster(lines[start + 2:prior_at])
    prior = _prata_roster(lines[prior_at + 1:phase1], PRIOR_PRATA, "prior_year_taca_de_prata")
    if lines[phase2 + 1] != CURRENT_PRATA_MARKER:
        raise ValueError("Origem dos ingressos da segunda fase divergente")
    second_first = lines.index("Group E", phase2, end)
    current = _prata_roster(lines[phase2 + 2:second_first], CURRENT_PRATA, "current_taca_de_prata_to_second_phase")
    first_starts = [lines.index(f"Group {k}", phase1, phase2) for k in "ABCD"] + [phase2]
    first = {k: _block(lines[a + 1:b], k, 10, k)
             for k, a, b in zip("ABCD", first_starts[:-1], first_starts[1:], strict=True)}
    second = _phase_two(lines[second_first:end])
    initial = state | prior
    first_labels = [label for table, _ in first.values() for label in table]
    second_labels = [label for table, _ in second.values() for label in table]
    qualified = {label for table, _ in first.values() for label, qualifies in table.items() if qualifies}
    if (len(set(first_labels)) != 40 or set(first_labels) != initial.keys()
            or len(set(second_labels)) != 32 or len(qualified) != 28
            or initial.keys() & current.keys() or set(second_labels) != qualified | current.keys()):
        raise ValueError("Conjunto de clubes e ingressos efetivos divergem")
    participants = []
    for phase, group_list, source in ((1, first, initial), (2, second, current)):
        for group, (table, summary) in group_list.items():
            for label in table:
                if label not in source:
                    continue
                row = dict(source[label])
                if "expected_group" in row and row.pop("expected_group") != group:
                    raise ValueError("Clube vindo da Taça de Prata em grupo divergente")
                if label == "Bangu" and (phase, group, row["entry_route"]) != (1, "A", "state_roster"):
                    raise ValueError("Coordenada de ingresso do Bangu divergente")
                participants.append({**row, "entry_group": group, "source_group": summary["source_group"],
                                     "group_match_label": label, "entry_phase": phase,
                                     "status": "candidate_requires_review", "approved": False})
    ids = [r["club_id"] for r in participants if r["club_id"] is not None]
    if len(set(ids)) != len(ids) or not set(ids) <= catalog_ids:
        raise ValueError("ID canônico inválido ou repetido")
    return {"competition_context": "Campeonato Brasileiro — Taça de Ouro", "participants": participants,
            "state_roster_entries": len(state), "prior_prata_entries": len(prior),
            "current_prata_to_ouro_entries": len(current), "mapped_count": len(ids),
            "group_evidence": {**{k: s for k, (_, s) in first.items()}, **{k: s for k, (_, s) in second.items()}},
            "approved_results": 0, "ranking_authorized": False}


def _crosscheck_current_prata_routes(participants):
    # Anexo I, Ouro art. 6º e Prata art. 7º: grupos de origem/destino.
    expected = (("G", "F", "Bahia"), ("H", "H", "Náutico"),
                ("I", "J", "Palmeiras"), ("J", "L", "Uberaba"))
    entries = [r for r in participants if r["entry_phase"] == 2]
    observed = {(r["entry_group"], r["group_match_label"]) for r in entries}
    if len(entries) != len(expected) or observed != {(dest, club) for _, dest, club in expected}:
        raise ValueError("Ingressos da Prata não coincidem com a regra e as tabelas verificadas")
    return {
        "scope": "ingressos_na_mesma_edicao_sem_inferencia_de_descenso",
        "regulation": {
            "source_url": "https://www.spfcpedia.com.br/ebooks/site/Regulamento-Campeonato-Brasileiro_1981.pdf",
            "sha256": "5f38975c57aeee15c64c007f007c948be05e69c7deb75c93aa4a09822bb64197",
            "ouro_articles_pdf_pages": [29, 30], "prata_article_7_pdf_page": 37,
        },
        "prata_table": {
            "source_url": "https://rsssfbrasil.com/tablesae/br1981l2.htm",
            "sha256": "67fa371d47d24e8cd67e9b133c54db463efefa5915da8b1a68b8e1b5674ce5e9",
        },
        "routes": [{"prata_group": src, "ouro_group": dest, "club": club}
                   for src, dest, club in expected],
    }


def build_review(*, root=ROOT):
    root = Path(root)
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [e for e in inventory["evidence"] if e["year"] == YEAR and e["evidence_id"] == EVIDENCE]
    if (len(entries) != 1 or entries[0]["edition_id"] != EDITION or entries[0]["file"] != ARCHIVE
            or entries[0]["source_id"] != EVIDENCE):
        raise ValueError("Inventário de 1981 divergente")
    validate_evidence_inventory({"schema_version": inventory["schema_version"], "evidence": entries}, root)
    entry = entries[0]
    with ZipFile(root / ARCHIVE) as bundle:
        raw = bundle.read(entry["archive_member"])
    if sha256(raw).hexdigest() != entry["sha256"]:
        raise ValueError("SHA-256 do membro não corresponde ao inventário")
    clubs = {c["id"] for c in json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]}
    review = review_lines(_archive_lines(raw), clubs)
    return {"schema_version": 1, "year": YEAR, "edition_id": EDITION, "evidence_id": EVIDENCE,
            "source_url": entry["source_url"], "archived_sha256": entry["sha256"],
            "documented_current_prata_routes": _crosscheck_current_prata_routes(review["participants"]),
            **review}


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
