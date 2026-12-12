"""Documentary replay of historical Libertadores semifinal groups, never scored."""
import hashlib
import re
from collections import Counter
from html import unescape
from pathlib import Path

from .candidates import ROOT
from .libertadores_1981_1990_final_review import build_review as build_final_review

ARCHIVE = "docs/evidence/rsssf-libertadores-grupos-semifinais-1987.bin"
RSSSF = "https://www.rsssf.org/sacups/copa87.html"
SHA256 = "c0bf087290d188e48e1799e1d8a0d5b43051cc3a6a517933ff7ed79924f863f3"
SOURCES = (
    "https://arpa.udp.cl/uploads/r/cenfoto-udp/d/7/6/d76c6d8ed00c05b063cbdfb4f1eac5256583da2e458493ccea701a2d5f2d923f/LN_1987_09_24_flat.pdf#page=21",
    "https://1891.uy/campeonatos/11/1987/partidos?order=A&search=",
)
CLUBS = {
    "América": ("CO", "América de Cali"), "Cobreloa": ("CL", "Cobreloa"),
    "Barcelona": ("EC", "Barcelona SC"), "Peñarol": ("UY", "Peñarol"),
    "River Plate": ("AR", "River Plate"), "Independiente": ("AR", "Independiente"),
}
# Standings, retained independently of the match computation; each row is
# (played, wins, draws, losses, goals for, goals against, points).
TABLES = (
    {"América": (4, 2, 2, 0, 9, 3, 6), "Cobreloa": (4, 2, 2, 0, 8, 3, 6),
     "Barcelona": (4, 0, 0, 4, 0, 11, 0)},
    {"Peñarol": (4, 2, 1, 1, 7, 3, 5), "River Plate": (4, 1, 2, 1, 1, 2, 4),
     "Independiente": (4, 1, 1, 2, 4, 7, 3)},
)
MATCH = r"^\s*\d{1,2} [A-Za-z]{3}: (.+?) - (.+?)\s+(\d+)-(\d+)\s*$"


def _identity(club):
    country, name = CLUBS[club]
    return {"country": country, "name": name}


def _replay(block, expected, tiebreak):
    games, seen, tally = [], set(), {c: Counter() for c in expected}
    for a, b, s, t in re.findall(MATCH, block, flags=re.MULTILINE):
        if a not in tally or b not in tally or a == b or (a, b) in seen:
            raise ValueError("Partida duplicada ou clube fora do grupo")
        seen.add((a, b))
        s, t = int(s), int(t)
        for club, own, opp in ((a, s, t), (b, t, s)):
            k = tally[club]
            k["played"] += 1
            k["gf"] += own
            k["ga"] += opp
            k["wins" if own > opp else "draws" if own == opp else "losses"] += 1
            k["points"] += 2 if own > opp else 1 if own == opp else 0
        games.append({"home": _identity(a), "away": _identity(b), "score": [s, t]})
    if seen != {(a, b) for a in expected for b in expected if a != b}:
        raise ValueError("Grupo incompleto: seis confrontos de turno e returno")
    keys = ("played", "wins", "draws", "losses", "gf", "ga", "points")
    if any(tuple(tally[c][k] for k in keys) != row for c, row in expected.items()):
        raise ValueError("Os jogos não reproduzem a tabela histórica")
    # Only use standings criteria substantiated for these specific groups.
    order = sorted(tally, key=lambda c: (tally[c]["points"], tally[c]["gf"] - tally[c]["ga"]),
                   reverse=True)
    a, b = (tally[c] for c in order[:2])
    by_diff = a["points"] == b["points"] and a["gf"] - a["ga"] > b["gf"] - b["ga"]
    by_points = a["points"] > b["points"]
    if not ((tiebreak == "goal_difference" and by_diff) or (tiebreak == "points" and by_points)):
        raise ValueError("Classificado não confirmado pela evidência do grupo")
    return {"qualifier": _identity(order[0]), "qualification": tiebreak,
            "matches": games, "standings": [{"club": _identity(c), **dict(zip(keys, expected[c]))}
                                            for c in order]}


def validate_1987(raw, finalists):
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Original RSSSF diferente do documento conferido")
    raw_text = unescape(re.sub(r"<[^>]+>", "", raw.decode("latin1")))
    body = raw_text.split("\nSemi-Finals\n", 1)[1].split("\nFinal ", 1)[0]
    blocks = re.split(r"^Group [12]\s*$", body, flags=re.MULTILINE)
    if len(blocks) != 3:
        raise ValueError("Esperados dois grupos semifinais")
    groups = []
    for i, (block, expected, criterion, source) in enumerate(
            zip(blocks[1:], TABLES, ("goal_difference", "points"), SOURCES, strict=True), 1):
        groups.append({"group": i, "source_url": source, **_replay(block, expected, criterion)})
    if {tuple(sorted(c.items())) for c in finalists} != {
            tuple(sorted(g["qualifier"].items())) for g in groups}:
        raise ValueError("Os classificados divergem da final documental de 1987")
    return {"scope": "libertadores_semifinal_groups_documentary_only",
            "editions": [{"year": 1987, "edition_id": "libertadores:1987", "groups": groups,
                          "source_url": RSSSF, "source_sha256": SHA256,
                          "source_credit": "Pablo Ciullini e Karel Stokkermans / RSSSF"}],
            "groups_documented": 2, "groups_expected": 34,
            "matches_documented": sum(len(g["matches"]) for g in groups),
            "approved_results": 0, "ranking_authorized": False}


def build_semifinal_group_review(root=ROOT):
    root = Path(root)
    final, = [e["final"] for e in build_final_review(root=root)["editions"] if e["year"] == 1987]
    return validate_1987((root / ARCHIVE).read_bytes(), [final["champion"], final["runner_up"]])
