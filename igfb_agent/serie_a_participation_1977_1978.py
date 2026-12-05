"""Piloto documental de participações: Campeonato Brasileiro de 1977 e 1978."""
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import DATE, GAME, ROSTER_ITEM, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEARS = (1977, 1978)
GROUP_SIZES = {1977: (10, 10, 11, 10, 11, 10), 1978: (13, 13, 12, 12, 12, 12)}
CONTEXT = {
    1977: "https://www.saopaulofc.net/campeao-brasileiro-de-1977/",
    1978: "https://guaranifc.com.br/destaque/unico-campeao-brasileiro-do-interior-guarani-celebra-43-anos-da-conquista/",
}
ALIASES = {
    ("A Chapecoense de Futebol", "SC"): ("Chapecoense", None),
    ("A Desportiva Ferroviária", "ES"): ("Desportiva", None),
    ("A Portuguesa de Desp.", "SP"): ("Portuguesa", "portuguesa"),
    ("AA Anapolina", "GO"): ("Anapolina", None),
    ("AA Ponte Preta", "SP"): ("Ponte Preta", None),
    ("ABC FC", "RN"): ("ABC", None),
    ("AD Confiança", "SE"): ("Confiança", None),
    ("Americano FC", "RJ"): ("Americano", None),
    ("América FC", "MG"): ("América-MG", None),
    ("América FC", "RJ"): ("América-RJ", None),
    ("América FC", "RN"): ("América-RN", None),
    ("América FC", "SP"): ("América-SP", None),
    ("América", "RJ"): ("América-RJ", None),
    ("Associação Desportiva FVRD", "ES"): ("Desportiva", None),
    ("Avaí FC", "SC"): ("Avaí", None),
    ("Bangu AC", "RJ"): ("Bangu", None),
    ("Botafogo FC", "PB"): ("Botafogo-PB", None),
    ("Botafogo FC", "SP"): ("Botafogo-SP", None),
    ("Botafogo FR", "RJ"): ("Botafogo", "botafogo"),
    ("Brasília EC", "DF"): ("Brasília", None),
    ("C Atlético Mineiro", "MG"): ("Atlético-MG", "atletico_mg"),
    ("C Atlético Paranaense", "PR"): ("Atlético-PR", "athletico_pr"),
    ("C Náutico Capibaribe", "PE"): ("Náutico", None),
    ("CE Dom Bosco", "MT"): ("Dom Bosco", None),
    ("CR Flamengo", "RJ"): ("Flamengo", "flamengo"),
    ("CR Vasco da Gama", "RJ"): ("Vasco da Gama", "vasco"),
    ("CS Sergipe", "SE"): ("Sergipe", None),
    ("Campinense Clube", "PB"): ("Campinense", None),
    ("Ceará SC", "CE"): ("Ceará", "ceara"),
    ("Centro Sportivo Alagoano - CSA", "AL"): ("CSA", None),
    ("Clube Atlético Paranaense", "PR"): ("Atlético-PR", "athletico_pr"),
    ("Clube Náutico Capibaribe", "PE"): ("Náutico", None),
    ("Clube de Regatas Brasil - CRB", "AL"): ("CRB", None),
    ("Clube do Remo", "PA"): ("Remo", None),
    ("Colorado EC", "PR"): ("Colorado", None),
    ("Comercial FC", "SP"): ("Comercial-SP", None),
    ("Coritiba EC", "PR"): ("Coritiba", "coritiba"),
    ("Coritiba FC", "PR"): ("Coritiba", "coritiba"),
    ("Cruzeiro EC", "MG"): ("Cruzeiro", "cruzeiro"),
    ("EC Bahia", "BA"): ("Bahia", "bahia"),
    ("EC Comercial", "MT"): ("Comercial", None),
    ("EC Flamengo", "PI"): ("Flamengo-PI", None),
    ("EC Juventude", "RS"): ("Juventude", "juventude"),
    ("EC Noroeste", "SP"): ("Noroeste", None),
    ("EC Vitória", "BA"): ("Vitória", "vitoria"),
    ("EC XV de Novembro", "SP"): ("XV de Novembro", None),
    ("Figueirense FC", "SC"): ("Figueirense", None),
    ("Fluminense FC", "BA"): ("Fluminense-BA", None),
    ("Fluminense FC", "RJ"): ("Fluminense", "fluminense"),
    ("Fortaleza EC", "CE"): ("Fortaleza", "fortaleza"),
    ("GE Brasil", "RS"): ("Brasil", None),
    ("Goiás EC", "GO"): ("Goiás", None),
    ("Goiânia EC", "GO"): ("Goiânia", None),
    ("Goytacaz FC", "RJ"): ("Goytacaz", None),
    ("Grêmio FBPA", "RS"): ("Grêmio", "gremio"),
    ("Grêmio de Esp. Maringá", "PR"): ("Grêmio Maringá", None),
    ("Grêmio de Esportes Maringá", "PR"): ("Grêmio Maringá", None),
    ("Guarani FC", "SP"): ("Guarani", "guarani"),
    ("Itabuna AC", "BA"): ("Itabuna", None),
    ("Joinville EC", "SC"): ("Joinville", None),
    ("Londrina EC", "PR"): ("Londrina", None),
    ("Mixto EC", "MT"): ("Mixto", None),
    ("Moto Clube", "MA"): ("Moto Clube", None),
    ("Nacional Fast Clube", "AM"): ("Fast", None),
    ("Nacional Futebol Clube", "AM"): ("Nacional", None),
    ("Operário FC", "MT"): ("Operário", None),
    ("Paysandu SC", "PA"): ("Paysandu", None),
    ("Rio Branco AC", "ES"): ("Rio Branco", None),
    ("River AC", "PI"): ("River", None),
    ("Ríver AC", "PI"): ("Ríver", None),
    ("SC Corinthians Paulista", "SP"): ("Corinthians", "corinthians"),
    ("SC Internacional", "RS"): ("Internacional", "internacional"),
    ("SE Palmeiras", "SP"): ("Palmeiras", "palmeiras"),
    ("SER Caxias", "RS"): ("Caxias", None),
    ("Sampaio Corrêa FC", "MA"): ("Sampaio Corrêa", None),
    ("Santa Cruz FC", "PE"): ("Santa Cruz", None),
    ("Santos FC", "SP"): ("Santos", "santos"),
    ("Sport Club do Recife", "PE"): ("Sport", "sport"),
    ("São Paulo FC", "SP"): ("São Paulo", "sao_paulo"),
    ("Treze FC", "PB"): ("Treze", None),
    ("Uberaba SC", "MG"): ("Uberaba", None),
    ("Uberlândia EC", "MG"): ("Uberlândia", None),
    ("Vila Nova FC", "GO"): ("Vila Nova", None),
    ("Villa Nova AC", "MG"): ("Villa Nova-MG", None),
    ("Vitória FC", "ES"): ("Vitória-ES", None),
    ("Volta Redonda FC", "RJ"): ("Volta Redonda", None),
    ("A Portuguesa de Desportos", "SP"): ("Portuguesa", "portuguesa"),
}
TABLE_ROW = re.compile(r"^(?:\d+-)?(.+?)\s+(\d+)\s+(\d+)\s*/\s*(\d+)\s+(\d+)\s+(\d+)\s+\d+\s*-\s*\d+\s+\d+(?:\s+.*)?$")
TABLE_ALIASES = {
    (1977, "A", "Operário/CG"): "Operário",
    (1977, "B", "XV/Novembro (P)"): "XV de Novembro",
    (1978, "A", "Brasil (Pelotas)"): "Brasil",
    (1978, "F", "XV de Novembro (Pir.)"): "XV de Novembro",
}
# As duas notas do RSSSF dizem explicitamente que o placar foi mantido.
ABANDONED = {
    (1977, "A"): ("Grêmio", "[abandoned at 55' for insufficient", "stadium ilumination, result stood]"),
    (1977, "B"): ("Treze", "[abandoned at 75' due to local", "blackout, result stood]"),
}


