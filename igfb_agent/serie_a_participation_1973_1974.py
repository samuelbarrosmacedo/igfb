"""Confronto documental de participações em 1973/1974, sem homologar."""
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import ALIASES, DATE, GAME, ROSTER_ITEM, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEARS = (1973, 1974)
ROW = re.compile(r"^(\d+)-(.+?)\s{2,}(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+\d+\s*-\s*\d+\s+\d+(?:\s+.*)?$")
EXTRA_1973 = {
    ("América FC", "RN"): "América-RN",
    ("C Atlético Paranaense", "PR"): "Atlético-PR",
    ("CEUB EC", "DF"): "CEUB",
    ("EC Comercial", "MS"): "Comercial",
    ("Clube de Regatas Brasil - CRB", "AL"): "CRB",
    ("A Desportiva FVRD", "ES"): "Desportiva",
    ("Figueirense FC", "SC"): "Figueirense",
    ("Fortaleza EC", "CE"): "Fortaleza",
    ("Goiás EC", "GO"): "Goiás",
    ("Guarani FC", "SP"): "Guarani",
    ("Moto Clube", "MA"): "Moto Clube",
    ("Olaria AC", "GB"): "Olaria",
    ("Paysandu SC", "PA"): "Paysandu",
    ("A Portuguesa Desp.", "SP"): "Portuguesa",
    ("A Rio Negro Clube", "AM"): "Rio Negro",
    ("Sport Club do Recife", "PE"): "Sport",
    ("SE Tiradentes", "PI"): "Tiradentes",
}
UF_1974 = {
    "Alagoas": "AL", "Amazonas": "AM", "Bahia": "BA", "Ceará": "CE",
    "Distrito Federal": "DF", "Espírito Santo": "ES", "Guanabara": "GB",
    "Maranhão": "MA", "Mato Grosso": "MT", "Minas Gerais": "MG", "Pará": "PA",
    "Paraná": "PR", "Pernambuco": "PE", "Piauí": "PI", "Rio Grande do Norte": "RN",
    "Rio Grande do Sul": "RS", "Santa Catarina": "SC", "São Paulo": "SP", "Sergipe": "SE",
}
ROSTER_1974 = {
    "AL": {"Centro Sportivo Alagoano - CSA": "CSA"},
    "AM": {"Atlético RIO NEGRO Clube": "Rio Negro", "NACIONAL Futebol Clube": "Nacional"},
    "BA": {"Esporte Clube BAHIA": "Bahia", "Esporte Clube VITÓRIA": "Vitória"},
    "CE": {"CEARÁ Sporting Clube": "Ceará", "FORTALEZA Esporte Clube": "Fortaleza"},
    "DF": {"CEUB Esporte Clube": "CEUB"},
    "ES": {"Associação DESPORTIVA Ferroviária Vale do Rio Doce": "Desportiva"},
    "GB": {
        "AMÉRICA Futebol Clube": "América-GB", "BOTAFOGO de Futebol e Regatas": "Botafogo",
        "Clube de Regatas FLAMENGO": "Flamengo", "Clube de Regatas VASCO DA GAMA": "Vasco da Gama",
        "FLUMINENSE Futebol Clube": "Fluminense", "OLARIA Atlético Clube": "Olaria",
    },
    "MA": {"SAMPAIO CORRÊA Futebol Clube": "Sampaio Corrêa"},
    "MT": {"OPERÁRIO Futebol Clube": "Operário/CG"},
    "MG": {"AMÉRICA Futebol Clube": "América-MG", "Clube ATLÉTICO Mineiro": "Atlético-MG",
           "CRUZEIRO Esporte Clube": "Cruzeiro"},
    "PA": {"Clube do REMO": "Remo", "PAYSANDU Sport Club": "Paysandu"},
    "PR": {"Clube ATLÉTICO Paranaense": "Atlético-PR", "CORITIBA Football Club": "Coritiba"},
    "PE": {"Clube NÁUTICO Capibaribe": "Náutico", "SANTA CRUZ Futebol Clube": "Santa Cruz",
           "SPORT Clube do Recife": "Sport"},
    "PI": {"Sociedade Esportiva TIRADENTES": "Tiradentes"},
    "RN": {"AMÉRICA Futebol Clube": "América-RN"},
    "RS": {"GRÊMIO de Football Porto Alegrense": "Grêmio", "Sport Club INTERNACIONAL": "Internacional"},
    "SC": {"AVAÍ Futebol Clube": "Avaí"},
    "SP": {"Associação PORTUGUESA de Desportos": "Portuguesa", "Sociedade Esportiva PALMEIRAS": "Palmeiras",
           "GUARANI Futebol Clube": "Guarani", "SANTOS Futebol Clube": "Santos",
           "SÃO PAULO Futebol Clube": "São Paulo", "Sport Club CORINTHIANS Paulista": "Corinthians"},
    "SE": {"Associação Olímpica de ITABAIANA": "Itabaiana"},
}
CANONICAL = {
    **{name: cid for name, cid in ALIASES.values() if cid is not None},
    "Atlético-PR": "athletico_pr", "Fortaleza": "fortaleza", "Guarani": "guarani",
}
VASCO_1974 = "https://vasco.com.br/futebol/caminho-do-tetra-vasco-o-primeiro-carioca-a-vencer-o-brasileirao/"


