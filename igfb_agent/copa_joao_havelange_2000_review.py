"""Prova documental isolada: Módulo Azul e oitavas da Copa João Havelange."""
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

YEAR = 2000
EDITION_ID = "brasileirao:2000"
EVIDENCE_ID = "rsssf-a-2000"
MEMBER = "br2000.bin"
SHA = "787d3c867dd0f4901523c93558f32994fcdf049300796cf62d0824167088fa5b"
HEADING = "Brazil 2000 Championship - Copa João Havelange"
# Literal roster order (two columns) and edition-specific table/fixture aliases.
CLUBS = (
    ("América FC (Belo Horizonte-MG)", "América-MG", "América-MG", None),
    ("Guarani FC (Campinas-SP)", "Guarani", "Guarani", "guarani"),
    ("C Atlético Mineiro (Belo Horizonte-MG)", "Atlético-MG", "Atlético-MG", "atletico_mg"),
    ("SC Internacional (Porto Alegre-RS)", "Internacional-RS", "Internacional", "internacional"),
    ("C Atlético Paranaense (Curitiba-PR)", "Atlético-PR", "Atlético-PR", "athletico_pr"),
    ("EC Juventude (Caxias do Sul-RS)", "Juventude", "Juventude", "juventude"),
    ("EC Bahia (Salvador-BA)", "Bahia", "Bahia", "bahia"),
    ("SE Palmeiras (São Paulo-SP)", "Palmeiras", "Palmeiras", "palmeiras"),
    ("Botafogo FR (Rio de Janeiro-RJ)", "Botafogo-RJ", "Botafogo-RJ", "botafogo"),
    ("AA Ponte Preta (Campinas-SP)", "Ponte Preta", "Ponte Preta", None),
    ("SC Corinthians Paulista (São Paulo-SP)", "Corinthians", "Corinthians", "corinthians"),
    ("A Portuguesa de Desportos (São Paulo-SP)", "Portuguesa (SP)", "Portuguesa", "portuguesa"),
    ("Coritiba FC (Curitiba-PR)", "Coritiba", "Coritiba", "coritiba"),
    ("Santa Cruz FC (Recife-PE)", "Santa Cruz", "Santa Cruz", None),
    ("Cruzeiro EC (Belo Horizonte-MG)", "Cruzeiro", "Cruzeiro", "cruzeiro"),
    ("Santos FC (SP)", "Santos", "Santos", "santos"),
    ("CR Flamengo (Rio de Janeiro-RJ)", "Flamengo-RJ", "Flamengo", "flamengo"),
    ("São Paulo FC (SP)", "São Paulo", "São Paulo", "sao_paulo"),
    ("Fluminense FC (Rio de Janeiro-RJ)", "Fluminense", "Fluminense", "fluminense"),
    ("Sport Club Recife (PE)", "Sport", "Sport", "sport"),
    ("SE Gama (Brasília-DF)", "Gama", "Gama", None),
    ("CR Vasco da Gama (Rio de Janeiro-RJ)", "Vasco da Gama", "Vasco da Gama", "vasco"),
    ("Goiás EC (Goiânia-GO)", "Goiás", "Goiás", None),
    ("EC Vitória (Salvador-BA)", "Vitória", "Vitória", "vitoria"),
    ("Grêmio FBPA (Porto Alegre-RS)", "Grêmio", "Grêmio", "gremio"),
)
TABLE = re.compile(r"^(\d+)\.(.+?)\s+(\d+)\s+\d+\s+\d+\s+\d+\s+\d+-\d+\s+\d+\s+\[[12]\*?\](\s+Qualified)?$")
PAIR = re.compile(r"^(.+?)\s+(\d+)-(\d+)\s+(\d+)-(\d+)\s+(.+)$")
DATES = re.compile(r"^\[([A-Z][a-z]{2} \d{1,2}) and (?:(?P<month>[A-Z][a-z]{2}) )?(\d{1,2})\]$")
LOWER = {
    "Paraná": ("amarelo", None, "Paraná             1-1   3-1  São Caetano"),
    "São Caetano": ("amarelo", "sao_caetano", "Paraná             1-1   3-1  São Caetano"),
    "Remo": ("amarelo", None, "Remo               3-2   1-1  Paysandu"),
    "Malutrom": ("verde_branco", None, "Uberlândia         1-1   2-3  Malutrom"),
}
DUELS = (
    ("Paraná", "Goiás", [1, 1], [3, 0]),
    ("Internacional-RS", "Atlético-PR", [0, 0], [2, 1]),
    ("Remo", "Sport", [1, 2], [0, 1]),
    ("Malutrom", "Cruzeiro", [0, 3], [1, 1]),
    ("São Caetano", "Fluminense", [3, 3], [1, 0]),
    ("Grêmio", "Ponte Preta", [1, 0], [1, 2]),
    ("Bahia", "Vasco da Gama", [3, 3], [2, 3]),
    ("Palmeiras", "São Paulo", [1, 1], [2, 1]),
)


