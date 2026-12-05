"""Candidate-only evidence of 1991–1992 Série A first-phase participation."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import DATE, GAME, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

HASHES = {
    1991: "465857ec058d76302c8dc2f2fdb550e5db094abc732b7f9a60fd9cdfb9bc66b2",
    1992: "77143ae2eddf356c6527c4032adc7ea26e6e89034c33aeefe0e0c117a9a95fee",
}
HEADING = "First Level - Série A"
MARKERS = {1991: ("PARTICIPANTS", "First Phase", "Semifinals"),
           1992: ("Participants", "FIRST PHASE", "Second Phase")}
ROSTER = re.compile(r"^(.+) \((.+)-([A-Z]{2})\)$")
ROW = re.compile(r"^(\d+)-(.+?)\s+(\d+)\s+\d+\s+\d+\s+\d+\s+\d+\s*-")
ROUND = re.compile(r"^Round (\d+)$")
AWARD = (
    "Fluminense      awd  Botafogo              [awarded 1-0, abandoned at 0-0",
    "[May 2]                                     during halftime due to pitch",
    "Santos          1-1  Palmeiras              invasion by Botafogo´s fans]",
)
COMMON = (
    ("Clube ATLÉTICO Mineiro", "MG", "Atlético-MG", "atletico_mg"),
    ("CRUZEIRO Esporte Clube", "MG", "Cruzeiro", "cruzeiro"),
    ("Clube NÁUTICO Capibaribe", "PE", "Náutico", None),
    ("SPORT Club do RECIFE", "PE", "Sport", "sport"),
    ("Clube ATLÉTICO Paranaense", "PR", "Atlético-PR", "athletico_pr"),
    ("BOTAFOGO de Futebol and Regatas", "RJ", "Botafogo", "botafogo"),
    ("Clube de Regatas FLAMENGO", "RJ", "Flamengo", "flamengo"),
    ("FLUMINENSE Football Club", "RJ", "Fluminense", "fluminense"),
    ("Clube de Regatas VASCO DA GAMA", "RJ", "Vasco da Gama", "vasco"),
    ("Sport Club INTERNACIONAL", "RS", "Internacional", "internacional"),
    ("Clube Atlético BRAGANTINO", "SP", "Bragantino", "bragantino"),
    ("Sport Club CORINTHIANS Paulista", "SP", "Corinthians", "corinthians"),
    ("Sociedade Esportiva PALMEIRAS", "SP", "Palmeiras", "palmeiras"),
    ("Associação PORTUGUESA de Desportos", "SP", "Portuguesa", "portuguesa"),
    ("SANTOS Futebol Clube", "SP", "Santos", "santos"),
    ("SÃO PAULO Futebol Clube", "SP", "São Paulo", "sao_paulo"),
)
BAHIA = ("Esporte Clube BAHIA", "BA", "Bahia", "bahia")
CLUBS = {
    1991: (BAHIA, ("Esporte Clube VITÓRIA", "BA", "Vitória", "vitoria"),
           ("Esporte Clube GOIÁS", "GO", "Goiás", None), *COMMON[:9],
           ("GRÊMIO de Foot Ball Porto Alegrense", "RS", "Grêmio", "gremio"), *COMMON[9:]),
    1992: (BAHIA, ("GOIÁS Esporte Clube", "GO", "Goiás", None), *COMMON[:2],
           ("PAYSANDU Sport Club", "PA", "Paysandu", None), *COMMON[2:12],
           ("GUARANI Futebol Clube", "SP", "Guarani", "guarani"), *COMMON[12:]),
}


def _table(lines):
    rows = {}
    for line in lines:
        if (match := ROW.match(line)) is not None:
            name = match[2].strip()
            if name in rows or int(match[1]) != len(rows) + 1:
                raise ValueError("Ordem ou clube repetido na tabela da primeira fase")
            rows[name] = int(match[3])
    return rows


def _fixtures(lines, year, known):
    matches = []
    separate = []
    pairs = set()
    blocks = []
    day = None
    i = 0
    while i < len(lines):
        raw = line = lines[i]
        i += 1
        if (m := ROUND.fullmatch(line)) is not None:
            if int(m[1]) != len(blocks) + 1:
                raise ValueError("Ordem de rodadas divergente")
            blocks.append(0)
            day = None
        if (m := DATE.fullmatch(line)) is not None:
            day = m[1]
        if " awd " in line:
            if year != 1991 or len(blocks) != 17 or separate or tuple(lines[i - 1:i + 2]) != AWARD:
                raise ValueError("Exceção administrativa não reconhecida")
            pair = frozenset(("Fluminense", "Botafogo"))
            if pair in pairs or not pair <= known:
                raise ValueError("Par administrativo divergente")
            pairs.add(pair)
            blocks[-1] += 1
            separate.append({"round": 17, "home": "Fluminense", "away": "Botafogo",
                             "status": "awarded_abandoned", "source_lines": list(AWARD)})
            day = "May 2"  # Data da próxima partida, entrelaçada com a nota anterior.
            raw = lines[i + 1]
            line = raw.split("              invasion by")[0]
            i += 2
        if (m := GAME.fullmatch(line)) is not None:
            home, away = m[1].strip(), m[4].strip()
            pair = frozenset((home, away))
            if not day or not blocks or len(pair) != 2 or pair in pairs or not pair <= known:
                raise ValueError("Partida sem data, duplicada ou fora do roster da edição")
            pairs.add(pair)
            blocks[-1] += 1
            matches.append({"round": len(blocks), "source_date": day, "source_fixture": raw,
                            "home": home, "away": away, "score": [int(m[2]), int(m[3])]})
        elif re.search(r"\b(?:W\.?O\.?|awd)\b", line, re.I) and not line.startswith("["):
            raise ValueError("Exceção administrativa não reconhecida")
    if blocks != [10] * 19 or len(pairs) != 190 or len(separate) != (1 if year == 1991 else 0):
        raise ValueError("Cobertura de rodadas ou pares divergente")
    return matches, separate


def review_lines(lines, year, catalog):
    roster_marker, phase_marker, scope_end = MARKERS[year]
    start = lines.index(HEADING, lines.index(f"Brazil {year} Championship"))
    roster_start = lines.index(roster_marker, start + 1)
    phase = lines.index(phase_marker, roster_start + 1)
    roster = lines[roster_start + 1:phase]
    if len(roster) != len(CLUBS[year]):
        raise ValueError("Roster divergente")
    participants = []
    for raw, (literal, uf, name, cid) in zip(roster, CLUBS[year], strict=True):
        item = ROSTER.fullmatch(raw)
        if item is None or (item[1], item[3]) != (literal, uf) or (cid is not None and cid not in catalog):
            raise ValueError("Identidade literal do roster divergente")
        participants.append({"match_name": name, "source_roster": raw, "source_city": item[2],
                             "source_uf": uf, "club_id": cid, "status": "candidate_requires_review",
                             "approved": False})
    table_start = lines.index("Table", phase + 1)
    end = lines.index(scope_end, table_start + 1)
    totals = _table(lines[table_start + 1:end])
    names = {p["match_name"] for p in participants}
    if totals.keys() != names or set(totals.values()) != {19}:
        raise ValueError("Roster e tabela da primeira fase não conciliam")
    matches, separate = _fixtures(lines[phase + 1:table_start], year, names)
    played = Counter(c for game in matches for c in (game["home"], game["away"]))
    administrative = Counter(c for game in separate for c in (game["home"], game["away"]))
    if played.keys() != names or dict(played + administrative) != totals:
        raise ValueError("Contagens de partidas e tabela não conciliam")
    for p in participants:
        name = p["match_name"]
        p.update(phase_table_games=totals[name], numeric_fixtures=played[name],
                 administrative_fixtures=administrative[name],
                 played_witness=next(g for g in matches if name in (g["home"], g["away"])))
    return {"participants": participants, "candidate_count": len(participants),
            "mapped_count": sum(p["club_id"] is not None for p in participants), "numeric_fixtures": len(matches),
            "administrative_fixtures": separate, "rounds": 19, "excluded_later_phase_start": scope_end,
            "approved_results": 0, "ranking_authorized": False}


def build_review(year, *, root=ROOT):
    root = Path(root)
    evidence_id, edition_id, member = f"rsssf-a-{year}", f"brasileirao:{year}", f"br{year}.bin"
    expected = HASHES[year]
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [e for e in inventory["evidence"] if e["year"] == year and e["evidence_id"] == evidence_id]
    if (len(entries) != 1 or any(entries[0][key] != value for key, value in
                                 {"edition_id": edition_id, "source_id": evidence_id, "file": ARCHIVE,
                                  "archive_member": member, "sha256": expected}.items())):
        raise ValueError("Inventário da edição divergente")
    validate_evidence_inventory({"schema_version": inventory["schema_version"], "evidence": entries}, root)
    with ZipFile(root / ARCHIVE) as z:
        raw = z.read(member)
    if sha256(raw).hexdigest() != expected:
        raise ValueError("SHA-256 do membro da edição divergente")
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    return {"schema_version": 1, "year": year, "edition_id": edition_id, "source_heading": HEADING,
            "evidence_id": evidence_id, "source_url": entries[0]["source_url"], "archived_sha256": expected,
            **review_lines(_archive_lines(raw), year, {c["id"] for c in catalog["clubs"]})}


if __name__ == "__main__":
    print(json.dumps({year: build_review(year) for year in HASHES}, ensure_ascii=False, indent=2))
