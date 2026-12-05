"""Extrai tabelas completas de pontos corridos do acervo, sem homologar."""
import argparse
import json
from hashlib import sha256
import re
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from pathlib import Path
from zipfile import ZipFile

from .evidence_inventory import validate_evidence_inventory

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = "docs/evidence/rsssf-serie-a-1971-2025.zip"
FIRST, LAST = 2003, 2025
ROW = re.compile(
    r"^\s*(\d{1,2})\.\s*(\S.*?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)"
    r"\s+(\d+)\s*-\s*(\d+)\s+(-?\d+)(?:\s+(.*))?$"
)
DIVIDER = re.compile(r"^[\s\-=_]+$")
DESCENT = re.compile(r"\b(?:relegated|rebaixad[oa]s?)\b", re.I)


class _Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

    def handle_starttag(self, tag, attrs):
        if tag in {"br", "pre", "p", "tr", "hr"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in {"pre", "p", "tr"}:
            self.parts.append("\n")


@dataclass(frozen=True)
class Standing:
    position: int
    source_club: str
    played: int
    wins: int
    draws: int
    losses: int
    goals_for: int
    goals_against: int
    points: int
    relegation_label: bool


def expected_clubs(year):
    if type(year) is not int or not FIRST <= year <= LAST:
        raise ValueError("Fora do recorte de pontos corridos")
    return 24 if year <= 2004 else 22 if year == 2005 else 20


def _expected_games(year, club, count):
    # 2016: Atlético-MG e Chapecoense encerraram a edição com 37 jogos.
    if year == 2016 and club in {"Atlético/MG", "Chapecoense"}:
        return 37
    return 2 * (count - 1)


class _Cells(HTMLParser):
    """Preserva as células da tabela HTML de 2018, sem depender do layout."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows = []
        self.row = None
        self.cell = None

    def _finish_cell(self):
        if self.cell is not None and self.row is not None:
            self.row.append(" ".join("".join(self.cell).split()))
        self.cell = None

    def _finish_row(self):
        self._finish_cell()
        if self.row is not None and any(self.row):
            self.rows.append(self.row)
        self.row = None

    def handle_starttag(self, tag, attrs):
        # O original usa tags td/tr sem fechamento, permitido pelo HTML.
        if tag == "tr":
            self._finish_row()
            self.row = []
        elif tag in {"td", "th"} and self.row is not None:
            self._finish_cell()
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in {"td", "th"}:
            self._finish_cell()
        elif tag in {"tr", "table"}:
            self._finish_row()

    def close(self):
        super().close()
        self._finish_row()


def _structured_2018(text):
    parser = _Cells()
    parser.feed(text)
    parser.close()
    tables = set()
    for index, header in enumerate(parser.rows):
        if header[:9] != ["Pos", "Team", "PTS", "M", "W", "D", "L", "GF", "GA"]:
            continue
        rows = []
        for cells in parser.rows[index + 1:index + 21]:
            if len(cells) < 9 or not cells[1]:
                break
            try:
                rank, points, games, wins, draws, losses, gf, ga = map(
                    int, [cells[0], *cells[2:9]])
            except ValueError:
                break
            if rank != len(rows) + 1 or games != 38 or games != wins + draws + losses:
                break
            rows.append(Standing(rank, cells[1], games, wins, draws, losses,
                                 gf, ga, points, False))
        if len(rows) == 20 and len({r.source_club.casefold() for r in rows}) == 20:
            tables.add(tuple(rows))
    if len(tables) != 1:
        raise ValueError("Tabela HTML de 2018 ausente ou ambígua")
    return next(iter(tables))



# Correções pontuais da vista documental; o ZIP original é mantido intacto.
# Cada reparo só é permitido se o placar de todos os jogos do clube confirma
# todos os números da linha corrigida, incluindo os que não mudam.
ARCHIVE_ROWS_TO_RECONCILE = {
    (2004, "Figueirense"): ((45, 17, 12, 17, 57, 59, 63), (46, 17, 12, 17, 57, 59, 63)),
    (2010, "Goiás"): ((38, 8, 9, 23, 41, 68, 33), (38, 8, 9, 21, 41, 68, 33)),
}
ARCHIVE_CORRECTION_NOTES = {
    2004: "Figueirense: J 45→46, recontado no próprio acervo e corroborado pelo clube.",
    2010: "Goiás: D 23→21, recontado nos 38 placares do próprio acervo.",
}
FIGUEIRENSE_SOURCE = "https://figueirense.com.br/dorival-junior-do-figueirense-a-selecao/"
MATCH_LINE = re.compile(r"^\s*(.+?)\s{2,}(\d+)\s*-\s*(\d+)\s{2,}(.+?)(?:\s{2,}\[.*\])?\s*$")


def _reconciled_row(year, club, stats, lines, count):
    rule = ARCHIVE_ROWS_TO_RECONCILE.get((year, club))
    if not rule or stats != rule[0]:
        return stats
    fixtures = set()
    opponents = {}
    for line in lines:
        match = MATCH_LINE.fullmatch(line)
        if not match:
            continue
        home, h, a, away = match.groups()
        home, away = home.strip(), away.strip()
        if club not in (home, away) or home == away:
            continue
        is_home = club == home
        opponent = away if is_home else home
        key = (opponent, is_home)
        if key in opponents:
            return stats
        opponents[key] = None
        gf, ga = (int(h), int(a)) if is_home else (int(a), int(h))
        fixtures.add((opponent, is_home, gf, ga))
    distinct = {x[0] for x in fixtures}
    if len(distinct) != count - 1 or len(fixtures) != 2 * len(distinct):
        return stats
    w = sum(gf > ga for _, _, gf, ga in fixtures)
    d = sum(gf == ga for _, _, gf, ga in fixtures)
    l = len(fixtures) - w - d
    gf = sum(row[2] for row in fixtures)
    ga = sum(row[3] for row in fixtures)
    recomputed = (len(fixtures), w, d, l, gf, ga, stats[-1])
    return recomputed if recomputed == rule[1] else stats


def parse_table(raw, year):
    """Só aceita uma tabela integral inequívoca com todos os jogos disputados.

    A exceção documentada de 2016 é explícita. Repetições idênticas são
    deduplicadas. Uma linha aritmeticamente inválida
    invalida aquele bloco; não corrige números nem infere descensos por posição.
    """
    count = expected_clubs(year)
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    if year == 2018:
        return _structured_2018(text)
    parser = _Text()
    parser.feed(text)
    parser.close()
    tables = set()
    current = []
    lines = "".join(parser.parts).splitlines()
    for line in lines:
        match = ROW.fullmatch(line)
        if match is None:
            if line.strip() and not DIVIDER.fullmatch(line):
                current = []
            continue
        rank, club, games, wins, draws, losses, gf, ga, points, tail = match.groups()
        rank, games, wins, draws, losses, gf, ga, points = map(
            int, (rank, games, wins, draws, losses, gf, ga, points)
        )
        if rank == 1:
            current = []
        club = " ".join(club.split())
        games, wins, draws, losses, gf, ga, points = _reconciled_row(
            year, club, (games, wins, draws, losses, gf, ga, points), lines, count)
        if (rank != len(current) + 1 or games != _expected_games(year, club, count)
                or games != wins + draws + losses):
            current = []
            continue
        current.append(Standing(rank, club, games, wins, draws,
                                losses, gf, ga, points, bool(DESCENT.search(tail or ""))))
        if rank == count:
            if len({row.source_club.casefold() for row in current}) == count:
                tables.add(tuple(current))
            current = []
    if len(tables) != 1:
        raise ValueError("Tabela integral ausente ou ambígua")
    return next(iter(tables))



# Transcrição factual da classificação final publicada pela CBF, rodada 38.
# Colunas: posição, clube conforme a fonte, pontos, jogos, V, E, D, GP, GC.
# Não representa cópia de HTML nem se confunde com o acervo RSSSF.
CBF_FINAL_URL = "https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/{}"
CBF_FINAL_ROWS = {
    2019: (
        (1, "Flamengo", 90, 38, 28, 6, 4, 86, 37),
        (2, "Santos", 74, 38, 22, 8, 8, 60, 33),
        (3, "Palmeiras", 74, 38, 21, 11, 6, 61, 32),
        (4, "Grêmio", 65, 38, 19, 8, 11, 64, 39),
        (5, "Athletico Paranaense", 64, 38, 18, 10, 10, 51, 32),
        (6, "São Paulo", 63, 38, 17, 12, 9, 39, 30),
        (7, "Internacional", 57, 38, 16, 9, 13, 44, 38),
        (8, "Corinthians", 56, 38, 14, 14, 10, 42, 34),
        (9, "Fortaleza", 53, 38, 15, 8, 15, 50, 49),
        (10, "Goiás", 52, 38, 15, 7, 16, 46, 64),
        (11, "Bahia", 49, 38, 12, 13, 13, 44, 43),
        (12, "Vasco da Gama", 49, 38, 12, 13, 13, 39, 45),
        (13, "Atlético", 48, 38, 13, 9, 16, 44, 49),
        (14, "Fluminense", 46, 38, 12, 10, 16, 38, 46),
        (15, "Botafogo", 43, 38, 13, 4, 21, 31, 45),
        (16, "Ceará", 39, 38, 10, 9, 19, 36, 41),
        (17, "Cruzeiro", 36, 38, 7, 15, 16, 27, 46),
        (18, "Csa", 32, 38, 8, 8, 22, 24, 58),
        (19, "Chapecoense", 32, 38, 7, 11, 20, 31, 52),
        (20, "Avaí", 20, 38, 3, 11, 24, 18, 62),
    ),
    2021: (
        (1, "Atlético Mineiro", 84, 38, 26, 6, 6, 67, 34),
        (2, "Flamengo", 71, 38, 21, 8, 9, 69, 36),
        (3, "Palmeiras", 66, 38, 20, 6, 12, 58, 43),
        (4, "Fortaleza", 58, 38, 17, 7, 14, 44, 45),
        (5, "Corinthians", 57, 38, 15, 12, 11, 40, 36),
        (6, "Red Bull Bragantino", 56, 38, 14, 14, 10, 55, 46),
        (7, "Fluminense", 54, 38, 15, 9, 14, 38, 38),
        (8, "America", 53, 38, 13, 14, 11, 41, 37),
        (9, "Atlético", 53, 38, 13, 14, 11, 33, 36),
        (10, "Santos", 50, 38, 12, 14, 12, 35, 40),
        (11, "Ceará", 50, 38, 11, 17, 10, 39, 38),
        (12, "Internacional", 48, 38, 12, 12, 14, 44, 42),
        (13, "São Paulo", 48, 38, 11, 15, 12, 31, 39),
        (14, "Athletico Paranaense", 47, 38, 13, 8, 17, 41, 45),
        (15, "Cuiabá", 47, 38, 10, 17, 11, 34, 37),
        (16, "Juventude", 46, 38, 11, 13, 14, 36, 44),
        (17, "Grêmio", 43, 38, 12, 7, 19, 44, 51),
        (18, "Bahia", 43, 38, 11, 10, 17, 42, 51),
        (19, "Sport", 38, 38, 9, 11, 18, 24, 37),
        (20, "Chapecoense", 15, 38, 1, 12, 25, 27, 67),
    ),
}


def _institutional_rows(year, values):
    count = expected_clubs(year)
    if len(values) != count:
        raise ValueError(f"Classificação CBF parcial em {year}")
    rows = []
    clubs = set()
    for rank, (position, club, points, games, wins, draws, losses, gf, ga) in enumerate(values, 1):
        numbers = (position, points, games, wins, draws, losses, gf, ga)
        if (any(type(value) is not int or value < 0 for value in numbers)
                or position != rank or not isinstance(club, str) or not club.strip()
                or club != " ".join(club.split()) or club.casefold() in clubs
                or games != _expected_games(year, club, count)
                or games != wins + draws + losses):
            raise ValueError(f"Classificação CBF inválida em {year}: posição {rank}")
        clubs.add(club.casefold())
        rows.append(Standing(rank, club, games, wins, draws, losses, gf, ga, points, False))
    return rows


def build_review(root=ROOT, *, include_cbf=True):
    root = Path(root)
    inventory = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    validate_evidence_inventory(inventory, root)
    indexed = {e["evidence_id"]: e for e in inventory["evidence"]}
    tables, gaps = [], []
    with ZipFile(root / ARCHIVE) as bundle:
        for year in range(FIRST, LAST + 1):
            eid = f"rsssf-a-{year}"
            entry = indexed[eid]
            if (entry["file"] != ARCHIVE or entry["archive_member"] != f"br{year}.bin"
                    or entry["edition_id"] != f"brasileirao:{year}"):
                raise ValueError("Vínculo entre edição e original inválido")
            source = {
                "source_kind": "archived_rsssf", "evidence_id": eid,
                "sha256": entry["sha256"], "digest_scope": "archived_original_bytes",
                "source_url": entry["source_url"],
            }
            extra_notes = [ARCHIVE_CORRECTION_NOTES[year]] if year in ARCHIVE_CORRECTION_NOTES else []
            if year == 2004:
                source["corroborating_url"] = FIGUEIRENSE_SOURCE
            try:
                rows = parse_table(bundle.read(entry["archive_member"]), year)
            except ValueError as exc:
                if not include_cbf or year not in CBF_FINAL_ROWS:
                    reason = str(exc)
                    if year == 2004:
                        reason += "; Figueirense: J=45 no original, mas V+E+D=46"
                    gaps.append({"year": year, "reason": reason, "evidence_id": eid})
                    continue
                values = CBF_FINAL_ROWS[year]
                rows = _institutional_rows(year, values)
                payload = json.dumps(values, ensure_ascii=False, separators=(",", ":")).encode()
                source = {
                    "source_kind": "cbf_normalized_final_table",
                    "evidence_id": f"cbf-a-final-{year}",
                    "sha256": sha256(payload).hexdigest(),
                    "digest_scope": "normalized_transcription_not_publisher_bytes",
                    "source_url": CBF_FINAL_URL.format(year),
                    "archive_gap_evidence_id": eid,
                }
                extra_notes.append("CBF: resultado final da rodada 38, transcrito em 05/12/2026. RSSSF arquivado tem fases parciais.")
            if year in ARCHIVE_CORRECTION_NOTES and source["source_kind"] == "archived_rsssf":
                source["normalization"] = "archived_fixture_recount_for_single_field"
            tables.append({
                "year": year, "edition_id": entry["edition_id"], **source,
                "status": "candidate_requires_review",
                "approved": False,
                "rows": [asdict(row) for row in rows],
                "review_notes": [
                    *extra_notes,
                    "Identidades preservadas como na fonte: resolver aliases antes de homologar.",
                    "Relegation_label registra apenas texto explícito; false não significa permanência.",
                    "Conferir penalidades administrativas, classificação e descenso em fontes complementares.",
                    *(["2016: Atlético/MG e Chapecoense têm 37 jogos; os demais, 38."] if year == 2016 else []),
                ],
            })
    return {
        "schema_version": 1,
        "scope": "brasileirao_serie_a_pontos_corridos_2003_2025",
        "tables": tables, "gaps": gaps,
        "seasons_with_complete_tables": len(tables),
        "total_seasons": LAST - FIRST + 1,
        "participation_candidates": sum(len(t["rows"]) for t in tables),
        "top_four_candidates": 4 * len(tables),
        "explicit_relegation_labels": sum(r["relegation_label"] for t in tables for r in t["rows"]),
        "approved_results": 0,
        "ranking_authorized": False,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    report = build_review()
    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
        print(json.dumps({k: v for k, v in report.items() if k != "tables"},
                         ensure_ascii=False))
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
