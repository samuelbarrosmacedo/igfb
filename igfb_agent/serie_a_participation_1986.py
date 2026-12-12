"""Participações documentais de 1986; não decide critérios sobre 1987."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import DATE, GAME, ROSTER_ITEM, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEAR = 1986
EDITION = "brasileirao:1986"
EVIDENCE = "rsssf-a-1986"
MAIN = "Chave 1 - Main Tournament (First Level)"
PARALLEL = "Chave 2 - Parallel Tournament (Second Level)"
FINAL_MAIN = "Participants of the Main Tournament (First Level)"
FINAL_PARALLEL = "Participants of the Parallel Tournament (Second Level)"
GROUP_I_SOURCE = "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1986/11/DIARIO_DA_MANHA_1986_11_17.pdf#page=8"
PLACAR_GUIDE = "https://placar.com.br/revista/edicao-849/"
PARALLEL_CONTEXT = "https://hemeroteca-pdf.bn.gov.br/325538/per325538_1986_01547.pdf#page=16"
ROUTES = (
    ("Defending Champions (1)", "defending_champion", 1),
    ("1985 Taça de Ouro Runner-up (1)", "previous_runner_up", 1),
    ("Teams selected by record on 1985 state championship (22)", "state_roster", 22),
    ("Teams chosen by record on CBF's historical ranking (19)", "source_historical_ranking", 19),
    ("Team qualified from 1985 Taça de Prata (2nd level) (1)", "prior_taca_de_prata", 1),
)
CROSSOVER = {"Treze": ("E", "I"), "Central": ("F", "J"),
             "Internacional-SP": ("G", "K"), "Criciúma": ("H", "L")}
ROUND = re.compile(r"^Round \d+$")
TABLE_ROW = re.compile(r"^(\d+)-(.+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+\d+\s*-\s*\d+\s+\d+(.*)$")
ALTERNATE_NOTE = re.compile(r"^(.+?)\s+(\(according(?:o)? to CBF's Annual Report: \d+-\d+\))$")
SPECIAL = {
    "B": {"Joinville": ("awd", "Sergipe")},
    "G": {"Mixto": ("wo-1", "Internacional-SP"), "Uberlândia": ("n/p", "Ubiratan")},
}
NOTES = {
    "B": ("[Mirandinha; Nininho]                    player been caught in doping probe, orignally", "1-1]"),
}
ROSTER = {
    ("A Desportiva FVRD", "ES"): ("Desportiva", None),
    ("A Portuguesa de Desportos", "SP"): ("Portuguesa", "portuguesa"),
    ("AA Internacional", "SP"): ("Internacional-SP", None),
    ("AA Ponte Preta", "SP"): ("Ponte Preta", None),
    ("AD Confiança", "SE"): ("Confiança", None),
    ("AE Catuense", "BA"): ("Catuense", None),
    ("Alecrim FC", "RN"): ("Alecrim", None),
    ("Americano FC", "RJ"): ("Americano", None),
    ("América FC", "MG"): ("América-MG", None),
    ("América FC", "RJ"): ("América-RJ", None),
    ("América FC", "RN"): ("América-RN", None),
    ("Anápolis FC", "GO"): ("Anápolis", None),
    ("Atlético C Goianiense", "GO"): ("Atlético-GO", None),
    ("Atlético Rio Negro C", "AM"): ("Rio Negro", None),
    ("Avaí FC", "SC"): ("Avaí", None),
    ("Bangu AC", "RJ"): ("Bangu", None),
    ("Botafogo FC", "PB"): ("Botafogo-PB", None),
    ("Botafogo FR", "RJ"): ("Botafogo-RJ", "botafogo"),
    ("C Atlético Mineiro", "MG"): ("Atlético-MG", "atletico_mg"),
    ("C Atlético Paranaense", "PR"): ("Atlético-PR", "athletico_pr"),
    ("C Náutico Capibaribe", "PE"): ("Náutico", None),
    ("CA Juventus", "SP"): ("Juventus", None),
    ("CE Operário Varzea-grandense", "MT"): ("Operário-MT", None),
    ("CE Operário Varzeograndense", "MT"): ("Operário-MT", None),
    ("CN Marcílio Dias", "SC"): ("Marcílio Dias", None),
    ("CR Flamengo", "RJ"): ("Flamengo", "flamengo"),
    ("CR Vasco da Gama", "RJ"): ("Vasco da Gama", "vasco"),
    ("CS Sergipe", "SE"): ("Sergipe", None),
    ("Cascavel EC", "PR"): ("Cascavel", None),
    ("Ceará SC", "CE"): ("Ceará", "ceara"),
    ("Central SC", "PE"): ("Central", None),
    ("Centro Sportivo Alagoano", "AL"): ("CSA", None),
    ("Clube Atlético Mineiro", "MG"): ("Atlético-MG", "atletico_mg"),
    ("Clube Náutico Capibaribe", "PE"): ("Náutico", None),
    ("Clube de Regatas Brasil", "AL"): ("CRB", None),
    ("Clube do Remo", "PA"): ("Remo", None),
    ("Coritiba FC", "PR"): ("Coritiba", "coritiba"),
    ("Criciúma EC", "SC"): ("Criciúma", None),
    ("Cruzeiro EC", "MG"): ("Cruzeiro", "cruzeiro"),
    ("EC Bahia", "BA"): ("Bahia", "bahia"),
    ("EC Comercial", "MS"): ("Comercial", None),
    ("EC Goiás", "GO"): ("Goiás", None),
    ("EC Juventude", "RS"): ("Juventude", "juventude"),
    ("EC Novo Hamburgo", "RS"): ("Novo Hamburgo", None),
    ("EC Pinheiros", "PR"): ("Pinheiros", None),
    ("EC Santo André", "SP"): ("Santo André", None),
    ("EC Vitória", "BA"): ("Vitória", "vitoria"),
    ("Ferroviário AC", "CE"): ("Ferroviário", None),
    ("Fluminense FC", "BA"): ("Fluminense-BA", None),
    ("Fluminense FC", "RJ"): ("Fluminense-RJ", "fluminense"),
    ("Fortaleza EC", "CE"): ("Fortaleza", "fortaleza"),
    ("GE Brasil", "RS"): ("Brasil", None),
    ("Goiás EC", "GO"): ("Goiás", None),
    ("Goytacaz FC", "RJ"): ("Goytacaz", None),
    ("Grêmio FBPA", "RS"): ("Grêmio", "gremio"),
    ("Guarani FC", "SP"): ("Guarani", "guarani"),
    ("Guarany SC", "CE"): ("Guarany", None),
    ("Itumbiara EC", "GO"): ("Itumbiara", None),
    ("Joinville EC", "SC"): ("Joinville", None),
    ("Londrina EC", "PR"): ("Londrina", None),
    ("Maranhão AC", "MA"): ("Maranhão", None),
    ("Mixto EC", "MT"): ("Mixto", None),
    ("Moto Clube", "MA"): ("Moto Clube", None),
    ("Nacional FC", "AM"): ("Nacional", None),
    ("Operário FC", "MS"): ("Operário-MS", None),
    ("Paysandu SC", "PA"): ("Paysandu", None),
    ("Piauí EC", "PI"): ("Piauí", None),
    ("Rio Branco AC", "ES"): ("Rio Branco", None),
    ("River AC", "PI"): ("River", None),
    ("SC Corinthians Paulista", "SP"): ("Corinthians", "corinthians"),
    ("SC Internacional", "RS"): ("Internacional-RS", "internacional"),
    ("SE Palmeiras", "SP"): ("Palmeiras", "palmeiras"),
    ("Sampaio Corrêa FC", "MA"): ("Sampaio Corrêa", None),
    ("Santa Cruz FC", "PE"): ("Santa Cruz", None),
    ("Santos FC", "SP"): ("Santos", "santos"),
    ("Sobradinho EC", "DF"): ("Sobradinho", None),
    ("Sport Club Belém", "PA"): ("Sport Belém", None),
    ("Sport Clube do Recife", "PE"): ("Sport", "sport"),
    ("São Paulo FC", "SP"): ("São Paulo", "sao_paulo"),
    ("Taguatinga EC", "DF"): ("Taguatinga", None),
    ("Treze FC", "PB"): ("Treze", None),
    ("Tuna Luso Brasileira", "PA"): ("Tuna Luso", None),
    ("Uberlândia EC", "MG"): ("Uberlândia", None),
    ("Ubiratan EC", "MS"): ("Ubiratan", None),
    ("Bangu Atlético Clube", "RJ"): ("Bangu", None),
}


def _raw_identity(name, location):
    uf = location.split("-")[-1]
    if (name, location) == ("Bangu Atlético Clube", "Rio de Janeiro"):
        return "Bangu", {"source_name": name, "source_location": location, "source_uf": None,
                         "club_id": None}
    if (name, uf) not in ROSTER:
        raise ValueError(f"Identidade literal não reconhecida: {name} ({location})")
    label, cid = ROSTER[(name, uf)]
    return label, {"source_name": name, "source_location": location, "source_uf": uf, "club_id": cid}


def _main_roster(lines):
    if lines[0] != "Groups A/B/C/D (First Level)":
        raise ValueError("Cabeçalho de roster principal divergente")
    rows, offset = {}, 1
    for header, route, count in ROUTES:
        if lines[offset] != header:
            raise ValueError("Cabeçalho de rota de ingresso divergente")
        for line in lines[offset + 1:offset + count + 1]:
            m = ROSTER_ITEM.fullmatch(line)
            if not m:
                raise ValueError(f"Linha de ingresso não reconhecida: {line}")
            label, row = _raw_identity(*(x.strip() for x in m.groups()))
            if label in rows:
                raise ValueError("Clube duplicado nas rotas de ingresso")
            rows[label] = {**row, "entry_route": route}
        offset += count + 1
    if offset != len(lines):
        raise ValueError("Linhas adicionais no roster principal")
    return rows


def _group_roster(lines):
    if lines[0] != "Participants":
        raise ValueError("Roster de grupo sem marcador original")
    rows = {}
    for line in lines[1:]:
        matches = list(ROSTER_ITEM.finditer(line))
        if (not matches or len(matches) > 2 or matches[0].start() or matches[-1].end() != len(line)
                or any(a.end() != b.start() for a, b in zip(matches, matches[1:]))):
            raise ValueError(f"Linha de roster de grupo não reconhecida: {line}")
        for item in matches:
            label, row = _raw_identity(*(part.strip() for part in item.groups()))
            if label in rows:
                raise ValueError("Clube duplicado no roster de grupo")
            rows[label] = row
    return rows


def _table_alias(raw, group):
    if group == "E" and raw == "Guarany-CE":
        return "Guarany"
    if group == "C" and raw == "Rio Branco-ES":
        return "Rio Branco"
    if group == "H" and raw == "Brasil (Pelotas)":
        return "Brasil"
    if group == "J" and raw == "Fluminense":
        return "Fluminense-RJ"
    if group == "L" and raw == "Rio Branco-ES":
        return "Rio Branco"
    if group == "final":
        return {"Rio Branco-ES": "Rio Branco", "Nacional-AM": "Nacional", "Comercial-MS": "Comercial"}.get(raw, raw)
    return raw


def _table(lines, group, size):
    rows = {}
    for line in lines:
        if re.fullmatch(r"(?:-\s*)+", line):
            continue
        if group == "F" and line == "Central won the tie-breaking draw to determine 1st place":
            continue
        if group == "final" and line.startswith("* - Teams that supposedly"):
            continue
        m = TABLE_ROW.fullmatch(line)
        if not m:
            raise ValueError(f"Tabela não reconhecida em {group}: {line}")
        rank, raw, played, won, drawn, lost, tail = m.groups()
        label = _table_alias(raw, group)
        if (int(rank) != len(rows) + 1 or label in rows or int(played) <= 0
                or int(played) != sum(map(int, (won, drawn, lost)))):
            raise ValueError("Tabela documental inconsistente")
        status = tail.strip() if group != "final" else None
        if status not in (None, "", "Qualified", "Relegated"):
            raise ValueError("Marca de fase não reconhecida")
        rows[label] = {"source_table_name": raw, "played": int(played),
                       "source_phase_qualification_mark": status == "Qualified", "source_stage_status": status or None}
    if len(rows) != size:
        raise ValueError(f"Número de equipes divergente na tabela {group}")
    return rows


def _fixtures(lines, group, size, multiplier):
    date, positives = None, set()
    pairs, recorded = Counter(), Counter()
    aliases, alternatives, special, notes = [], [], [], []
    fixture_count = 0
    for line in lines:
        if ROUND.fullmatch(line):
            continue
        if marker := DATE.fullmatch(line):
            date = marker[1]
            continue
        if line in NOTES.get(group, ()):
            notes.append(line)
            continue
        if line.startswith("[") and line.endswith("]"):
            continue
        outcome = None
        typ = re.fullmatch(r"^(.+?)\s+(awd|wo-1|n/p)\s+(.+?)(?:\s+\[.*)?$", line)
        if typ:
            home, outcome, away = typ.groups()
            if SPECIAL.get(group, {}).get(home) != (outcome, away):
                raise ValueError("Confronto especial fora da coordenada")
            special.append({"source_fixture": line, "source_status": outcome, "date_label": date})
        else:
            m = GAME.fullmatch(line)
            if not m or not date:
                raise ValueError(f"Confronto não reconhecido no grupo {group}: {line}")
            home, away = m[1], m[4]
            if note := ALTERNATE_NOTE.fullmatch(away):
                if group not in {"E", "G", "H"}:
                    raise ValueError("Placar alternativo fora dos grupos documentados")
                away = note[1]
                alternatives.append({"source_fixture": line, "date_label": date, "alternate_source_note": note[2]})
            if (group, date, home, m[2], m[3], away) == ("F", "Oct 2", "Goytacaz", "2", "1", "Fluminense"):
                away = "Fluminense-BA"
                aliases.append({"source_fixture": line, "date_label": date, "derived_away_label": away})
            if (group, date, home, m[2], m[3], away) == ("J", "Dec 6", "Fluminense", "0", "0", "Atlético-GO"):
                home = "Fluminense-RJ"
                aliases.append({"source_fixture": line, "date_label": date, "derived_home_label": home})
            positives.update((home, away))
            fixture_count += 1
        pair = frozenset((home, away))
        if len(pair) != 2:
            raise ValueError("Confronto sem duas equipes")
        pairs[pair] += 1
        if outcome != "n/p":
            recorded.update((home, away))
    if (len(positives) != size or len(pairs) != size * (size - 1) // 2
            or any(count != multiplier or not pair <= positives for pair, count in pairs.items())
            or len(alternatives) != {"E": 2, "G": 3, "H": 1}.get(group, 0)
            or len(aliases) != int(group in {"F", "J"})
            or len(special) != len(SPECIAL.get(group, ())) or notes != list(NOTES.get(group, ()))):
        raise ValueError(f"Cobertura de confrontos ou exceções divergente no grupo {group}")
    return positives, recorded, {"numeric_score_fixtures": fixture_count, "special_fixture_records": special,
                                "alternate_score_notes": alternatives, "local_label_exceptions": aliases}


def _first_groups(lines, groups, size):
    starts = [lines.index(f"Group {k}") for k in groups] + [len(lines)]
    results, seen = {}, set()
    for key, start, end in zip(groups, starts[:-1], starts[1:], strict=True):
        block = lines[start + 1:end]
        begin = next(i for i, line in enumerate(block) if ROUND.fullmatch(line))
        table_at = block.index("Table", begin)
        roster = _group_roster(block[:begin])
        table = _table(block[table_at + 1:], key, size)
        entrants, recorded, evidence = _fixtures(block[begin:table_at], key, size, 1)
        if (entrants != roster.keys() or entrants != table.keys() or entrants & seen
                or recorded != {club: row["played"] for club, row in table.items()}):
            raise ValueError(f"Roster, jogos e tabela não conferem no grupo {key}")
        seen.update(entrants)
        results[key] = (roster, table, evidence)
    return results


def _second_phase(lines):
    if not DATE.fullmatch(lines[0]):
        raise ValueError("O primeiro grupo da segunda fase deve estar sem cabeçalho literal")
    markers = [i for i, line in enumerate(lines) if re.fullmatch(r"Group [A-Z]", line)]
    if [lines[i] for i in markers] != ["Group J", "Group J", "Group K", "Group L"]:
        raise ValueError("Cabeçalhos da segunda fase divergentes")
    if lines[markers[1] + 1] != "Table":
        raise ValueError("Segunda ocorrência literal de J deve preceder a tabela")
    blocks = {"I": lines[:markers[0]], "J": lines[markers[0] + 1:markers[1]] + lines[markers[1] + 1:markers[2]],
              "K": lines[markers[2] + 1:markers[3]], "L": lines[markers[3] + 1:]}
    results, seen = {}, set()
    for key, block in blocks.items():
        at = block.index("Table")
        table = _table(block[at + 1:], key, 9)
        names, recorded, evidence = _fixtures(block[:at], key, 9, 2)
        if (names != table.keys() or names & seen
                or recorded != {club: row["played"] for club, row in table.items()}):
            raise ValueError("Jogos e tabela da segunda fase divergentes")
        seen.update(names)
        evidence["source_group"] = None if key == "I" else key
        if key == "I":
            if names != {"Palmeiras", "São Paulo", "Joinville", "América-RJ", "Santos", "Bangu",
                         "Treze", "Botafogo-RJ", "Ponte Preta"}:
                raise ValueError("Grupo I derivado diverge da fonte contemporânea")
            evidence["derived_group_source_url"] = GROUP_I_SOURCE
        if key == "J":
            evidence["duplicate_source_group_before_table"] = "J"
        evidence["source_stage_marks"] = {name: row["source_stage_status"] for name, row in table.items()
                                          if row["source_stage_status"]}
        results[key] = (table, evidence)
    return results


def review_lines(lines, catalog_ids):
    a = lines.index("PARTICIPANTS")
    p1 = lines.index("First Phase", a)
    main = lines.index(MAIN, p1)
    parallel = lines.index(PARALLEL, main)
    p2 = lines.index("Second Phase", parallel)
    p3 = lines.index("Third Phase", p2)
    initial = _main_roster(lines[a + 1:p1])
    # A narrativa administrativa entre a última tabela A–D e o paralelo não
    # altera a leitura de presença; somente as marcas nas tabelas são retidas.
    note_at = next(i for i in range(main, parallel) if lines[i].startswith("Note: Originally, only 28 teams"))
    first = _first_groups(lines[main + 1:note_at], "ABCD", 11)
    parallel_groups = _first_groups(lines[lines.index("Group E", parallel, p2):p2], "EFGH", 9)
    second = _second_phase(lines[p2 + 1:p3])
    main_names = {name for roster, _, _ in first.values() for name in roster}
    parallel_names = {name for roster, _, _ in parallel_groups.values() for name in roster}
    promoted = {name for _, table, _ in parallel_groups.values() for name, row in table.items()
                if row["source_phase_qualification_mark"]}
    qualified = {name for _, table, _ in first.values() for name, row in table.items()
                 if row["source_phase_qualification_mark"]}
    second_names = {name for table, _ in second.values() for name in table}
    final_at = lines.index(FINAL_MAIN, p3)
    final_end = lines.index(FINAL_PARALLEL, final_at)
    final_names = _table(lines[final_at + 1:final_end], "final", 48)
    if (len(main_names) != 44 or main_names != initial.keys() or len(parallel_names) != 36
            or main_names & parallel_names or len(qualified) != 32 or promoted != CROSSOVER.keys()
            or second_names != qualified | promoted or final_names.keys() != main_names | promoted):
        raise ValueError("Divisões e conjunto de participações da competição principal divergem")
    participants = []
    for key, (roster, table, _) in first.items():
        for label, row in roster.items():
            entry = initial[label]
            if row["club_id"] != entry["club_id"] or (entry["source_uf"] and row["source_uf"] != entry["source_uf"]):
                raise ValueError("Identidade divergente entre os dois rosters da fase inicial")
            identity = {}
            if label == "Bangu":
                if (key, row["source_name"], row["source_location"], row["source_uf"], row["club_id"],
                        entry, table[label]["source_table_name"]) != (
                            "A", "Bangu AC", "Rio de Janeiro-RJ", "RJ", None,
                            {"source_name": "Bangu Atlético Clube", "source_location": "Rio de Janeiro",
                             "source_uf": None, "club_id": None, "entry_route": "previous_runner_up"}, "Bangu"):
                    raise ValueError("Coordenada documental de ingresso do Bangu divergente")
                identity = {"club_id": "bangu", "identity_evidence_url":
                            "https://www.cbf.com.br/futebol-brasileiro/noticias/detalhes/competicoes-campeonato-brasileiro-serie-b/coritiba-celebra-115-anos"}
            participants.append({**row, **identity, "entry_route": entry["entry_route"], "entry_roster_literal": entry,
                                 "source_initial_group": key, "entry_level": "main", "main_entry_phase": 1,
                                 "source_initial_table_name": table[label]["source_table_name"],
                                 "source_initial_phase_qualification_mark": table[label]["source_phase_qualification_mark"],
                                 "match_name": label,
                                 "status": "candidate_requires_review", "approved": False})
    for label, (old, new) in CROSSOVER.items():
        roster, table, _ = parallel_groups[old]
        if label not in roster or not table[label]["source_phase_qualification_mark"] or label not in second[new][0]:
            raise ValueError("Cruzamento de nível não provado em ambos os grupos")
        participants.append({**roster[label], "entry_route": "parallel_to_main", "source_parallel_group": old,
                             "source_main_group": second[new][1]["source_group"], "derived_main_group": new,
                             "entry_level": "parallel", "main_entry_phase": 2, "match_name": label,
                             "status": "candidate_requires_review", "approved": False})
    ids = [r["club_id"] for r in participants if r["club_id"] is not None]
    if len(set(ids)) != len(ids) or not set(ids) <= catalog_ids:
        raise ValueError("ID canônico inválido ou repetido")
    return {"participants": participants, "main_starting_count": len(initial), "parallel_starting_count": len(parallel_names),
            "crossover_count": len(promoted), "main_second_phase_count": len(second_names),
            "main_final_table_count_checked": len(final_names), "mapped_count": len(ids),
            "main_roster_routes": dict(Counter(r["entry_route"] for r in initial.values())),
            "parallel_roster_context": [{**row, "source_parallel_group": key, "match_name": name,
                                         "documented_main_crossover": name in promoted, "approved": False}
                                        for key, (roster, _, _) in parallel_groups.items() for name, row in roster.items()],
            "group_evidence": {**{k: e for k, (_, _, e) in (first | parallel_groups).items()},
                               **{k: e for k, (_, e) in second.items()}},
            "source_context": {"main_guide": PLACAR_GUIDE, "parallel_format": PARALLEL_CONTEXT},
            "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [e for e in inventory["evidence"] if e["year"] == YEAR and e["evidence_id"] == EVIDENCE]
    if (len(entries) != 1 or entries[0]["edition_id"] != EDITION or entries[0]["file"] != ARCHIVE
            or entries[0]["source_id"] != EVIDENCE):
        raise ValueError("Inventário de 1986 divergente")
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