def _unique_put(rows, short, record):
    if short in rows:
        raise ValueError(f"Clube repetido no roster: {short}")
    rows[short] = record


def _roster(lines, year, phase):
    block = lines[lines.index("Participants") + 1:phase]
    rows = {}
    jurisdiction = None
    for line in block:
        if year == 1974 and line in UF_1974:
            jurisdiction = line
            continue
        items = list(ROSTER_ITEM.finditer(line))
        expected = 2 if year == 1973 else 1
        if (len(items) != expected or items[0].start()
                or items[-1].end() != len(line)
                or expected == 2 and items[0].end() != items[1].start()):
            raise ValueError("Formato do roster histórico não reconhecido")
        for item in items:
            name, location = (value.strip() for value in item.groups())
            if year == 1973:
                marker = re.search(r"(?:^|-)([A-Z]{2})$", location)
                uf = marker[1] if marker else None
                key = (name, uf)
                short = EXTRA_1973.get(key) or ALIASES.get(key, (None, None))[0]
            else:
                uf = UF_1974.get(jurisdiction)
                short = ROSTER_1974.get(uf, {}).get(name)
            if short is None:
                raise ValueError(f"Sem alias explícito para o nome/UF: {name} ({uf})")
            _unique_put(rows, short, {"source_name": name, "source_location": location,
                                      "source_uf": uf, "source_jurisdiction": jurisdiction})
    if len(rows) != {1973: 40, 1974: 39}[year]:
        raise ValueError("Total no roster diverge do original revisado")
    return rows


def _table(block, expected_count):
    start = block.index("Table") + 1
    names = set()
    for line in block[start:]:
        if re.fullmatch(r"-+", line):
            continue
        if line.startswith("("):
            if len(names) == expected_count:
                break
            raise ValueError("Nota antes do fim da tabela")
        match = ROW.fullmatch(line)
        if match is None:
            raise ValueError("Linha da tabela histórica não reconhecida")
        ordinal, label, played, wins, draws, losses = match.groups()
        short = {"Sampaio Correa": "Sampaio Corrêa"}.get(label, label)
        if (int(ordinal) != len(names) + 1 or short in names
                or int(played) != int(wins) + int(draws) + int(losses)):
            raise ValueError("Tabela sem posições únicas ou com jogos incoerentes")
        names.add(short)
    if len(names) != expected_count:
        raise ValueError("Tabela da primeira fase incompleta")
    return names


def _group_openers(block, members):
    if block[0] != "Round 1":
        raise ValueError("Primeira rodada do grupo ausente")
    enrolled, games = set(), []
    day = None
    for line in block[1:block.index("Round 2")]:
        if marker := DATE.fullmatch(line):
            day = marker[1]
        elif line.startswith("[") and line.endswith("]"):
            continue
        else:
            match = GAME.fullmatch(line)
            if not match or day is None:
                raise ValueError("Linha de jogo não reconhecida")
            home, home_goals, away_goals, away = match.groups()
            if home == away or any(name not in members or name in enrolled for name in (home, away)):
                raise ValueError("Jogo com clube fora do grupo ou repetido na rodada")
            enrolled.update((home, away))
            games.append({"date_label": day, "home": home, "away": away,
                          "home_goals": int(home_goals), "away_goals": int(away_goals)})
    if enrolled != members or len(games) != 10:
        raise ValueError("Abertura do grupo não confirma todas as presenças")
    return games


