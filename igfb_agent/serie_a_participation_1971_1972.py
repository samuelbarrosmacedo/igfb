"""Confronta participantes e jogos inaugurais de 1971/1972, sem homologar."""
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory
from .serie_a_standings_review import ARCHIVE, ROOT, _Text

EXPECTED = {1971: 20, 1972: 26}
ROSTER_ITEM = re.compile(r"([^()]+?)\s+\(([^()]+)\)")
GAME = re.compile(r"^(.+?)\s+(\d+)\s*-\s*(\d+)\s+(.+)$")
DATE = re.compile(r"^\[([A-Z][a-z]{2} \d{1,2})\]$")

# Correspondência por nome integral e UF no roster, sem nomes aproximados.
# Nulo significa que o piloto não afirma uma identidade canônica para a entidade.
ALIASES = {
    ("ABC FC", "RN"): ("ABC", None),
    ("América FC", "MG"): ("América-MG", None),
    ("América FC", "GB"): ("América-GB", None),
    ("C Atlético Mineiro", "MG"): ("Atlético-MG", "atletico_mg"),
    ("EC Bahia", "BA"): ("Bahia", "bahia"),
    ("Botafogo FR", "GB"): ("Botafogo", "botafogo"),
    ("Ceará SC", "CE"): ("Ceará", "ceara"),
    ("SC Corinthians Paulista", "SP"): ("Corinthians", "corinthians"),
    ("Coritiba FC", "PR"): ("Coritiba", "coritiba"),
    ("Clube de Regatas Brasil", "AL"): ("CRB", None),
    ("Cruzeiro EC", "MG"): ("Cruzeiro", "cruzeiro"),
    ("CR Flamengo", "GB"): ("Flamengo", "flamengo"),
    ("Fluminense FC", "GB"): ("Fluminense", "fluminense"),
    ("Grêmio FBPA", "RS"): ("Grêmio", "gremio"),
    ("SC Internacional", "RS"): ("Internacional", "internacional"),
    ("Nacional FC", "AM"): ("Nacional", None),
    ("C Náutico Capibaribe", "PE"): ("Náutico", None),
    ("SE Palmeiras", "SP"): ("Palmeiras", "palmeiras"),
    ("A Portuguesa de Desportos", "SP"): ("Portuguesa", "portuguesa"),
    ("Clube do Remo", "PA"): ("Remo", None),
    ("Santa Cruz FC", "PE"): ("Santa Cruz", None),
    ("Santos FC", "SP"): ("Santos", "santos"),
    ("São Paulo FC", "SP"): ("São Paulo", "sao_paulo"),
    ("CS Sergipe", "SE"): ("Sergipe", None),
    ("Sport Clube do Recife", "PE"): ("Sport", "sport"),
    ("CR Vasco da Gama", "GB"): ("Vasco da Gama", "vasco"),
    ("EC Vitória", "BA"): ("Vitória", "vitoria"),
}
INSTITUTIONAL_TOTALS = {
    "publisher": "SE Palmeiras",
    "source_url": "https://palmeiras.com.br/noticias/40-anos-da-temporada-perfeita-de-1972-segunda-academia-2/",
    "checked_on": "2026-12-05",
    "coverage": "total_de_participantes",
}


def _archive_lines(raw):
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    parser = _Text()
    parser.feed(text)
    parser.close()
    return [line.strip() for line in "".join(parser.parts).splitlines() if line.strip()]


def _roster(lines, year):
    first_phase = lines.index("First Phase")
    start = lines.index("Participants") + 1
    if start >= first_phase:
        raise ValueError("Bloco Participants fora da posição esperada")
    roster = {}
    for line in lines[start:first_phase]:
        items = list(ROSTER_ITEM.finditer(line))
        if len(items) != 2 or items[0].start() or items[0].end() != items[1].start() or items[1].end() != len(line):
            raise ValueError("Linha do roster sem duas colunas reconhecíveis")
        for item in items:
            source_name, source_location = (value.strip() for value in item.groups())
            uf = re.search(r"(?:^|-)([A-Z]{2})$", source_location)
            if uf is None or (source_name, uf[1]) not in ALIASES:
                raise ValueError(f"Nome/UF sem correspondência exata no roster: {source_name}")
            name, club_id = ALIASES[(source_name, uf[1])]
            if name in roster:
                raise ValueError(f"Duplicidade no roster de {year}: {name}")
            roster[name] = {"source_name": source_name, "source_location": source_location,
                            "source_uf": uf[1], "match_name": name, "club_id": club_id}
    if len(roster) != EXPECTED[year]:
        raise ValueError("Total de participantes divergente")
    return roster, first_phase


