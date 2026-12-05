"""Prova documental de participação na primeira fase da Série A de 1994."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_participation_1971_1972 import DATE, GAME, _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEAR = 1994
EDITION_ID = "brasileirao:1994"
EVIDENCE_ID = "rsssf-a-1994"
ARCHIVE_MEMBER = "br1994.bin"
ARCHIVE_SHA = "86042ac326f434d38f5ad97cf90286ce3f4aad139596e519ae73009ed38f3723"
HEADING = "Brazil 1994 Championship"
GROUPS = ("A", "B", "C", "D")
TABLE_ROW = re.compile(r"^(\d+)\.(.+?)\s+(\d+)\s+\d+\s+\d+\s+\d+\s+\d+\s*-")
ROUND = re.compile(r"^Round (\d+)$")

# O local entre parênteses vem literalmente do roster; alguns registros só trazem UF.
CLUBS = (
    ("Esporte Clube BAHIA (Salvador-BA)", "BA", "Bahia", "bahia"),
    ("Esporte Clube VITÓRIA (Salvador-BA)", "BA", "Vitória", "vitoria"),
    ("Clube ATLÉTICO Mineiro (Belo Horizonte-MG)", "MG", "Atlético-MG", "atletico_mg"),
    ("CRUZEIRO Esporte Clube (Belo Horizonte-MG)", "MG", "Cruzeiro", "cruzeiro"),
    ("PAYSANDU Sport Club (Belém-PA)", "PA", "Paysandu", None),
    ("Clube do REMO (Belém-PA)", "PA", "Remo", None),
    ("Clube NÁUTICO Capibaribe (Recife-PE)", "PE", "Náutico", None),
    ("SPORT Club do RECIFE (PE)", "PE", "Sport", "sport"),
    ("PARANÁ Clube (Curitiba-PR)", "PR", "Paraná", None),
    ("BOTAFOGO de Futebol e Regatas (Rio de Janeiro-RJ)", "RJ", "Botafogo", "botafogo"),
    ("Clube de Regatas FLAMENGO (Rio de Janeiro-RJ)", "RJ", "Flamengo", "flamengo"),
    ("FLUMINENSE Football Club (Rio de Janeiro-RJ)", "RJ", "Fluminense", "fluminense"),
    ("Clube de Regatas VASCO DA GAMA (Rio de Janeiro-RJ)", "RJ", "Vasco da Gama", "vasco"),
    ("GRÊMIO Foot-Ball Porto Alegrense (Porto Alegre-RS)", "RS", "Grêmio", "gremio"),
    ("Sport Club INTERNACIONAL (Porto Alegre-RS)", "RS", "Internacional", "internacional"),
    ("CRICIÚMA Esporte Clube (SC)", "SC", "Criciúma", None),
    ("Clube Atlético BRAGANTINO (Bragança Paulista-SP)", "SP", "Bragantino", "bragantino"),
    ("Sport Club CORINTHIANS Paulista (São Paulo-SP)", "SP", "Corinthians", "corinthians"),
    ("GUARANI Futebol Clube (Campinas-SP)", "SP", "Guarani", "guarani"),
    ("Sociedade Esportiva PALMEIRAS (São Paulo-SP)", "SP", "Palmeiras", "palmeiras"),
    ("Associação PORTUGUESA de Desportos (São Paulo-SP)", "SP", "Portuguesa", "portuguesa"),
    ("SANTOS Futebol Clube (SP)", "SP", "Santos", "santos"),
    ("SÃO PAULO Futebol Clube (SP)", "SP", "São Paulo", "sao_paulo"),
    ("UNIÃO SÃO JOÃO Esporte Clube (Araras-SP)", "SP", "União São João", None),
)


def _read_group(fragment, group):
    t = fragment.index("Table")
    rows = {}
    for line in fragment[t + 1:]:
        if line.startswith("-"):
            continue
        match = TABLE_ROW.match(line)
        if not match or int(match[1]) != len(rows) + 1 or match[2].strip() in rows:
            raise ValueError(f"Tabela divergente no grupo {group}")
        rows[match[2].strip()] = int(match[3])
    if len(rows) != 6 or set(rows.values()) != {10}:
        raise ValueError(f"Cobertura da tabela divergente no grupo {group}")
    pairs, games, rounds, played_in_round = set(), [], [], set()
    date = None
    for line in fragment[:t]:
        if (m := ROUND.fullmatch(line)) is not None:
            if int(m[1]) != len(rounds) + 1:
                raise ValueError(f"Numeração de rodadas divergente no grupo {group}")
            rounds.append(0)
            played_in_round.clear()
            date = None
        elif (m := DATE.fullmatch(line)) is not None:
            date = m[1]
        elif (m := GAME.fullmatch(line)) is not None:
            home, away = m[1].strip(), m[4].strip()
            if (not date or not rounds or (home, away) in pairs or home == away
                    or home not in rows or away not in rows or {home, away} & played_in_round):
                raise ValueError(f"Partida duplicada, fora de escopo ou sem data no grupo {group}")
            pairs.add((home, away))
            played_in_round.update((home, away))
            rounds[-1] += 1
            games.append({"home": home, "away": away, "round": len(rounds), "source_date": date,
                          "source_fixture": line})
        elif re.search(r"(?:\bawd\b|\bW\.?O\.?(?!\w))", line, re.I) and not line.startswith("["):
            raise ValueError(f"Ocorrência administrativa não reconhecida no grupo {group}")
    expected_pairs = {(h, a) for h in rows for a in rows if h != a}
    counts = Counter(club for game in games for club in (game["home"], game["away"]))
    if rounds != [3] * 10 or pairs != expected_pairs or dict(counts) != rows:
        raise ValueError(f"Partidas numéricas não conciliam com a tabela do grupo {group}")
    return rows, games


def review_lines(lines, catalog):
    start = lines.index("PARTICIPANTS", lines.index(HEADING))
    phase = lines.index("First Phase", start + 1)
    end = lines.index("Second Phase", phase + 1)
    roster = lines[start + 1:phase]
    if len(roster) != len(CLUBS):
        raise ValueError("Quantidade de clubes no roster divergente")
    for raw, (literal, _, _, cid) in zip(roster, CLUBS, strict=True):
        if raw != literal or (cid is not None and cid not in catalog):
            raise ValueError("Identidade literal do roster divergente")
    starts = [i for i, line in enumerate(lines[phase + 1:end], phase + 1) if line.startswith("Group ")]
    if [lines[i] for i in starts] != [f"Group {g}" for g in GROUPS] or starts[0] != phase + 1:
        raise ValueError("Grupos fora do escopo da primeira fase")
    by_club, groups = {}, {}
    for group, low, high in zip(GROUPS, starts, starts[1:] + [end], strict=True):
        rows, games = _read_group(lines[low + 1:high], group)
        if rows.keys() & by_club.keys():
            raise ValueError("Clube em mais de um grupo da primeira fase")
        groups[group] = {"participants": len(rows), "numeric_fixtures": len(games), "rounds": 10}
        for club, games_count in rows.items():
            witness = next(x for x in games if club in (x["home"], x["away"]))
            by_club[club] = (group, games_count, witness)
    if by_club.keys() != {entry[2] for entry in CLUBS}:
        raise ValueError("Tabelas e roster não conciliam")
    participants = [
        {"match_name": name, "source_roster": raw, "source_uf": uf, "source_group": by_club[name][0],
         "source_table_games": by_club[name][1], "numeric_fixtures": by_club[name][1],
         "played_witness": by_club[name][2], "club_id": cid,
         "status": "candidate_requires_review", "approved": False}
        for raw, uf, name, cid in CLUBS
    ]
    return {"participants": participants, "candidate_count": len(participants),
            "mapped_count": sum(row["club_id"] is not None for row in participants),
            "numeric_fixtures": sum(group["numeric_fixtures"] for group in groups.values()),
            "groups": groups, "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [x for x in inventory["evidence"] if x["year"] == YEAR and x["evidence_id"] == EVIDENCE_ID]
    expected = {"edition_id": EDITION_ID, "source_id": EVIDENCE_ID, "file": ARCHIVE,
                "archive_member": ARCHIVE_MEMBER, "sha256": ARCHIVE_SHA}
    if len(entries) != 1 or any(entries[0].get(k) != v for k, v in expected.items()):
        raise ValueError("Inventário oficial de pesquisa de 1994 divergente")
    validate_evidence_inventory({"schema_version": inventory["schema_version"], "evidence": entries}, root)
    with ZipFile(root / ARCHIVE) as z:
        raw = z.read(ARCHIVE_MEMBER)
    if sha256(raw).hexdigest() != ARCHIVE_SHA:
        raise ValueError("SHA-256 do membro arquivado divergente")
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    return {"schema_version": 1, "year": YEAR, "edition_id": EDITION_ID, "source_heading": HEADING,
            "evidence_id": EVIDENCE_ID, "source_url": entries[0]["source_url"], "archived_sha256": ARCHIVE_SHA,
            **review_lines(_archive_lines(raw), {row["id"] for row in catalog["clubs"]})}


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