def review_edition(lines, year, club_ids):
    phase = lines.index("First Phase")
    roster = _roster(lines, year, phase)
    groups = {}
    if year == 1973:
        group_members = _table(lines[phase + 1:lines.index("First Stage", phase + 1)], 40)
        if group_members != roster.keys():
            raise ValueError("Roster e primeira tabela de 1973 não coincidem")
        groups["first_phase"] = group_members
    elif year == 1974:
        a = lines.index("Group A", phase + 1)
        b = lines.index("Group B", a + 1)
        end = lines.index("Semifinal Phase", b + 1)
        for key, block in (("A", lines[a + 1:b]), ("B", lines[b + 1:end])):
            group_members = _table(block, 20)
            groups[key] = group_members
        if groups["A"] & groups["B"]:
            raise ValueError("Clubes repetidos entre os grupos da primeira fase")
        combined = groups["A"] | groups["B"]
        if set(roster) - combined or combined - set(roster) != {"Goiás"}:
            raise ValueError("Divergência não documentada entre roster e tabela de 1974")
        # Ausência no roster não se transforma em grafia, UF ou identidade presumida.
        roster["Goiás"] = dict.fromkeys(("source_name", "source_location", "source_uf", "source_jurisdiction"))
        opening_games = {"A": _group_openers(lines[a + 1:b], groups["A"]),
                         "B": _group_openers(lines[b + 1:end], groups["B"])}
    else:
        raise ValueError("Edição fora do lote histórico")
    participants = []
    for label, roster_info in roster.items():
        club_id = CANONICAL.get(label)
        if club_id is not None and club_id not in club_ids:
            raise ValueError("ID canônico não cadastrado")
        group = next(key for key, members in groups.items() if label in members)
        raw_table_name = "Sampaio Correa" if year == 1974 and label == "Sampaio Corrêa" else label
        participants.append({**roster_info, "source_table_name": raw_table_name, "source_group": group,
                             "roster_listed": roster_info["source_name"] is not None,
                             "club_id": club_id, "status": "candidate_requires_review", "approved": False})
    return {"participants": participants, "roster_count": sum(row["roster_listed"] for row in participants),
            "participant_count": len(participants), "mapped_count": sum(row["club_id"] is not None for row in participants),
            "first_phase_counts": {key: len(members) for key, members in groups.items()},
            "opening_games": opening_games if year == 1974 else None}


def build_review(*, root=ROOT):
    root = Path(root)
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [e for e in inventory["evidence"] if e["year"] in YEARS and e["evidence_id"] == f"rsssf-a-{e['year']}"]
    if (sorted(e["year"] for e in entries) != list(YEARS)
            or any(e["file"] != ARCHIVE or e["source_id"] != e["evidence_id"] for e in entries)):
        raise ValueError("Inventário não contém os dois originais do piloto")
    validate_evidence_inventory({"schema_version": inventory["schema_version"], "evidence": entries}, root)
    clubs = {club["id"] for club in json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]}
    editions = []
    with ZipFile(root / ARCHIVE) as bundle:
        for entry in sorted(entries, key=lambda item: item["year"]):
            year = entry["year"]
            data = bundle.read(entry["archive_member"])
            if sha256(data).hexdigest() != entry["sha256"]:
                raise ValueError("Bytes divergentes do inventário")
            editions.append({"year": year, "edition_id": entry["edition_id"], "evidence_id": entry["evidence_id"],
                             "source_url": entry["source_url"], "archived_sha256": entry["sha256"],
                             **review_edition(_archive_lines(data), year, clubs)})
    return {"schema_version": 1, "scope": "brasileirao_serie_a_participacoes_piloto_1973_1974",
            "institutional_1974_total": {"source_url": VASCO_1974, "count": 40},
            "editions": editions, "participation_candidates": sum(row["participant_count"] for row in editions),
            "approved_results": 0, "ranking_authorized": False}


if __name__ == "__main__":
    print(json.dumps(build_review(), indent=2, ensure_ascii=False))
