"""Confronta roster, tabelas e jogos do Brasileiro de 1975–1976."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import DATE, GAME, ROSTER_ITEM, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEARS = (1975, 1976)
# Nome e UF literais no roster, com rótulo exato dos jogos; sem fuzzy match.
ALIASES = {
    ("América FC", "MG"): ("América-MG", None),
    ("América FC", "RJ"): ("América-RJ", None),
    ("América FC", "RN"): ("América-RN", None),
    ("C Atlético Mineiro", "MG"): ("Atlético-MG", "atletico_mg"),
    ("C Atlético Paranaense", "PR"): ("Atlético-PR", "athletico_pr"),
    ("Botafogo FR", "RJ"): ("Botafogo", "botafogo"),
    ("Botafogo FC", "SP"): ("Botafogo-SP", None),
    ("Botafogo FC", "PB"): ("Botafogo-PB", None),
    ("Ceará SC", "CE"): ("Ceará", "ceara"),
    ("EC Comercial", "MT"): ("Comercial", None),
    ("SC Corinthians Paulista", "SP"): ("Corinthians", "corinthians"),
    ("Coritiba FC", "PR"): ("Coritiba", "coritiba"),
    ("Cruzeiro EC", "MG"): ("Cruzeiro", "cruzeiro"),
    ("Fluminense FC", "RJ"): ("Fluminense", "fluminense"),
    ("Fluminense FC", "BA"): ("Fluminense-BA", None),
    ("Fortaleza EC", "CE"): ("Fortaleza", "fortaleza"),
    ("Guarani FC", "SP"): ("Guarani", "guarani"),
    ("Moto Clube", "MA"): ("Moto Clube", None),
    ("Nacional FC", "AM"): ("Nacional", None),
    ("SE Palmeiras", "SP"): ("Palmeiras", "palmeiras"),
    ("Paysandu SC", "PA"): ("Paysandu", None),
    ("Clube do Remo", "PA"): ("Remo", None),
    ("Clube do Remo", "SP"): ("Remo", None),
    ("Atl. Rio Negro Clube", "AM"): ("Rio Negro", None),
    ("A Rio Negro Clube", "AM"): ("Rio Negro", None),
    ("SE Tiradentes", "PI"): ("Tiradentes", None),
    ("Americano FC", "RJ"): ("Americano", None),
    ("EC Bahia", "BA"): ("Bahia", "bahia"),
    ("Campinense Clube", "PB"): ("Campinense", None),
    ("CEUB EC", "DF"): ("CEUB", None),
    ("Centro Sportivo Alagoano - CSA", "AL"): ("CSA", None),
    ("A Desportiva FVRD", "ES"): ("Desportiva", None),
    ("CR Flamengo", "RJ"): ("Flamengo", "flamengo"),
    ("EC Flamengo", "PI"): ("Flamengo-PI", None),
    ("Figueirense FC", "SC"): ("Figueirense", None),
    ("Goiânia EC", "GO"): ("Goiânia", None),
    ("Goiás EC", "GO"): ("Goiás", None),
    ("Grêmio FBPA", "RS"): ("Grêmio", "gremio"),
    ("SC Internacional", "RS"): ("Internacional", "internacional"),
    ("C Náutico Capibaribe", "PE"): ("Náutico", None),
    ("A Portuguesa de Deportos", "SP"): ("Portuguesa", "portuguesa"),
    ("A Portuguesa D", "SP"): ("Portuguesa", "portuguesa"),
    ("Santa Cruz FC", "PE"): ("Santa Cruz", None),
    ("Santos FC", "SP"): ("Santos", "santos"),
    ("São Paulo FC", "SP"): ("São Paulo", "sao_paulo"),
    ("Sergipe SC", "SE"): ("Sergipe", None),
    ("Sport Club do Recife", "PE"): ("Sport", "sport"),
    ("Sport Clube do Recife", "PE"): ("Sport", "sport"),
    ("CR Vasco da Gama", "RJ"): ("Vasco da Gama", "vasco"),
    ("EC Vitória", "BA"): ("Vitória", "vitoria"),
    ("Avaí FC", "SC"): ("Avaí", None),
    ("SER Caxias", "RS"): ("Caxias", None),
    ("Rio Branco AC", "ES"): ("Rio Branco", None),
    ("Londrina EC", "PR"): ("Londrina", None),
    ("AD Confiança", "SE"): ("Confiança", None),
    ("Uberaba SC", "MG"): ("Uberaba", None),
    ("AA Ponte Preta", "SP"): ("Ponte Preta", None),
    ("Mixto EC", "MT"): ("Mixto", None),
    ("Operário FC", "MT"): ("Operário", None),
    ("Clube de Regatas Brasil - CRB", "AL"): ("CRB", None),
    ("Treze FC", "PB"): ("Treze", None),
    ("ABC FC", "RN"): ("ABC", None),
    ("Sampaio Corrêa FC", "MA"): ("Sampaio Corrêa", None),
    ("Volta Redonda FC", "RJ"): ("Volta Redonda", None),
}
TABLE_ROW = re.compile(r"^(?:\d+-)?(.+?)\s{2,}(\d+)\s+(\d+)\s*/\s*(\d+)\s+(\d+)\s+(\d+)\s+\d+\s*-\s*\d+\s+\d+(?:\s+.*)?$")
TABLE_TO_GAME = {
    "Comercial-MS": "Comercial", "Rio Branco-ES": "Rio Branco", "Operário/CG-MT": "Operário",
}
DUPLICATED_1976_F = {("C Atlético Paranaense", "Curitiba-PR"), ("Londrina EC", "PR")}
REMO_SOURCE = "https://clubedoremo.com.br/contato"
OFFICIAL_CONTEXT = "https://www.cbf.com.br/futebol-brasileiro/noticias/campeonato-brasileiro-serie-a/a/dupla-gre-nal-detem-recordes-de-titulos"


def _roster(lines, year):
    rows = {}
    for line in lines:
        items = list(ROSTER_ITEM.finditer(line))
        if (not items or len(items) > 2 or items[0].start() or items[-1].end() != len(line)
                or any(left.end() != right.start() for left, right in zip(items, items[1:]))):
            raise ValueError("Roster não reconhecido")
        for item in items:
            name, location = (s.strip() for s in item.groups())
            marker = re.search(r"(?:^|-)([A-Z]{2})$", location)
            uf = marker[1] if marker else None
            alias = ALIASES.get((name, uf))
            if alias is None:
                raise ValueError(f"Sem alias exato para {name} ({location})")
            label, club_id = alias
            if year == 1976 and label in {"Flamengo", "Fluminense", "Botafogo"}:
                label = f"{label}-RJ"
            if label in rows:
                raise ValueError("Clube repetido no bloco de roster")
            row = {"source_name": name, "source_location": location, "source_uf": uf,
                   "club_id": club_id, "game_label": label, "status": "candidate_requires_review",
                   "approved": False}
            if (name, uf) == ("Clube do Remo", "SP"):
                if year != 1976 or location != "Belém-SP":
                    raise ValueError("Divergência de UF do Remo fora da coordenada documentada")
                row.update(identity_context_uf="PA", identity_context_source_url=REMO_SOURCE)
            rows[label] = row
    return rows


def _table(lines, expected_played):
    entries = {}
    for line in lines:
        if line.startswith("Wins by ") or re.fullmatch(r"-+", line):
            continue
        match = TABLE_ROW.fullmatch(line)
        if not match:
            raise ValueError(f"Linha inesperada na tabela: {line}")
        name, played, wins3, wins2, draws, losses = match.groups()
        label = TABLE_TO_GAME.get(name, name)
        if (label in entries or int(played) != expected_played
                or sum(map(int, (wins3, wins2, draws, losses))) != int(played)):
            raise ValueError("Tabela com equipe repetida ou totais incoerentes")
        entries[label] = name
    return entries


def _games(lines, *, joined_goal_note=False):
    names, pairs, repairs = set(), set(), 0
    dated = False
    for line in lines:
        if DATE.fullmatch(line):
            dated = True
        elif line.startswith("[") and line.endswith("]"):
            continue
        else:
            if joined_goal_note and re.fullmatch(r"\[Zé Carlos; Gilva\]Flamengo-RJ\s+3-0\s+Sport", line):
                line = line.removeprefix("[Zé Carlos; Gilva]")
                repairs += 1
            match = GAME.fullmatch(line)
            if not dated or not match or match[1] == match[4]:
                raise ValueError(f"Jogo não reconhecido: {line}")
            names.update((match[1], match[4]))
            pair = frozenset((match[1], match[4]))
            if pair in pairs:
                raise ValueError("Confronto repetido na primeira fase")
            pairs.add(pair)
    if repairs != int(joined_goal_note):
        raise ValueError("Nota de gol anexada fora da coordenada esperada")
    return names, pairs


def _block(lines, year, groups):
    start = lines.index("Participants") + 1
    opener = next(i for i in range(start, len(lines)) if DATE.fullmatch(lines[i]))
    table = lines.index("Table", opener)
    roster = _roster(lines[start:opener], year)
    names, pairs = _games(lines[opener:table], joined_goal_note=(year == 1976 and groups == (("F", 9),)))
    groups_by_label = {}
    if year == 1975:
        for i, (group, size) in enumerate(groups):
            begin = lines.index(f"Group {group}", table + 1) + 1
            end = lines.index(f"Group {groups[i + 1][0]}", begin) if i + 1 < len(groups) else len(lines)
            parsed = _table(lines[begin:end], size)
            if len(parsed) != size or set(parsed) & groups_by_label.keys():
                raise ValueError("Tabela de grupo duplicada ou incompleta")
            groups_by_label.update({label: (group, raw) for label, raw in parsed.items()})
    else:
        group, size = groups[0]
        parsed = _table(lines[table + 1:], size - 1)
        if len(parsed) != size:
            raise ValueError("Tabela de grupo incompleta")
        groups_by_label = {label: (group, raw) for label, raw in parsed.items()}
    extras = set(roster) - groups_by_label.keys()
    rows_ignored = []
    if year == 1976 and groups == (("F", 9),):
        if {(roster[label]["source_name"], roster[label]["source_location"]) for label in extras} != DUPLICATED_1976_F:
            raise ValueError("Duplicação literal no Grupo F divergente")
        rows_ignored = [roster[name] for name in sorted(extras)]
    elif extras:
        raise ValueError("Roster contém equipes não confirmadas na primeira fase")
    if names != groups_by_label.keys() or set(roster) - extras != names:
        raise ValueError("Roster, tabelas e jogos da primeira fase não conferem")
    rows = [{**row, "source_group": groups_by_label[label][0], "source_table_name": groups_by_label[label][1]}
            for label, row in roster.items() if label not in extras]
    if year == 1975 and any(len({groups_by_label[name][0] for name in pair}) != 2 for pair in pairs):
        raise ValueError("Confronto de 1975 não cruza os dois grupos do bloco")
    return rows, rows_ignored, len(pairs)


def review_edition(lines, year, catalog_ids):
    phase = lines.index("First Phase")
    ending = lines.index("Second Phase", phase)
    if year == 1975:
        starts = [lines.index(x, phase, ending) for x in ("Groups A and B", "Groups C And D")]
        definitions = [(("A", 10), ("B", 10)), (("C", 11), ("D", 11))]
        expected_games = (100, 121)
    elif year == 1976:
        starts = [lines.index(f"Group {x}", phase, ending) for x in "ABCDEF"]
        definitions = [((x, 9),) for x in "ABCDEF"]
        expected_games = (36, 36, 36, 36, 36, 36)
    else:
        raise ValueError("Edição fora do piloto")
    participants, ignored, games = [], [], []
    for i, start in enumerate(starts):
        rows, extras, game_count = _block(lines[start + 1:(starts + [ending])[i + 1]], year, definitions[i])
        participants.extend(rows)
        ignored.extend(extras)
        games.append(game_count)
    if tuple(games) != expected_games:
        raise ValueError("Quantidade de jogos com placar reconhecido divergente")
    keys = [(r["source_name"], r["source_location"]) for r in participants]
    if (len(set(keys)) != len(keys) or len(keys) != {1975: 42, 1976: 54}[year]
            or any((r["source_name"], r["source_location"]) not in
                   {(b["source_name"], b["source_location"]) for b in participants if b["source_group"] == "B"}
                   for r in ignored)):
        raise ValueError("Participantes únicos ou coordenada original da duplicação divergente")
    ids = [r["club_id"] for r in participants if r["club_id"]]
    if len(set(ids)) != len(ids) or not set(ids) <= catalog_ids:
        raise ValueError("ID canônico inválido ou duplicado")
    return {"participants": participants, "participant_count": len(participants), "mapped_count": len(ids),
            "source_roster_count": len(participants) + len(ignored), "ignored_roster_duplicates": ignored,
            "first_phase_group_counts": dict(Counter(r["source_group"] for r in participants)),
            "first_phase_score_line_counts": games}


def build_review(*, root=ROOT):
    root = Path(root)
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [e for e in inventory["evidence"] if e["year"] in YEARS and e["evidence_id"] == f"rsssf-a-{e['year']}"]
    if (sorted(e["year"] for e in entries) != list(YEARS)
            or any(e["file"] != ARCHIVE or e["source_id"] != e["evidence_id"] for e in entries)):
        raise ValueError("Inventário não contém as evidências de 1975–1976")
    validate_evidence_inventory({"schema_version": inventory["schema_version"], "evidence": entries}, root)
    clubs = {c["id"] for c in json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]}
    editions = []
    with ZipFile(root / ARCHIVE) as bundle:
        for entry in sorted(entries, key=lambda e: e["year"]):
            data = bundle.read(entry["archive_member"])
            if sha256(data).hexdigest() != entry["sha256"]:
                raise ValueError("Bytes do membro divergem do inventário")
            editions.append({"year": entry["year"], "edition_id": entry["edition_id"],
                             "evidence_id": entry["evidence_id"], "source_url": entry["source_url"],
                             "archived_sha256": entry["sha256"], **review_edition(_archive_lines(data), entry["year"], clubs)})
    return {"schema_version": 1, "scope": "brasileirao_serie_a_participacoes_piloto_1975_1976",
            "institutional_context_url": OFFICIAL_CONTEXT, "editions": editions,
            "participation_candidates": sum(e["participant_count"] for e in editions),
            "approved_results": 0, "ranking_authorized": False}


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