def _label(name, uf, year, group):
    label, club_id = ALIASES[(name, uf)]
    if uf == "RJ" and label in {"Botafogo", "Flamengo"}:
        label += "-RJ"
    if (year, group, label, uf) == (1977, "E", "Fluminense", "RJ"):
        label = "Fluminense-RJ"
    if (year, group, label, uf) == (1977, "E", "Vitória", "BA"):
        label = "Vitória-BA"
    if (year, group) == (1978, "C"):
        label = {"Vila Nova": "Vila Nova-GO", "Operário": "Operário/CG-MT",
                 "Comercial": "Comercial-MT"}.get(label, label)
    return label, club_id


def _roster(lines, year, group):
    marker = "Particpants" if year == 1977 and group in {"C", "F"} else "Participants"
    if not lines or lines[0] != marker:
        raise ValueError("Cabeçalho do roster divergente")
    rows = {}
    for line in lines[1:]:
        matches = list(ROSTER_ITEM.finditer(line))
        if (not matches or len(matches) > 2 or matches[0].start() or matches[-1].end() != len(line)
                or any(a.end() != b.start() for a, b in zip(matches, matches[1:]))):
            raise ValueError(f"Linha de roster não reconhecida: {line}")
        for item in matches:
            name, location = (x.strip() for x in item.groups())
            suffix = re.search(r"(?:^|-)([A-Z]{2})$", location)
            uf = suffix[1] if suffix else None
            if (name, uf) not in ALIASES:
                raise ValueError(f"Alias exato ausente: {name} ({location})")
            label, club_id = _label(name, uf, year, group)
            if label in rows:
                raise ValueError("Rótulo de roster repetido no grupo")
            rows[label] = {"source_name": name, "source_location": location, "source_uf": uf,
                           "club_id": club_id, "roster_listed": True}
    return rows


