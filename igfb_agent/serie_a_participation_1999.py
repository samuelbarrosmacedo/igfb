"""Pesquisa isolada da participação positiva na primeira fase de 1999."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import DATE, GAME, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEAR = 1999
EDITION_ID = "brasileirao:1999"
EVIDENCE_ID = "rsssf-a-1999"
ARCHIVE_MEMBER = "br1999.bin"
ARCHIVE_SHA = "f715fd77cdcfc6a15b875f6ebab4ecd766f3e6b99d9632efb08d895ff75bb476"
HEADING = "Brazil 1999 Championship"
CLUBS = {
    "Corinthians": "corinthians", "Cruzeiro": "cruzeiro", "Vasco da Gama": "vasco",
    "Ponte Preta": None, "São Paulo": "sao_paulo", "Vitória": "vitoria",
    "Atlético/MG": "atletico_mg", "Guarani": "guarani", "Atlético/PR": "athletico_pr",
    "Palmeiras": "palmeiras", "Santos": "santos", "Flamengo": "flamengo",
    "Coritiba": "coritiba", "Botafogo/RJ": "botafogo", "Gama": None,
    "Internacional": "internacional", "Paraná": None, "Grêmio": "gremio",
    "Juventude": "juventude", "Botafogo/SP": None, "Portuguesa": "portuguesa", "Sport": "sport",
}
TABLE = re.compile(r"^(\d+)\.(.+?)\s+(\d+)\s+\d+\s+\d+\s+\d+\s+\d+-\d+\s+\d+(?:\s+(?:Qualified|Relegated))?$")
ROUND = re.compile(r"^Round (\d+)(?: \[([A-Z][a-z]{2} \d{1,2})\])?$")
MOVED = re.compile(r"^Moved Matches(?: \[([A-Z][a-z]{2} \d{1,2})\])?$")
TABLE_NOTES = (
    "[NB: Vasco-Paraná of Aug 19 included]",
    "[NB: São Paulo-Internacional and São Paulo-Botafogo/RJ included as 0-1]",
)
AWARD = "[awarded 0-1 (player Hiroshi ineligible)]"
AWARDS = {("São Paulo", "Botafogo/RJ"): [6, 1], ("São Paulo", "Internacional"): [2, 2]}
ABANDONED = "Vasco da Gama abd Paraná      [abandoned at 1-1 in 90' after third Vasco"
INLINE_NOTES = {
    "Vitória       0-0 Ponte Preta  was sent off and Vasco president Miranda": "Vitória 0-0 Ponte Preta",
    "Cruzeiro      1-0 Sport        threatened the referee; result apparently stood]": "Cruzeiro 1-0 Sport",
}
VENUE_NOTES = {"[in Juiz de Fora]", "[in Rio de Janeiro]"}
ABANDONED_PAIR = frozenset(("Vasco da Gama", "Paraná"))


def _table(fragment):
    if tuple(fragment[-2:]) != TABLE_NOTES:
        raise ValueError("Notas da tabela divergentes")
    rows = {}
    for line in fragment[:-2]:
        if line == "---------------------------------------":
            continue
        m = TABLE.fullmatch(line)
        if not m or int(m[1]) != len(rows) + 1 or m[2].strip() in rows:
            raise ValueError("Tabela da primeira fase divergente")
        rows[m[2].strip()] = int(m[3])
    if set(rows) != set(CLUBS) or set(rows.values()) != {21}:
        raise ValueError("Clubes ou contagem da tabela divergentes")
    return rows


def review_lines(lines, catalog):
    start = lines.index(HEADING)
    if lines[start + 1:start + 3] != [HEADING, "Table:"]:
        raise ValueError("Cabeçalho de 1999 divergente")
    phase = lines.index("Round 1", start + 3)
    end = lines.index("Championship Playoff", phase + 1)
    final_table = lines.index("Table:", phase + 1, end)
    opening, closing = _table(lines[start + 3:phase]), _table(lines[final_table + 1:end])
    if list(opening.items()) != list(closing.items()) or any(
        cid not in catalog for cid in CLUBS.values() if cid is not None
    ):
        raise ValueError("Tabelas ou identidades canônicas divergentes")
    pairs, safe, awards, exceptions, notes = set(), [], [], [], set()
    current_round, date = 0, None
    for raw in lines[phase:final_table]:
        if (m := ROUND.fullmatch(raw)):
            if int(m[1]) != current_round + 1:
                raise ValueError("Sequência de rodadas divergente")
            current_round, date = int(m[1]), m[2]
            continue
        if (m := MOVED.fullmatch(raw)):
            date = m[1]
            continue
        if (m := DATE.fullmatch(raw)):
            date = m[1]
            continue
        if raw == ABANDONED:
            if current_round != 11 or date != "Aug 19" or exceptions:
                raise ValueError("Ocorrência Vasco–Paraná divergente")
            exceptions.append({"source_date": date, "source_fixture": raw, "source_note_continuations":
                               list(INLINE_NOTES), "status": "abandoned_result_not_verified"})
            continue
        if raw.startswith("["):
            continue
        if raw in INLINE_NOTES:
            notes.add(raw)
        m = GAME.fullmatch(INLINE_NOTES.get(raw, raw))
        if not m or not date:
            raise ValueError(f"Linha de partida sem interpretação: {raw}")
        home, away_and_note = m[1].strip(), m[4].strip()
        away = next((n for n in CLUBS if away_and_note == n or away_and_note.startswith(n + " ")), None)
        if home not in CLUBS or away is None or home == away:
            raise ValueError("Identidade do jogo fora da tabela")
        pair = frozenset((home, away))
        if pair in pairs or pair == ABANDONED_PAIR:
            raise ValueError("Partida repetida ou Vasco–Paraná como placar terminado")
        pairs.add(pair)
        tail = away_and_note[len(away):].strip()
        actual = [int(m[2]), int(m[3])]
        fixture = {"home": home, "away": away, "source_fixture": raw, "source_date": date}
        expected_award = AWARDS.get((home, away))
        if expected_award is not None:
            if tail != AWARD or actual != expected_award:
                raise ValueError("Ocorrência administrativa de São Paulo divergente")
            awards.append({**fixture, "field_score_archived": actual, "table_award_archived": [0, 1]})
        else:
            if tail and tail not in VENUE_NOTES:
                raise ValueError(f"Nota de partida não reconhecida: {tail}")
            safe.append(fixture)
    expected_pairs = {frozenset(pair) for pair in combinations(CLUBS, 2)}
    if (current_round != 21 or pairs != expected_pairs - {ABANDONED_PAIR}
            or len(awards) != 2 or len(safe) != 228 or len(exceptions) != 1 or notes != set(INLINE_NOTES)):
        raise ValueError("Não conciliam os 231 pares nominais, 228 testemunhos e três exceções")
    n = Counter(team for fixture in safe for team in (fixture["home"], fixture["away"]))
    participants = [
        {"match_name": name, "source_table_games": closing[name], "numeric_fixtures": n[name],
         "played_witness": next(g for g in safe if name in (g["home"], g["away"])),
         "club_id": cid, "status": "candidate_requires_review", "approved": False}
        for name, cid in CLUBS.items()
    ]
    return {"participants": participants, "candidate_count": len(participants),
            "mapped_count": sum(c is not None for c in CLUBS.values()),
            "scheduled_pairs": len(expected_pairs), "numeric_fixtures": len(safe),
            "recorded_numeric_with_awards": len(safe) + len(awards),
            "administrative_awards": awards, "abandoned_exceptions": exceptions,
            "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    i = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [x for x in i["evidence"] if x["year"] == YEAR and x["evidence_id"] == EVIDENCE_ID]
    expected = {"edition_id": EDITION_ID, "source_id": EVIDENCE_ID, "file": ARCHIVE,
                "archive_member": ARCHIVE_MEMBER, "sha256": ARCHIVE_SHA}
    if len(entries) != 1 or any(entries[0].get(k) != v for k, v in expected.items()):
        raise ValueError("Inventário de pesquisa de 1999 divergente")
    validate_evidence_inventory({"schema_version": i["schema_version"], "evidence": entries}, root)
    with ZipFile(root / ARCHIVE) as archive:
        raw = archive.read(ARCHIVE_MEMBER)
    if sha256(raw).hexdigest() != ARCHIVE_SHA:
        raise ValueError("SHA-256 do membro arquivado divergente")
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    return {"schema_version": 1, "year": YEAR, "edition_id": EDITION_ID, "source_heading": HEADING,
            "evidence_id": EVIDENCE_ID, "source_url": entries[0]["source_url"], "archived_sha256": ARCHIVE_SHA,
            **review_lines(_archive_lines(raw), {row["id"] for row in catalog["clubs"]})}


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
