"""Extrai tabelas completas de pontos corridos do acervo, sem homologar."""
import argparse
import json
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
    for line in "".join(parser.parts).splitlines():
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


def build_review(root=ROOT):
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
            try:
                rows = parse_table(bundle.read(entry["archive_member"]), year)
            except ValueError as exc:
                gaps.append({"year": year, "reason": str(exc), "evidence_id": eid})
                continue
            tables.append({
                "year": year, "edition_id": entry["edition_id"],
                "evidence_id": eid, "sha256": entry["sha256"],
                "source_url": entry["source_url"],
                "status": "candidate_requires_review",
                "approved": False,
                "rows": [asdict(row) for row in rows],
                "review_notes": [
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