def _table(lines, year, group, size):
    result = {}
    for line in lines:
        if line.startswith("Wins by ") or re.fullmatch(r"-+", line):
            continue
        match = TABLE_ROW.fullmatch(line)
        if not match:
            raise ValueError(f"Linha de tabela não reconhecida: {line}")
        raw, played, *outcomes = match.groups()
        label = TABLE_ALIASES.get((year, group, raw), raw)
        if label in result or int(played) != size - 1 or sum(map(int, outcomes)) != int(played):
            raise ValueError("Tabela de primeira fase inconsistente")
        result[label] = raw
    if len(result) != size:
        raise ValueError("Quantidade de clubes na tabela divergente")
    return result


def _fixtures(lines, year, group, size):
    date = None
    pairs, names, anomalies = set(), set(), []
    continuation = None
    for line in lines:
        if continuation is not None:
            if continuation == "(own goal)]":
                valid = line == continuation
            else:
                valid = line.startswith("[") and line.endswith(continuation)
            if not valid:
                raise ValueError("Continuação de nota inesperada")
            continuation = None
        elif marker := DATE.fullmatch(line):
            date = marker[1]
        elif line.startswith("[") and line.endswith("]"):
            continue
        elif ((year, group) == (1978, "B")
              and line == "[Erivelto, Joãozinho, Eli Mendes, Roberto César; Chico Alves (2), Flamarion"):
            continuation = "(own goal)]"
            anomalies.append("multiline_goal_note")
        else:
            special = ABANDONED.get((year, group))
            if special and line.endswith(special[1]):
                line = line.removesuffix(special[1]).rstrip()
                continuation = special[2]
                anomalies.append("abandoned_result_stood")
            game = GAME.fullmatch(line)
            if not game or not date:
                raise ValueError(f"Linha de partida não reconhecida: {line}")
            home, away = game[1], game[4]
            if (year, group, date, home, away) == (1978, "A", "Apr 12", "Internacional", "Chapecoenses"):
                away = "Chapecoense"
                anomalies.append("chapecoenses_fixture_spelling")
            pair = frozenset((home, away))
            if len(pair) != 2 or pair in pairs:
                raise ValueError("Confronto repetido ou sem dois clubes")
            pairs.add(pair)
            names.update(pair)
    required = {(1977, "A"): ["abandoned_result_stood"], (1977, "B"): ["abandoned_result_stood"],
                (1978, "A"): ["chapecoenses_fixture_spelling"], (1978, "B"): ["multiline_goal_note"]}
    if continuation or anomalies != required.get((year, group), []) or len(pairs) != size * (size - 1) // 2:
        raise ValueError("Cobertura de partidas ou notas divergente")
    return names, len(pairs), anomalies


