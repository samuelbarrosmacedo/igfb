"""Participações documentais do Brasileiro de 1985, sem reproduzir a pontuação."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import DATE, GAME, ROSTER_ITEM, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEAR = 1985
EDITION = "brasileirao:1985"
EVIDENCE = "rsssf-a-1985"
RANK = "Teams chosen by record on CBF's historical ranking (20 berths)"
CUP = "Teams qualified from 1984 Taça CBF (2nd level) (2)"
STATE = "Teams selected by record on previous state championship (22)"
COMBINED = "Table - Combined first and second stages"
TABLE_FIRST = "Table - First stage"
ROUND = re.compile(r"^Round (\d+)$")
TABLE = re.compile(r"^(\d+)-(.+?)\s+(\d+)\s+\d+\s+\d+\s+\d+\s+\d+\s*-\s*\d+\s+\d+(?:\s+(Qualified)(?:\s+\([^)]*\))?|\s+\*)?$")
GROUP_G_SOURCE = "https://hemeroteca-pdf.bn.gov.br/325538/per325538_1985_01213.pdf#page=9"
PLACAR_CONTEXT = "https://placar.com.br/revista/edicao-766/"
ROSTER = {
    ("América FC", "RJ"): ("América-RJ", None),
    ("Clube Atlético Mineiro", "MG"): ("Atlético-MG", "atletico_mg"),
    ("EC Bahia", "BA"): ("Bahia", "bahia"),
    ("Botafogo FR", "RJ"): ("Botafogo-RJ", "botafogo"),
    ("SC Corinthians Paulista", "SP"): ("Corinthians", "corinthians"),
    ("Coritiba FC", "PR"): ("Coritiba", "coritiba"),
    ("Cruzeiro EC", "MG"): ("Cruzeiro", "cruzeiro"),
    ("CR Flamengo", "RJ"): ("Flamengo-RJ", "flamengo"),
    ("Fluminense FC", "RJ"): ("Fluminense", "fluminense"),
    ("EC Goiás", "GO"): ("Goiás", None),
    ("Grêmio FBPA", "RS"): ("Grêmio", "gremio"),
    ("Guarani FC", "SP"): ("Guarani", "guarani"),
    ("SC Internacional", "RS"): ("Internacional", "internacional"),
    ("Clube Náutico Capibaribe", "PE"): ("Náutico", None),
    ("SE Palmeiras", "SP"): ("Palmeiras", "palmeiras"),
    ("Associação Portuguesa de Desportos", "SP"): ("Portuguesa", "portuguesa"),
    ("Santa Cruz FC", "PE"): ("Santa Cruz", None),
    ("Santos FC", "SP"): ("Santos", "santos"),
    ("São Paulo FC", "SP"): ("São Paulo", "sao_paulo"),
    ("CR Vasco da Gama", "RJ"): ("Vasco da Gama", "vasco"),
    ("Clube do Remo", "PA"): ("Remo", None),
    ("Uberlândia EC", "MG"): ("Uberlândia", None),
    ("ABC FC", "RN"): ("ABC", None),
    ("Bangu AC", "RJ"): ("Bangu", None),
    ("Botafogo FC", "PB"): ("Botafogo-PB", None),
    ("GE Brasil", "RS"): ("Brasil", None),
    ("Brasília EC", "DF"): ("Brasília", None),
    ("Ceará SC", "CE"): ("Ceará", "ceara"),
    ("Corumbaense FC", "MS"): ("Corumbaense", None),
    ("Centro Sportivo Alagoano - CSA", "AL"): ("CSA", None),
    ("Associação Desportiva FVRD", "ES"): ("Desportiva", None),
    ("Flamengo FC", "PI"): ("Flamengo-PI", None),
    ("Joinville EC", "SC"): ("Joinville", None),
    ("AD Leônico", "BA"): ("Leônico", None),
    ("Mixto EC", "MT"): ("Mixto", None),
    ("Nacional FC", "AM"): ("Nacional", None),
    ("Paysandu SC", "PA"): ("Paysandu", None),
    ("EC Pinheiros", "PR"): ("Pinheiros", None),
    ("AA Ponte Preta", "SP"): ("Ponte Preta", None),
    ("Sampaio Corrêa FC", "MA"): ("Sampaio Corrêa", None),
    ("Sport Clube do Recife", "PE"): ("Sport", "sport"),
    ("CS Sergipe", "SE"): ("Sergipe", None),
    ("Vila Nova FC", "GO"): ("Vila Nova-GO", None),
    ("Villa Nova AC", "MG"): ("Villa Nova-MG", None),
}
STAGE_NOTES = {
    ("AB", 1): ("[Leomir, Roberto Bertuço, Romerito; Roberto Dinamite (3), Rômulo, Cláudio", "Adão]"),
    ("C", 2): ("[Cabinho (2), Chico Spina, Eduardo (own goal), Edésio; Jorginho, Joãozinho,", "Beato, Santos]"),
}
TABLE_NOTES = {
    ("C", 2): "* - Since Sport had already won the first stage, Ceará qualified as second stage runners-up",
    ("D", 1): "Note: Bangu won the tie-breaking draw to determine 1st place",
    ("D", 2): "* - Since Bangu had already won the first stage, Brasil qualified as second stage runners-up",
}


def _roster(lines):
    a = lines.index(RANK)
    b = lines.index(CUP, a)
    c = lines.index(STATE, b)
    rows = {}
    for route, block, count in (("source_historical_ranking", lines[a + 1:b], 20),
                                ("prior_taca_cbf", lines[b + 1:c], 2), ("state_roster", lines[c + 1:], 22)):
        if len(block) != count:
            raise ValueError("Quantidade de linhas da rota divergente")
        for line in block:
            m = ROSTER_ITEM.fullmatch(line)
            if not m:
                raise ValueError("Linha de roster sem nome e local")
            raw, location = (s.strip() for s in m.groups())
            uf = location.split("-")[-1]
            if (raw, uf) not in ROSTER:
                raise ValueError(f"Clube sem alias literal: {raw} ({location})")
            label, cid = ROSTER[(raw, uf)]
            if label in rows:
                raise ValueError("Clube duplicado no roster")
            rows[label] = {"source_name": raw, "source_location": location, "source_uf": uf,
                           "club_id": cid, "entry_route": route}
    if {name for name, row in rows.items() if row["entry_route"] == "prior_taca_cbf"} != {"Remo", "Uberlândia"}:
        raise ValueError("Rota da Taça CBF anterior divergente")
    return rows


def _table(lines, group, stage, size, played):
    parsed, qualifiers, notes = {}, set(), []
    for line in lines:
        if re.fullmatch(r"-+", line):
            continue
        if line == TABLE_NOTES.get((group, stage)):
            notes.append(line)
            continue
        m = TABLE.fullmatch(line)
        if not m:
            raise ValueError(f"Tabela não reconhecida: {line}")
        index, raw, games, qualified = m.groups()
        label = "Brasil" if raw == "Brasil (Pel.)" and group in {"D", "F"} else raw
        if label in parsed or int(index) != len(parsed) + 1 or int(games) != played:
            raise ValueError("Tabela documental com clube duplicado ou jogos divergentes")
        parsed[label] = raw
        if qualified:
            qualifiers.add(label)
    if len(parsed) != size or notes != ([TABLE_NOTES[(group, stage)]] if (group, stage) in TABLE_NOTES else []):
        raise ValueError("Linhas de tabela ou suas notas divergentes")
    return parsed, qualifiers


def _fixtures(lines, key, stage, group_sets):
    day = None
    rounds, notes = [], []
    pairs = Counter()
    for line in lines:
        if heading := ROUND.fullmatch(line):
            rounds.append(int(heading[1]))
        elif marker := DATE.fullmatch(line):
            day = marker[1]
        elif line in STAGE_NOTES.get((key, stage), ()):
            notes.append(line)
        elif line.startswith("[") and line.endswith("]"):
            continue
        elif (m := GAME.fullmatch(line)) and day and rounds:
            pair = frozenset((m[1], m[4]))
            if len(pair) != 2:
                raise ValueError("Confronto sem duas equipes")
            pairs[pair] += 1
        else:
            raise ValueError(f"Confronto não reconhecido: {line}")
    if key == "AB":
        left, right = group_sets
        expected = {frozenset((a, b)): 1 for a in left for b in right}
        round_count = 10
    else:
        labels, = group_sets
        expected = {frozenset((a, b)): (1 if len(labels) == 12 else 2)
                    for a in labels for b in labels if a < b}
        round_count = 11 if len(labels) == 12 else 6
    if (pairs != expected or rounds != list(range(1, round_count + 1))
            or notes != list(STAGE_NOTES.get((key, stage), ()))):
        raise ValueError("Conjunto de confrontos, rodadas ou notas divergente")
    return sum(pairs.values())


def _ab_table(lines, stage):
    if lines[0] != "Group A":
        raise ValueError("Tabela A/B perdeu a coordenada do Grupo A")
    divider = lines.index("Group B")
    played = 20 if stage == 3 else 10
    left = _table(lines[1:divider], "A", stage, 10, played)
    right = _table(lines[divider + 1:], "B", stage, 10, played)
    if left[0].keys() & right[0].keys():
        raise ValueError("Grupos A/B repetem clube nas tabelas")
    return left, right


def _ab(block):
    if block[:2] != ["Groups A and B", "First Stage"]:
        raise ValueError("Etapa de abertura A/B divergente")
    table1 = block.index(TABLE_FIRST)
    stage2 = block.index("Second Stage", table1)
    table2 = block.index("Table - Second Stage", stage2)
    combined_at = block.index(COMBINED, table2)
    first = _ab_table(block[table1 + 1:stage2], 1)
    second = _ab_table(block[table2 + 1:combined_at], 2)
    combined = _ab_table(block[combined_at + 1:], 3)
    members = [set(table) for table, _ in first]
    if any([set(table) for table, _ in turn] != members for turn in (second, combined)):
        raise ValueError("Membros A/B divergem entre os turnos e a tabela combinada")
    numbers = [_fixtures(block[2:table1], "AB", 1, members),
               _fixtures(block[stage2 + 1:table2], "AB", 2, members)]
    return combined, numbers


def _individual(block, group):
    if block[0] != "First Stage":
        raise ValueError("Etapa individual de primeira fase divergente")
    table1 = block.index(TABLE_FIRST)
    table2 = block.index("Table - Second stage" if group == "C" else "Table - second stage", table1)
    combined_at = block.index(COMBINED, table2)
    if group == "C":
        stage2 = block.index("Second stage", table1)
        start2 = stage2 + 1
    else:
        stage2 = start2 = block.index("Round 1", table1)
    first = _table(block[table1 + 1:stage2], group, 1, 12, 11)
    second = _table(block[table2 + 1:combined_at], group, 2, 12, 11)
    combined = _table(block[combined_at + 1:], group, 3, 12, 22)
    members = set(first[0])
    if second[0].keys() != members or combined[0].keys() != members:
        raise ValueError("Membros C/D divergem entre os turnos e a tabela combinada")
    numbers = [_fixtures(block[1:table1], group, 1, [members]),
               _fixtures(block[start2:table2], group, 2, [members])]
    return combined, numbers


def _second_phase(lines, advanced):
    starts = [i for i, line in enumerate(lines) if re.fullmatch(r"Group [A-Z]", line)] + [len(lines)]
    if starts[0] != 0 or [lines[i] for i in starts[:-1]] != ["Group E", "Group F", "Group F", "Group H"]:
        raise ValueError("Cabeçalhos literais da segunda fase divergentes")
    seen, result = set(), {}
    for key, start, end in zip("EFGH", starts[:-1], starts[1:], strict=True):
        block = lines[start + 1:end]
        table_at = block.index("Table")
        table, _ = _table(block[table_at + 1:], key, 4, 4, 6)
        labels = set(table)
        if seen & labels:
            raise ValueError("Equipe repetida em dois grupos da segunda fase")
        seen.update(labels)
        raw = lines[start].removeprefix("Group ")
        result[key] = {"source_group": raw, "participants": sorted(labels),
                       "fixtures": _fixtures(block[:table_at], key, 4, [labels])}
        if key == "G":
            if labels != {"Joinville", "Coritiba", "Sport", "Corinthians"}:
                raise ValueError("Grupo G derivado diverge da fonte contemporânea")
            result[key]["derived_group_source_url"] = GROUP_G_SOURCE
    if seen != advanced or len(seen) != 16:
        raise ValueError("Clubes da segunda fase não correspondem à tabela combinada")
    return result


def review_lines(lines, catalog_ids):
    roster_at = lines.index("PARTICIPANTS")
    phase1 = lines.index("First Phase", roster_at)
    phase2 = lines.index("Second Phase", phase1)
    end = lines.index("Semifinals", phase2)
    roster = _roster(lines[roster_at + 1:phase1])
    c = lines.index("Group C", phase1, phase2)
    d = lines.index("Group D", c, phase2)
    ab, ab_counts = _ab(lines[phase1 + 1:c])
    cc, c_counts = _individual(lines[c + 1:d], "C")
    dd, d_counts = _individual(lines[d + 1:phase2], "D")
    groups = dict(zip("ABCD", (*ab, cc, dd), strict=True))
    members = {name for table, _ in groups.values() for name in table}
    ranked = {name for name, row in roster.items() if row["entry_route"] == "source_historical_ranking"}
    if (members != roster.keys() or len(members) != 44
            or set(ab[0][0]) | set(ab[1][0]) != ranked):
        raise ValueError("Roster total ou rotas sem correspondência documental")
    advanced = {team for _, qualifiers in groups.values() for team in qualifiers}
    second_groups = _second_phase(lines[phase2 + 1:end], advanced)
    rows = [{**roster[name], "match_name": name, "source_group": key, "source_table_name": literal,
             "status": "candidate_requires_review", "approved": False}
            for key, (table, _) in groups.items() for name, literal in table.items()]
    bangu = next((row for row in rows if row["match_name"] == "Bangu"), None)
    coords = ("source_name", "source_location", "source_uf", "source_group", "source_table_name", "entry_route", "club_id")
    if bangu is None or tuple(bangu.get(k) for k in coords) != (
        "Bangu AC", "Rio de Janeiro-RJ", "RJ", "D", "Bangu", "state_roster", None
    ):
        raise ValueError("Coordenada de identidade do Bangu em 1985 divergente")
    bangu.update(club_id="bangu", identity_evidence_url="https://www.fferj.com.br/Noticias/View/21454")
    ids = [r["club_id"] for r in rows if r["club_id"] is not None]
    if len(rows) != len(members) or len(set(ids)) != len(ids) or not set(ids) <= catalog_ids:
        raise ValueError("ID canônico ou clube repetido/inválido")
    return {"participants": rows, "mapped_count": len(ids),
            "entry_route_counts": dict(Counter(r["entry_route"] for r in rows)),
            "first_phase_fixture_counts": {"AB": ab_counts, "C": c_counts, "D": d_counts},
            "second_phase_groups": second_groups, "institutional_context_url": PLACAR_CONTEXT,
            "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [e for e in inventory["evidence"] if e["year"] == YEAR and e["evidence_id"] == EVIDENCE]
    if (len(entries) != 1 or entries[0]["edition_id"] != EDITION or entries[0]["file"] != ARCHIVE
            or entries[0]["source_id"] != EVIDENCE):
        raise ValueError("Inventário de 1985 divergente")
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