def _table(fragment):
    rows, qualified = {}, set()
    for line in fragment:
        if line.startswith("---"):
            continue
        m = TABLE.fullmatch(line)
        if not m or int(m[1]) != len(rows) + 1 or m[2].strip() in rows:
            raise ValueError("Tabela Azul divergente")
        name = m[2].strip()
        rows[name] = int(m[3])
        if m[4]:
            qualified.add(name)
    if set(rows) != {c[1] for c in CLUBS} or set(rows.values()) != {24} or len(qualified) != 12:
        raise ValueError("Cobertura da tabela Azul divergente")
    return rows, qualified


def review_lines(lines, catalog_ids):
    heading = lines.index(HEADING)
    blue = lines.index("Blue Module", heading + 2)
    yellow = lines.index("Yellow Module", blue + 1)
    green = lines.index("Green Module", yellow + 1)
    white = lines.index("White Module", green + 1)
    mixed = lines.index("Green and White Module Playoffs", white + 1)
    eighth = lines.index("Championship Eighthfinals", mixed + 1)
    quarter = lines.index("Quarterfinals", eighth + 1)
    first_table = lines.index("Table", blue + 1, yellow)
    second_table = lines.index("Table", first_table + 1, yellow)
    roster = [s for line in lines[blue + 2:first_table] for s in re.split(r"\s{2,}", line)]
    if lines[heading + 1] != HEADING or lines[blue + 1] != "Participants (25)" or roster != [c[0] for c in CLUBS]:
        raise ValueError("Roster Azul não concilia com identidades literais")
    dates = [ix for ix in range(first_table + 1, second_table) if DATE.fullmatch(lines[ix])]
    opening = [s for s in lines[first_table + 1:dates[0]] if not s.startswith("[")]
    closing = [s for s in lines[second_table + 1:yellow] if not s.startswith("[")]
    if opening != closing:
        raise ValueError("As duas tabelas do Azul divergem")
    table, qualified = _table(opening)
    by_fixture = {c[2]: c for c in CLUBS}
    pairs, games, date = set(), [], None
    for raw in lines[dates[0]:second_table]:
        if (m := DATE.fullmatch(raw)):
            date = m[1]
        elif raw.startswith("[") and raw.endswith("]"):
            if re.search(r"\b(?:awd|awarded|abandoned|forfeit|annulled)\b", raw, re.I):
                raise ValueError("Ocorrência de resultado não ordinário no Azul")
        else:
            m = GAME.fullmatch(raw)
            if not m or not date:
                raise ValueError("Linha de partida Azul sem interpretação")
            home, away = m[1].strip(), m[4].strip()
            pair = frozenset((home, away))
            if home not in by_fixture or away not in by_fixture or home == away or pair in pairs:
                raise ValueError("Par Azul duplicado ou fora do módulo")
            pairs.add(pair)
            games.append({"home": home, "away": away, "source_date": date, "source_fixture": raw})
    if pairs != {frozenset(p) for p in combinations(by_fixture, 2)} or len(games) != 300:
        raise ValueError("Os 300 pares do Azul não foram atestados")
    counts = Counter(name for g in games for name in (g["home"], g["away"]))
    blue_candidates = []
    for raw, table_name, fixture_name, cid in CLUBS:
        if counts[fixture_name] != table[table_name] or cid is not None and cid not in catalog_ids:
            raise ValueError("Contagem ou identidade canônica do Azul divergente")
        blue_candidates.append({
            "source_roster": raw, "source_table_name": table_name, "match_name": fixture_name,
            "club_id": cid, "numeric_fixtures": counts[fixture_name],
            "played_witness": next(g for g in games if fixture_name in (g["home"], g["away"])),
            "role": "blue_phase_documentary_participant", "approved": False,
        })

    if lines[eighth + 1] != "Away goal rule applied":
        raise ValueError("Cabeçalho das oitavas divergente")
    matchups, eighth_candidates, date_pair = [], [], None
    count_origins = Counter()
    for raw in lines[eighth + 2:quarter]:
        if (m := DATES.fullmatch(raw)):
            date_pair = [m[1], f"{m['month'] or m[1].split()[0]} {m[3]}"]
        elif (m := PAIR.fullmatch(raw)) and not raw.startswith("["):
            if date_pair is None:
                raise ValueError("Oitavas sem datas na fonte")
            left, right = m[1].strip(), m[6].strip()
            a, b = [int(m[2]), int(m[3])], [int(m[4]), int(m[5])]
            matchups.append({"source_fixture": raw, "left": left, "right": right, "source_dates": date_pair,
                             "goals_left_right": [a, b]})
            for name in (left, right):
                origins = {c[1]: c[3] for c in CLUBS}
                if name in qualified:
                    origin, cid, witness = "azul", origins[name], None
                elif name in LOWER:
                    origin, cid, witness = LOWER[name]
                    fragment = lines[yellow + 1:green] if origin == "amarelo" else lines[mixed + 1:eighth]
                    if fragment.count(witness) != 1:
                        raise ValueError("Prova positiva do módulo de origem ausente")
                else:
                    raise ValueError("Clube das oitavas sem módulo confirmado")
                if cid is not None and cid not in catalog_ids:
                    raise ValueError("Identidade canônica das oitavas ausente")
                count_origins[origin] += 1
                eighth_candidates.append({"match_name": name, "club_id": cid, "module_origin": origin,
                                          "module_source_fixture": witness, "played_witness": raw,
                                          "role": "overall_round_of_16_documentary_participant",
                                          "approved": False})
    got = tuple((m["left"], m["right"], *m["goals_left_right"]) for m in matchups)
    if (got != DUELS or len({r["match_name"] for r in eighth_candidates}) != 16
            or dict(count_origins) != {"azul": 12, "amarelo": 3, "verde_branco": 1}):
        raise ValueError("Oitavas ou distribuição modular divergente")
    return {
        "format": "copa_joao_havelange_modular", "blue_phase_candidates": blue_candidates,
        "blue_phase_numeric_fixtures": len(games),
        "overall_round_of_16_candidates": eighth_candidates, "overall_round_of_16_ties": matchups,
        "overall_round_of_16_origins": dict(count_origins),
        "ordinary_participation_rollup_authorized": False, "approved_results": 0, "ranking_authorized": False,
    }


def build_review(*, root=ROOT):
    root = Path(root)
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    entries = [x for x in inventory["evidence"] if x["year"] == YEAR and x["evidence_id"] == EVIDENCE_ID]
    expected = {"edition_id": EDITION_ID, "source_id": EVIDENCE_ID, "file": ARCHIVE,
                "archive_member": MEMBER, "sha256": SHA}
    if len(entries) != 1 or any(entries[0].get(k) != v for k, v in expected.items()):
        raise ValueError("Inventário da Copa João Havelange divergente")
    validate_evidence_inventory({"schema_version": inventory["schema_version"], "evidence": entries}, root)
    with ZipFile(root / ARCHIVE) as archive:
        raw = archive.read(MEMBER)
    if sha256(raw).hexdigest() != SHA:
        raise ValueError("SHA-256 do membro arquivado divergente")
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    return {"schema_version": 1, "year": YEAR, "edition_id": EDITION_ID, "source_heading": HEADING,
            "evidence_id": EVIDENCE_ID, "source_url": entries[0]["source_url"], "archived_sha256": SHA,
            **review_lines(_archive_lines(raw), {row["id"] for row in catalog["clubs"]})}


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