def review_edition(lines, year, catalog_ids):
    phase = lines.index("First Phase")
    end = lines.index("Second Phase", phase)
    starts = [lines.index(f"Group {group}", phase, end) for group in "ABCDEF"] + [end]
    participants, rejected, summaries = [], [], {}
    used = set()
    for group, size, start, stop in zip("ABCDEF", GROUP_SIZES[year], starts[:-1], starts[1:], strict=True):
        block = lines[start + 1:stop]
        opener = next(i for i, line in enumerate(block) if DATE.fullmatch(line))
        table_start = block.index("Table", opener)
        roster = _roster(block[:opener], year, group)
        table = _table(block[table_start + 1:], year, group, size)
        names, game_count, notes = _fixtures(block[opener:table_start], year, group, size)
        if names != table.keys() or used & names:
            raise ValueError("Partidas e tabela divergem ou clube duplicado entre grupos")
        used.update(names)
        extras, missing = roster.keys() - names, names - roster.keys()
        if (year, group) == (1978, "B"):
            if extras or missing != {"Santa Cruz", "Sport"}:
                raise ValueError("Lacuna do roster B de 1978 divergente")
            for label in sorted(missing):
                roster[label] = {"source_name": None, "source_location": None, "source_uf": None,
                                 "club_id": None, "roster_listed": False}
        elif (year, group) == (1978, "E"):
            if missing or extras != {"Botafogo-PB", "Villa Nova-MG"}:
                raise ValueError("Linhas duplicadas no roster E de 1978 divergentes")
            for label in sorted(extras):
                row = roster.pop(label)
                if not any(p["match_name"] == label and p["source_group"] == "B"
                           and all(p[key] == row[key] for key in ("source_name", "source_location", "source_uf"))
                           for p in participants):
                    raise ValueError("Duplicado não corresponde à ocorrência confirmada do grupo B")
                rejected.append({"source_group": group, "match_name": label, **row})
        elif extras or missing:
            raise ValueError("Roster, jogos e tabela divergem")
        summaries[group] = {"participants": size, "games": game_count, "source_notes": notes,
                            "roster_rows": len(roster) - len(missing) + len(extras)}
        participants.extend({**row, "source_group": group, "match_name": label, "source_table_name": table[label],
                             "status": "candidate_requires_review", "approved": False}
                            for label, row in roster.items())
    ids = [p["club_id"] for p in participants if p["club_id"] is not None]
    if len(set(ids)) != len(ids) or not set(ids) <= catalog_ids:
        raise ValueError("ID canônico inválido ou duplicado")
    return {"participants": participants, "participant_count": len(participants), "mapped_count": len(ids),
            "roster_listed_count": sum(p["roster_listed"] for p in participants),
            "first_phase_groups": summaries, "ignored_roster_duplicates": rejected}


def build_review(*, root=ROOT):
    root = Path(root)
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [e for e in inventory["evidence"] if e["year"] in YEARS and e["evidence_id"] == f"rsssf-a-{e['year']}"]
    if (sorted(e["year"] for e in entries) != list(YEARS)
            or any(e["file"] != ARCHIVE or e["source_id"] != e["evidence_id"] for e in entries)):
        raise ValueError("Inventário sem as evidências de 1977–1978")
    validate_evidence_inventory({"schema_version": inventory["schema_version"], "evidence": entries}, root)
    clubs = {c["id"] for c in json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]}
    editions = []
    with ZipFile(root / ARCHIVE) as bundle:
        for entry in sorted(entries, key=lambda e: e["year"]):
            raw = bundle.read(entry["archive_member"])
            if sha256(raw).hexdigest() != entry["sha256"]:
                raise ValueError("SHA-256 do membro diverge do inventário")
            year = entry["year"]
            editions.append({"year": year, "edition_id": entry["edition_id"], "evidence_id": entry["evidence_id"],
                             "source_url": entry["source_url"], "archived_sha256": entry["sha256"],
                             "institutional_context_url": CONTEXT[year], **review_edition(_archive_lines(raw), year, clubs)})
    return {"schema_version": 1, "scope": "brasileirao_serie_a_participacoes_piloto_1977_1978",
            "participation_candidates": sum(e["participant_count"] for e in editions),
            "editions": editions, "approved_results": 0, "ranking_authorized": False}


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
