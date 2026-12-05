"""Evidência candidata da primeira fase do Brasileiro de 1993."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import DATE, GAME, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEAR = 1993
HEADING = "Brazil 1993 Championship"
EVIDENCE = "rsssf-a-1993"
HASH = "9b286025828dda798b9603653f332106cf47a6ff60c4ebfbf6b79387120f1d06"
STOP = "Groups C and D - Playoff"
ROSTER = re.compile(r"^(.+) \((.+)-([A-Z]{2})\)$")
ROW = re.compile(r"^\d+-(.+?)\s+(\d+)\s+\d+\s+\d+\s+\d+\s+\d+\s*-")
ROUND = re.compile(r"^Round (\d+)$")
DUAL_NOTE = "[match also valid for Recopa Sudamericana 1992]"
CLUBS = (
    ("Esporte Clube BAHIA", "BA", "Bahia", "bahia"),
    ("Esporte Clube VITÓRIA", "BA", "Vitória", "vitoria"),
    ("CEARÁ Sporting Club", "CE", "Ceará", "ceara"),
    ("FORTALEZA Esporte Clube", "CE", "Fortaleza", "fortaleza"),
    ("Associação DESPORTIVA Ferroviária", "ES", "Desportiva", None),
    ("GOIÁS Esporte Clube", "GO", "Goiás", None),
    ("AMÉRICA Futebol Clube", "MG", "América", None),
    ("Clube ATLÉTICO Mineiro", "MG", "Atlético-MG", "atletico_mg"),
    ("CRUZEIRO Esporte Clube", "MG", "Cruzeiro", "cruzeiro"),
    ("PAYSANDU Sport Club", "PA", "Paysandu", None),
    ("Clube do REMO", "PA", "Remo", None),
    ("Clube NÁUTICO Capibaribe", "PE", "Náutico", None),
    ("SANTA CRUZ Futebol Clube", "PE", "Santa Cruz", None),
    ("SPORT Club do RECIFE", "PE", "Sport", "sport"),
    ("Clube ATLÉTICO Paranaense", "PR", "Atlético-PR", "athletico_pr"),
    ("CORITIBA Football Club", "PR", "Coritiba", "coritiba"),
    ("PARANÁ Clube", "PR", "Paraná", None),
    ("BOTAFOGO de Futebol and Regatas", "RJ", "Botafogo", "botafogo"),
    ("Clube de Regatas FLAMENGO", "RJ", "Flamengo", "flamengo"),
    ("FLUMINENSE Football Club", "RJ", "Fluminense", "fluminense"),
    ("Clube de Regatas VASCO DA GAMA", "RJ", "Vasco da Gama", "vasco"),
    ("GRÊMIO de Football Porto Alegrense", "RS", "Grêmio", "gremio"),
    ("Sport Club INTERNACIONAL", "RS", "Internacional", "internacional"),
    ("CRICIÚMA Esporte Clube", "SC", "Criciúma", None),
    ("Clube Atlético BRAGANTINO", "SP", "Bragantino", "bragantino"),
    ("Sport Club CORINTHIANS Paulista", "SP", "Corinthians", "corinthians"),
    ("GUARANI Futebol Clube", "SP", "Guarani", "guarani"),
    ("Sociedade Esportiva PALMEIRAS", "SP", "Palmeiras", "palmeiras"),
    ("Associação PORTUGUESA de Desportos", "SP", "Portuguesa", "portuguesa"),
    ("SANTOS Futebol Clube", "SP", "Santos", "santos"),
    ("SÃO PAULO Futebol Clube", "SP", "São Paulo", "sao_paulo"),
    ("UNIÃO SÃO JOÃO Esporte Clube", "SP", "União São João", None),
)


def _group(lines, group):
    table_at = lines.index("Table")
    table = {}
    for line in lines[table_at + 1:]:
        if row := ROW.match(line):
            table_name = row[1].strip()
            name = "América" if group == "D" and table_name == "América-MG" else table_name
            if name in table:
                raise ValueError("Clube duplicado na tabela")
            table[name] = (table_name, int(row[2]))
    day = None
    rounds = []
    pairs = {}
    witnessed = set()
    dual_notes = []
    for line in lines[:table_at]:
        if marker := ROUND.fullmatch(line):
            if int(marker[1]) != len(rounds) + 1:
                raise ValueError("Rodada fora da sequência literal")
            rounds.append([])
            witnessed = set()
            day = None
        if stamp := DATE.fullmatch(line):
            day = stamp[1]
        if game := GAME.fullmatch(line):
            home, away = game[1].strip(), game[4].strip()
            if away.endswith(DUAL_NOTE):
                if (group, home, away.removesuffix(DUAL_NOTE).strip()) != ("A", "São Paulo", "Cruzeiro"):
                    raise ValueError("Anotação de outra competição inesperada")
                away = away.removesuffix(DUAL_NOTE).strip()
                dual_notes.append(line)
            key = (home, away)
            if (not day or not rounds or home == away or key in pairs or home in witnessed
                    or away in witnessed or home not in table or away not in table):
                raise ValueError("Partida duplicada, sem data ou fora da chave/rodada")
            witnessed.update(key)
            rounds[-1].append(key)
            pairs[key] = {"source_round": len(rounds), "source_date": day, "source_fixture": line,
                          "home": home, "away": away}
    expected = {(h, a) for h in table for a in table if h != a}
    counts = Counter(n for pair in pairs for n in pair)
    if (len(table) != 8 or pairs.keys() != expected or [len(r) for r in rounds] != [4] * 14
            or any(counts[name] != entry[1] or entry[1] != 14 for name, entry in table.items())
            or len(dual_notes) != (1 if group == "A" else 0)):
        raise ValueError("Pares mandante/visitante, tabelas ou cobertura divergentes")
    return table, pairs, dual_notes


def review_lines(lines, catalog):
    roster_at = lines.index("PARTICIPANTS", lines.index(HEADING))
    phase = lines.index("First Phase", roster_at)
    roster = lines[roster_at + 1:phase]
    stop = lines.index(STOP, phase)
    headings = [i for i, line in enumerate(lines[phase + 1:stop], phase + 1) if line.startswith("Group ")]
    if [lines[i] for i in headings] != [f"Group {g}" for g in "ABCD"] or len(roster) != len(CLUBS):
        raise ValueError("Roster ou limites dos grupos divergentes")
    groups = {g: _group(lines[start + 1:end], g)
              for g, start, end in zip("ABCD", headings, headings[1:] + [stop], strict=True)}
    membership = {name: g for g, (table, _, _) in groups.items() for name in table}
    if len(membership) != sum(len(table) for table, _, _ in groups.values()) or membership.keys() != {entry[2] for entry in CLUBS}:
        raise ValueError("Tabelas e roster não têm os mesmos 32 clubes")
    participants = []
    for entry, (literal, uf, name, cid) in zip(roster, CLUBS):
        parsed = ROSTER.fullmatch(entry)
        if not parsed or (parsed[1], parsed[3]) != (literal, uf) or (cid and cid not in catalog):
            raise ValueError("Identidade literal ou canônica divergente")
        group = membership[name]
        table, pairs, _ = groups[group]
        participants.append({"match_name": name, "source_roster": entry, "source_city": parsed[2],
                             "source_uf": uf, "club_id": cid, "source_group": group,
                             "source_table_name": table[name][0], "source_table_games": table[name][1],
                             "played_games": sum(name in key for key in pairs),
                             "played_witness": next(w for key, w in pairs.items() if name in key),
                             "status": "candidate_requires_review", "approved": False})
    return {"participants": participants, "candidate_count": len(participants),
            "mapped_count": sum(r["club_id"] is not None for r in participants),
            "numeric_fixtures": sum(len(pairs) for _, pairs, _ in groups.values()),
            "group_evidence": {g: {"source_group": g, "numeric_fixtures": len(pairs),
                                   "structural_path": "direct_route" if g in "AB" else "playoff_route",
                                   "dual_scope_fixture_notes": notes}
                               for g, (_, pairs, notes) in groups.items()},
            "excluded_scope_starts_at": STOP, "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [e for e in inventory["evidence"] if e["year"] == YEAR and e["evidence_id"] == EVIDENCE]
    if (len(entries) != 1 or entries[0]["edition_id"] != "brasileirao:1993"
            or entries[0]["file"] != ARCHIVE or entries[0]["source_id"] != EVIDENCE
            or entries[0]["archive_member"] != "br1993.bin" or entries[0]["sha256"] != HASH):
        raise ValueError("Inventário de 1993 divergente")
    validate_evidence_inventory({"schema_version": inventory["schema_version"], "evidence": entries}, root)
    entry = entries[0]
    with ZipFile(root / ARCHIVE) as bundle:
        raw = bundle.read(entry["archive_member"])
    if sha256(raw).hexdigest() != HASH:
        raise ValueError("SHA-256 do membro de 1993 divergente")
    catalog = {row["id"] for row in json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]}
    return {"schema_version": 1, "year": YEAR, "edition_id": entry["edition_id"], "evidence_id": EVIDENCE,
            "source_url": entry["source_url"], "archived_sha256": HASH, **review_lines(_archive_lines(raw), catalog)}


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
