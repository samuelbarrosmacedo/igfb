"""Compare supplied CBF HTML captures with the versioned 2019/2021 transcriptions."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import json
import re

from .serie_a_standings_review import CBF_FINAL_ROWS, CBF_FINAL_URL, _institutional_rows

FIELDS = ("posição", "clube", "PTS", "J", "V", "E", "D", "GP", "GC")
CAPTURE_SCOPE = "current_publisher_html_not_contemporaneous"
_NUM = re.compile(r"[0-9]+\Z")


class _Tables(HTMLParser):
    """Collect table cells, retaining strong fields and excluding heading tooltips."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables = []
        self.table = self.row = self.cell = self.strong = None
        self.spans = 0

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            if self.table is not None:
                raise ValueError("Tabela HTML aninhada")
            self.table = []
        elif tag == "tr" and self.table is not None:
            self.row = []
        elif tag in {"th", "td"} and self.row is not None:
            self.cell = {"tag": tag, "text": [], "strong": []}
            self.spans = 0
        elif self.cell is not None:
            if tag == "strong":
                self.strong = []
            elif tag == "span":
                self.spans += 1

    def handle_endtag(self, tag):
        if tag == "strong" and self.strong is not None:
            self.cell["strong"].append("".join(self.strong))
            self.strong = None
        elif tag == "span" and self.cell is not None and self.spans:
            self.spans -= 1
        elif tag in {"th", "td"} and self.cell is not None:
            self.row.append(self.cell)
            self.cell = self.strong = None
        elif tag == "tr" and self.row is not None:
            self.table.append(self.row)
            self.row = None
        elif tag == "table" and self.table is not None:
            self.tables.append(self.table)
            self.table = None

    def handle_data(self, data):
        if self.cell is not None:
            if self.strong is not None:
                self.strong.append(data)
            if not (self.cell["tag"] == "th" and self.spans):
                self.cell["text"].append(data)


def extract_table_rows(raw):
    """Extract CBF classification facts without assuming division or format."""
    parser = _Tables()
    parser.feed(raw.decode("utf-8"))
    parser.close()

    def text(cell):
        return " ".join("".join(cell["text"]).split())

    tables = [t for t in parser.tables if t and t[0] and t[0][0]["tag"] == "th"
              and text(t[0][0]) == "Classificação"]
    if len(tables) != 1:
        raise ValueError("Tabela de classificação ausente ou ambígua")
    header, *rows = tables[0]
    if [text(c) for c in header[:8]] != ["Classificação", *FIELDS[2:]]:
        raise ValueError("Colunas da classificação não reconhecidas")
    values = []
    for cells in rows:
        if len(cells) < 8 or any(c["tag"] != "td" for c in cells[:8]) or len(cells[0]["strong"]) != 2:
            raise ValueError("Linha da classificação não reconhecida")
        pos, club = (" ".join(v.split()) for v in cells[0]["strong"])
        nums = [text(c) for c in cells[1:8]]
        if any(not _NUM.fullmatch(v) for v in [pos, *nums]):
            raise ValueError("Classificação contém posição ou estatística não inteira")
        values.append((int(pos), club, *(int(v) for v in nums)))
    return tuple(values)


def extract_rows(raw, year):
    rows = extract_table_rows(raw)
    _institutional_rows(year, rows)
    return rows


def audit_capture(year, raw):
    expected = CBF_FINAL_ROWS[year]
    rows = extract_rows(raw, year)
    for wanted, found in zip(expected, rows, strict=True):
        if wanted != found:
            fields = ", ".join(field for field, a, b in zip(FIELDS, wanted, found, strict=True) if a != b)
            raise ValueError(f"CBF {year}, posição {wanted[0]}: divergência em {fields}")
    canonical = (json.dumps(rows, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
    return {"year": year, "source_url": CBF_FINAL_URL.format(year), "rows_matched": len(rows),
            "compared_fields": FIELDS, "capture_sha256": sha256(raw).hexdigest(),
            "capture_scope": CAPTURE_SCOPE, "normalized_rows_sha256": sha256(canonical).hexdigest(),
            "approved": False, "ranking_authorized": False}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("year", type=int, choices=sorted(CBF_FINAL_ROWS))
    parser.add_argument("capture", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit_capture(args.year, args.capture.read_bytes()), ensure_ascii=False, indent=2))
