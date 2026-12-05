"""Presenças documentais de 1979, distinguindo entradas tardias e desistências."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import DATE, GAME, ROSTER_ITEM, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEAR = 1979
EDITION = "brasileirao:1979"
EVIDENCE = "rsssf-a-1979"
CBF_1979 = "https://www.cbf.com.br/futebol-brasileiro/noticias/noticias-supercopa/a/flamengo-vai-para-sua-60-participacao-seguida-no-brasileirao-betano"
SPFC_1979 = "https://www.saopaulofc.net/tricolor-no-brasileiro-tradicao-e-numeros-indiscutiveis/"
JOURNAL_GROUP_K = "https://hemeroteca-pdf.bn.gov.br/194018/per194018_1979_00072.pdf#page=13"
TABLE = re.compile(r"^(\d+)-(.+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+\d+\s*-\s*\d+\s+\d+(\s+Qualified)?$")
SPECIAL_GAME = re.compile(r"^(.+?)\s+(awd|n/p|dns)\s+(.+?)(?:\s+\[.*)?$")
QUALIFIER_REPLACEMENTS = {"São Paulo-RS", "Botafogo-PB", "Náutico", "ABC"}
WITHDRAWN = {
    "SC Corinthians P": ("corinthians", CBF_1979),
    "A Portuguesa D": ("portuguesa", SPFC_1979),
    "Santos FC": ("santos", CBF_1979),
    "São Paulo FC": ("sao_paulo", CBF_1979),
}
ALIASES = {
    ("A Chapecoense de Futebol", "SC"): ("Chapecoense", None),
    ("AA Anapolina", "GO"): ("Anapolina", None),
    ("AA Caldense", "MG"): ("Caldense", None),
    ("AA Colatina", "ES"): ("Colatina", None),
    ("AA Francana", "SP"): ("Francana", None),
    ("AA Internacional", "SP"): ("Internacional-SP", None),
    ("ABC FC", "RN"): ("ABC", None),
    ("ACD Potiguar", "RN"): ("Potiguar", None),
    ("AD Confiança", "SE"): ("Confiança", None),
    ("AD Leônico", "BA"): ("Leônico", None),
    ("AO Itabaiana", "SE"): ("Itabaiana", None),
    ("Agr. Sp. Arapiraq. - ASA", "AL"): ("ASA", None),
    ("Americano FC", "RJ"): ("Americano", None),
    ("América FC", "MG"): ("América-MG", None),
    ("América FC", "RJ"): ("América-RJ", None),
    ("América FC", "RN"): ("América-RN", None),
    ("Assoc. Desportiva FVRD", "ES"): ("Desportiva", None),
    ("At. Rio Negro Clube", "AM"): ("Rio Negro", None),
    ("Atlético C Goianiense", "GO"): ("Atlético-GO", None),
    ("Avaí FC", "SC"): ("Avaí", None),
    ("Botafogo FC", "PB"): ("Botafogo-PB", None),
    ("Botafogo FR", "RJ"): ("Botafogo-RJ", "botafogo"),
    ("Brasília EC", "DF"): ("Brasília", None),
    ("C Atlético Mineiro", "MG"): ("Atlético-MG", "atletico_mg"),
    ("C Náutico Capibaribe", "PE"): ("Náutico", None),
    ("CE Dom Bosco", "MT"): ("Dom Bosco", None),
    ("CR Flamengo", "RJ"): ("Flamengo", "flamengo"),
    ("CR Guará", "DF"): ("Guará", None),
    ("CR Vasco da Gama", "RJ"): ("Vasco da Gama", "vasco"),
    ("Campinense Clube", "PB"): ("Campinense", None),
    ("Campo Grande AC", "RJ"): ("Campo Grande", None),
    ("Ceará SC", "CE"): ("Ceará", "ceara"),
    ("Central SC", "PE"): ("Central", None),
    ("Centro Sport. Alagoano - CSA", "AL"): ("CSA", None),
    ("Clube Atlético Paranaense", "PR"): ("Atlético-PR", "athletico_pr"),
    ("Clube de Regatas Brasil - CRB", "AL"): ("CRB", None),
    ("Clube do Remo", "PA"): ("Remo", None),
    ("Colorado EC", "PR"): ("Colorado", None),
    ("Comercial FC", "SP"): ("Comercial-SP", None),
    ("Coritiba FC", "PR"): ("Coritiba", "coritiba"),
    ("Criciúma EC", "SC"): ("Criciúma", None),
    ("Cruzeiro EC", "MG"): ("Cruzeiro", "cruzeiro"),
    ("EC Bahia", "BA"): ("Bahia", "bahia"),
    ("EC Comerical", "MS"): ("Comercial-MS", None),
    ("EC Juventude", "RS"): ("Juventude", "juventude"),
    ("EC Novo Hamburgo", "RS"): ("Novo Hamburgo", None),
    ("EC Operário Varz.", "MT"): ("Operário-MT", None),
    ("EC São Bento", "SP"): ("São Bento", None),
    ("EC Vitória", "BA"): ("Vitória", "vitoria"),
    ("EC XV de Novembro de Jaú", "SP"): ("XV de Novembro/J", None),
    ("EC XV de Novembro", "SP"): ("XV de Novembro/P", None),
    ("Ferroviário AC", "CE"): ("Ferroviário", None),
    ("Figueirense FC", "SC"): ("Figueirense", None),
    ("Fluminense FC", "BA"): ("Fluminense-BA", None),
    ("Fluminense FC", "RJ"): ("Fluminense-RJ", "fluminense"),
    ("Fortaleza EC", "CE"): ("Fortaleza", "fortaleza"),
    ("GE Brasil", "RS"): ("Brasil", None),
    ("Goiás EC", "GO"): ("Goiás", None),
    ("Goiânia EC", "GO"): ("Goiânia", None),
    ("Goytacaz FC", "RJ"): ("Goytacaz", None),
    ("Grêmio FBPA", "RS"): ("Grêmio", "gremio"),
    ("Grêmio de Esp. Maringá", "PR"): ("Grêmio Maringá", None),
    ("Guarani FC", "SP"): ("Guarani", "guarani"),
    ("Itabuna AC", "BA"): ("Itabuna", None),
    ("Itumbiara EC", "GO"): ("Itumbiara", None),
    ("Joinville EC", "SC"): ("Joinville", None),
    ("Londrina EC", "PR"): ("Londrina", None),
    ("Maranhão AC", "MA"): ("Maranhão", None),
    ("Mixto EC", "MT"): ("Mixto", None),
    ("Moto Clube", "MA"): ("Moto Clube", None),
    ("Nacional FC", "AM"): ("Nacional", None),
    ("Nacional Fast Clube", "AM"): ("Fast", None),
    ("Operário FC", "MS"): ("Operário-MS", None),
    ("Operário FEC", "PR"): ("Operário-PR", None),
    ("Paysandu SC", "PA"): ("Paysandu", None),
    ("Piauí EC", "PI"): ("Piauí", None),
    ("Rio Branco AC", "ES"): ("Rio Branco", None),
    ("River AC", "PI"): ("River", None),
    ("SC Internacional", "RS"): ("Internacional-RS", "internacional"),
    ("SC São Paulo", "RS"): ("São Paulo-RS", None),
    ("SE Gama", "DF"): ("Gama", None),
    ("SE Palmeiras", "SP"): ("Palmeiras", "palmeiras"),
    ("SE Tiradentes", "PI"): ("Tiradentes", None),
    ("SER Caxias", "RS"): ("Caxias", None),
    ("Sampaio Corrêa FC", "MA"): ("Sampaio Corrêa", None),
    ("Santa Cruz FC", "PE"): ("Santa Cruz", None),
    ("Sergipe SC", "SE"): ("Sergipe", None),
    ("Sport Club do Recife", "PE"): ("Sport", "sport"),
    ("Treze FC", "PB"): ("Treze", None),
    ("Tuna Luso Brasileira", "PA"): ("Tuna Luso", None),
    ("Uberaba SC", "MG"): ("Uberaba", None),
    ("Uberlândia EC", "MG"): ("Uberlândia", None),
    ("Vila Nova FC", "GO"): ("Vila Nova-GO", None),
    ("Villa Nova AC", "MG"): ("Villa Nova-MG", None),
}
TABLE_ALIASES = {"Brasil (Pelotas)": "Brasil"}
STATUS_FIXTURES = {
    "B": {("São Paulo-RS", "awd", "Operário-PR")},
    "C": {("Comercial-MS", "n/p", "Guará")},
    "J": {("Figueirense", "n/p", "ABC"), ("ABC", "n/p", "Grêmio Maringá")},
    "R": {("Goiás", "dns", "Atlético-MG"), ("Atlético-MG", "dns", "Internacional-RS")},
}
STATUS_NOTES = {
    "B": ("[Paquito]                                 Operário had only 6 players in the",
          "field at 85', originally 0-1]"),
    "R": ("points awarded to Goiás]", "points awarded to Internacional]"),
}


def _roster(lines):
    rows = {}
    for line in lines:
        matches = list(ROSTER_ITEM.finditer(line))
        if (len(matches) != 2 or matches[0].start() or matches[-1].end() != len(line)
                or matches[0].end() != matches[1].start()):
            raise ValueError(f"Roster não reconhecido: {line}")
        for match in matches:
            raw, location = (part.strip() for part in match.groups())
            marker = re.search(r"(?:^|-)([A-Z]{2})$", location)
            uf = marker[1] if marker else None
            if (raw, uf) not in ALIASES:
                raise ValueError(f"Alias exato ausente: {raw} ({location})")
            label, cid = ALIASES[(raw, uf)]
            if label in rows:
                raise ValueError("Linha repetida no roster")
            rows[label] = {"source_name": raw, "source_location": location, "source_uf": uf, "club_id": cid}
    return rows


def _withdrawals(lines):
    text = " ".join(lines)
    required = ("would also be byes to second phase", "these four teams refused to play the Second Phase",
                "were replaced by the four best fifth places from Groups A to F")
    matches = list(ROSTER_ITEM.finditer(text.split(" would also be ", 1)[0]))
    found = [(m[1].strip(" ,").removeprefix("and "), m[2]) for m in matches]
    if (not all(fragment in text for fragment in required)
            or found != [(name, "Santos-SP" if name == "Santos FC" else "São Paulo-SP") for name in WITHDRAWN]):
        raise ValueError("Declaração original de desistência divergente")
    return [{"source_name": name, "source_location": loc, "source_uf": "SP", "club_id": WITHDRAWN[name][0],
             "status": "withdrew_before_playing", "counts_as_participation": False, "approved": False,
             "institutional_1979_source_url": WITHDRAWN[name][1]} for name, loc in found]


def _table(lines, size):
    rows = {}
    for line in lines:
        if re.fullmatch(r"-+", line):
            continue
        m = TABLE.fullmatch(line)
        if not m:
            raise ValueError(f"Tabela não reconhecida: {line}")
        index, raw, played, wins, draws, losses, qualified = m.groups()
        name = TABLE_ALIASES.get(raw, raw)
        if (name in rows or int(index) != len(rows) + 1
                or int(played) != int(wins) + int(draws) + int(losses) or not 0 < int(played) < size):
            raise ValueError("Tabela sem nomes únicos ou jogos coerentes")
        rows[name] = {"source_table_name": raw, "table_played": int(played),
                      "source_table_order": int(index), "qualified_marker": bool(qualified)}
    if len(rows) != size:
        raise ValueError("Número de equipes na tabela divergente")
    return rows


def _fixtures(lines, group, size):
    day = None
    played = Counter()
    numeric, statuses, all_pairs, notes, corrected = set(), set(), set(), [], []
    for line in lines:
        if date_marker := DATE.fullmatch(line):
            day = date_marker[1]
            continue
        if line in STATUS_NOTES.get(group, ()):
            notes.append(line)
            continue
        if line.startswith("[") and line.endswith("]"):
            continue
        if not day:
            raise ValueError("Partida sem data no arquivo")
        if special := SPECIAL_GAME.fullmatch(line):
            home, token, away = special.groups()
            statuses.add((home, token, away))
        elif game := GAME.fullmatch(line):
            home, away = game[1], game[4]
            if (group, day, home, game[2], game[3], away) == ("K", "Nov 18", "São Paulo-RS", "1", "0", "Goiás"):
                corrected.append({"date_label": day, "source_home": home, "source_away": away,
                                  "derived_away": "Goytacaz", "source_url": JOURNAL_GROUP_K})
                away = "Goytacaz"
            numeric.update((home, away))
        else:
            raise ValueError(f"Linha de partida não reconhecida: {line}")
        if not special or token != "n/p":
            played.update((home, away))
        pair = frozenset((home, away))
        if len(pair) != 2 or pair in all_pairs:
            raise ValueError("Confronto duplicado ou sem dois clubes")
        all_pairs.add(pair)
    if (len(all_pairs) != size * (size - 1) // 2 or statuses != STATUS_FIXTURES.get(group, set())
            or notes != list(STATUS_NOTES.get(group, ())) or len(corrected) != int(group == "K")):
        raise ValueError("Cobertura de confrontos ou exceções divergentes")
    return numeric, played, len(all_pairs) - len(statuses), sorted(statuses), corrected


def review_lines(lines, catalog_ids):
    phase1 = lines.index("First Phase")
    phase2 = lines.index("Second Phase", phase1)
    phase3 = lines.index("Third Phase", phase2)
    stop = lines.index("Semifinal", phase3)
    first_group = lines.index("Group A", phase1)
    stage2 = lines.index("Byes to Second Phase:", phase1, first_group)
    stage3 = lines.index("Byes to Third Phase:", stage2, first_group)
    byes2 = _roster(lines[stage2 + 1:stage3])
    byes3 = _roster(lines[stage3 + 1:stage3 + 2])
    if lines[phase2 + 1:lines.index("Group I", phase2)] != ["Byes: Palmeiras and Guarani"]:
        raise ValueError("Reiteração das entradas da terceira fase divergente")
    withdrawals = _withdrawals(lines[stage3 + 2:first_group])
    fixtures, participants, corrected = {}, {}, []
    qualified = {1: set(), 2: set()}
    for phase, letters, lo, hi, size in ((1, "ABCDEFGH", phase1, phase2, 10),
                                         (2, "IJKLMNO", phase2, phase3, 8),
                                         (3, "PQRS", phase3, stop, 4)):
        starts = [lines.index(f"Group {group}", lo, hi) for group in letters] + [hi]
        seen = set()
        for group, start, finish in zip(letters, starts[:-1], starts[1:], strict=True):
            block = lines[start + 1:finish]
            first_date = next(i for i, line in enumerate(block) if DATE.fullmatch(line))
            table_index = block.index("Table", first_date)
            table = _table(block[table_index + 1:], size)
            names, played, games, statuses, corrections = _fixtures(block[first_date:table_index], group, size)
            corrected.extend(corrections)
            if (names != table.keys() or names & seen
                    or played != {club: row["table_played"] for club, row in table.items()}):
                raise ValueError("Jogos com placar e tabela divergem no conjunto de clubes")
            seen.update(names)
            roster = _roster(block[:first_date]) if phase == 1 else {}
            if (phase == 1 and roster.keys() != names) or (phase != 1 and first_date):
                raise ValueError("Roster e partidas da fase divergentes")
            fixtures[group] = {"clubs_with_played_fixture": len(names), "numeric_score_fixtures": games,
                               "special_fixture_records": statuses}
            for name, raw_table in table.items():
                if phase == 1:
                    order_limit = 4 if group in "ABCDEF" else 8
                    is_replacement = raw_table["source_table_order"] == 5 and name in QUALIFIER_REPLACEMENTS
                    if raw_table["qualified_marker"] != (raw_table["source_table_order"] <= order_limit or is_replacement):
                        raise ValueError("Classificação ou substituição da primeira fase divergente")
                if phase == 2 and raw_table["qualified_marker"] != (raw_table["source_table_order"] <= 2):
                    raise ValueError("Classificação da segunda fase divergente")
                if phase in qualified and raw_table["qualified_marker"]:
                    qualified[phase].add(name)
                if name not in participants:
                    source_roster = {1: roster, 2: byes2, 3: byes3}[phase]
                    if name not in source_roster:
                        raise ValueError(f"Entrada tardia não documentada: {name}")
                    participants[name] = {**source_roster[name], "match_name": name, "entry_phase": phase,
                                          "entry_group": group, "source_table_name": raw_table["source_table_name"],
                                          "documentary_status": "candidate_requires_review", "approved": False}
        expected = {1: set(participants), 2: qualified[1] | byes2.keys(), 3: qualified[2] | byes3.keys()}[phase]
        if seen != expected or (phase > 1 and {n for n, r in participants.items() if r["entry_phase"] == phase}
                                != (byes2.keys() if phase == 2 else byes3.keys())):
            raise ValueError("Entradas efetivas não correspondem à fase documentada")
    replacements = {name for name in qualified[1] if participants[name]["entry_group"] in "ABCDEF"
                    and name in QUALIFIER_REPLACEMENTS}
    if replacements != QUALIFIER_REPLACEMENTS:
        raise ValueError("Substitutos não confirmados em ambas as fases")
    for name in sorted(replacements):
        participants[name]["advanced_as_replacement"] = True
    excluded_ids = {r["club_id"] for r in withdrawals}
    ids = [r["club_id"] for r in participants.values() if r["club_id"] is not None]
    if (len(set(ids)) != len(ids) or not set(ids) <= catalog_ids or excluded_ids & set(ids)
            or not excluded_ids <= catalog_ids):
        raise ValueError("ID não cadastrado, duplicado ou atribuído a desistente")
    return {"participants": list(participants.values()), "withdrawn_before_playing": withdrawals,
            "groups": fixtures, "documented_fixture_corrections": corrected,
            "positive_entries_by_phase": {phase: sum(r["entry_phase"] == phase for r in participants.values())
                                          for phase in (1, 2, 3)},
            "mapped_count": len(ids), "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [e for e in inventory["evidence"] if e["year"] == YEAR and e["evidence_id"] == EVIDENCE]
    if (len(entries) != 1 or entries[0]["edition_id"] != EDITION or entries[0]["file"] != ARCHIVE
            or entries[0]["source_id"] != EVIDENCE):
        raise ValueError("Inventário de 1979 divergente")
    validate_evidence_inventory({"schema_version": inventory["schema_version"], "evidence": entries}, root)
    e = entries[0]
    with ZipFile(root / ARCHIVE) as bundle:
        raw = bundle.read(e["archive_member"])
    if sha256(raw).hexdigest() != e["sha256"]:
        raise ValueError("SHA-256 do membro não corresponde ao inventário")
    clubs = {c["id"] for c in json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]}
    return {"schema_version": 1, "year": YEAR, "edition_id": EDITION, "evidence_id": EVIDENCE,
            "source_url": e["source_url"], "archived_sha256": e["sha256"],
            **review_lines(_archive_lines(raw), clubs)}


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