def _opening_games(lines, year, first_phase, roster):
    heading = "[Aug 7]" if year == 1971 else "Round 1"
    finish = "[Aug 11]" if year == 1971 else "Round 2"
    if lines[first_phase + 1] != heading:
        raise ValueError("Bloco inicial fora da posição esperada")
    block = lines[first_phase + 1:lines.index(finish, first_phase + 2)]
    seen, games = set(), []
    date_label = None
    for line in block:
        if date := DATE.fullmatch(line):
            date_label = date[1]
            continue
        if line == heading or line.startswith("[") and line.endswith("]"):
            continue
        game = GAME.fullmatch(line)
        if game is None or not date_label:
            raise ValueError("Entrada não reconhecida no bloco inicial")
        home, home_goals, away_goals, away = game.groups()
        if home == away or any(name not in roster or name in seen for name in (home, away)):
            raise ValueError("Equipe desconhecida ou repetida nos jogos iniciais")
        seen.update((home, away))
        games.append({"date_label": date_label, "home": home, "away": away,
                      "home_goals": int(home_goals), "away_goals": int(away_goals)})
    if len(games) != EXPECTED[year] // 2 or seen != roster.keys():
        raise ValueError("Jogos iniciais não cobrem o roster sem duplicidade")
    return games


def build_review(*, root=ROOT, inventory_path=None):
    root = Path(root)
    inventory_path = Path(inventory_path) if inventory_path is not None else root / "config/evidence_inventory.json"
    inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
    entries = [entry for entry in inventory["evidence"] if entry["year"] in EXPECTED
               and entry["evidence_id"] == f"rsssf-a-{entry['year']}"]
    if len(entries) != len(EXPECTED) or {entry["year"] for entry in entries} != EXPECTED.keys():
        raise ValueError("Inventário sem os dois originais requeridos")
    if any(entry["file"] != ARCHIVE or entry["source_id"] != entry["evidence_id"] for entry in entries):
        raise ValueError("Referência arquivística fora do recorte piloto")
    validate_evidence_inventory({"schema_version": inventory["schema_version"], "evidence": entries}, root)
    clubs = {club["id"] for club in json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]}
    editions = []
    with ZipFile(root / ARCHIVE) as archive:
        for entry in sorted(entries, key=lambda item: item["year"]):
            year = entry["year"]
            raw = archive.read(entry["archive_member"])
            if sha256(raw).hexdigest() != entry["sha256"]:
                raise ValueError("Bytes de entrada divergentes do inventário")
            lines = _archive_lines(raw)
            roster, phase = _roster(lines, year)
            games = _opening_games(lines, year, phase, roster)
            known = [row["club_id"] for row in roster.values() if row["club_id"] is not None]
            if len(set(known)) != len(known) or not set(known) <= clubs:
                raise ValueError("ID de clube inválido ou repetido")
            editions.append({
                "year": year, "edition_id": entry["edition_id"], "evidence_id": entry["evidence_id"],
                "source_url": entry["source_url"], "archived_sha256": entry["sha256"],
                "participant_count": len(roster), "mapped_count": len(known),
                "opening_game_count": len(games), "opening_games": games,
                "participants": [{**row, "status": "candidate_requires_review", "approved": False}
                                 for row in roster.values()],
            })
    return {"schema_version": 1, "scope": "brasileirao_serie_a_participacoes_piloto_1971_1972",
            "institutional_totals": INSTITUTIONAL_TOTALS, "editions": editions,
            "participation_candidates": sum(row["participant_count"] for row in editions),
            "approved_results": 0, "ranking_authorized": False}


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
