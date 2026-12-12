"""Décimos e nonos da primeira fase da C 2018, sem pontuação."""
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence

ROOT = Path(__file__).resolve().parents[1]
AID = "rsssf-serie-c-2018-original"
EID = "relegation_c_d:2018"
RECEIPT_SHA = "8ecfbaad53f2aca24af1bd1cf080c288f7c0c0e6ca1a82d8b6c17190d58dcefd"
ARCHIVE_URL = "https://rsssfbrasil.com/tablesae/br2018l3.htm"
CLUBS = (
    ("A", 9, "Juazeirense", "BA", "juazeirense_ba", 35212, "A9", 18, 21),
    ("A", 10, "Salgueiro", "PE", "salgueiro_pe", 21788, "A8", 19, 21),
    ("B", 9, "Tupi", "MG", "tupi_mg", 20219, "A14", 18, 21),
    ("B", 10, "Joinville", "SC", "joinville", 20076, "A17", 20, 22),
)


class Rows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows, self.row, self.cell = [], None, None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        if tag in {"td", "th"} and self.row is not None:
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in {"td", "th"} and self.cell is not None and self.row is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        if tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None


def reconcile(receipt, raw, catalogue):
    sources, rows = receipt["sources"], receipt["rows"]
    if (receipt["origin_year"], receipt["destination_year"], receipt["scope"]) != (
            2018, 2019, "evidencia_documental_sem_pontos"):
        raise ValueError("Período C 2018/D 2019 divergente")
    if (set(sources) != {"origin", "archive", "rule_c", "rule_d"}
            or any(not re.fullmatch(r"[0-9a-f]{64}", s["sha256"]) for s in sources.values())
            or (sources["rule_c"]["article"], sources["rule_c"]["pdf_page"]) != (5, 5)
            or sources["rule_c"]["url"] != "https://www.srgoool.com.br/downloads.php?id_anexo=1284"
            or sources["rule_d"]["url"] != "https://www.srgoool.com.br/downloads.php?id_anexo=1330"
            or sources["origin"]["url"] != "https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-c/2018/1222"
            or sources["archive"]["url"] != ARCHIVE_URL
            or sources["archive"]["sha256"] != sha256(raw).hexdigest()):
        raise ValueError("Fonte, regra ou hash da Série C/D divergente")
    table = raw.decode("utf-8")
    if "Author: Gerson Rodrigues Magalhães" not in table or "You are free to copy" not in table:
        raise ValueError("Atribuição ausente")
    p = Rows()
    p.feed(table)
    p.close()
    if len(rows) != 4:
        raise ValueError("Precisam existir quatro descensos na primeira fase")
    ids, played = [], []
    for row, expected in zip(rows, CLUBS, strict=True):
        fields = ("group", "position", "label", "uf", "club_id", "cbf_registry",
                  "destination_group", "roster_page", "group_page")
        if tuple(row[k] for k in fields) != expected or catalogue.get(row["club_id"]) != row["uf"]:
            raise ValueError("Identidade, posição ou grupo C/D não confere")
        group, rank, label, uf, club_id, cbf_registry, *_ = expected
        start = p.rows.index([f"Group {group}"])
        end = next(i for i, cells in enumerate(p.rows[start+1:], start+1)
                   if len(cells) == 1 and re.fullmatch(r"Group [A-Z]", cells[0]))
        lines = [c for c in p.rows[start:end] if len(c) >= 9 and c[0].isdigit()]
        if [int(c[0]) for c in lines] != list(range(1, 11)):
            raise ValueError("Primeira fase deve conter dez posições em cada grupo")
        hit = [c for c in lines if c[:2] == [str(rank), f"{label}/{uf}"]]
        if len(hit) != 1 or list(map(int, hit[0][2:9])) != row["origin_values"] or row["origin_values"][1] != 18:
            raise ValueError("Classificação da origem difere da tabela arquivada")
        url = f"https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-d/2019/{cbf_registry}?tab=historico-de-partidas"
        games = row["first_phase_match_ids"]
        if (row["destination_url"] != url or not re.fullmatch(r"[0-9a-f]{64}", row["destination_sha256"])
                or len(set(games)) != 6 or games != sorted(games)
                or any(not 813597 <= g <= 813786 for g in games)):
            raise ValueError("Presença da primeira fase da Série D não confere")
        ids.append(club_id)
        played.extend(games)
    if len(played) != 24 or len(set(played)) != len(played):
        raise ValueError("Partidas de grupos distintos não devem se repetir")
    return tuple(ids)


def load_accepted_c_d_2018(root=ROOT):
    root = Path(root)
    docs = root / "docs/evidence"
    rec = (docs / "serie-c-descensos-2018-recibo.json").read_bytes()
    if sha256(rec).hexdigest() != RECEIPT_SHA:
        raise ValueError("Recibo C 2018/D 2019 alterado")
    data = json.loads(rec)
    clubs = {c["id"]: c["state"] for c in json.loads((root / "config/observatory.json").read_text())["clubs"]}
    ids = reconcile(data, (docs / f"{AID}.bin").read_bytes(), clubs)
    evidence = Evidence(AID, ARCHIVE_URL, data["sources"]["archive"]["sha256"], "historical_archive")
    decisions = [Decision(f"serie-c-descenso-2018-{c}-v1", EID, c, "relegated", AID,
                          "igfb:validacao-documental-v1", "2026-12-12T20:30:00Z",
                          "Art. 5, dois últimos de cada grupo, com entrada na divisão seguinte conferida.")
                 for c in ids]
    return tuple(materialize_approved(decisions, [Edition(EID, "relegation_c_d", 2018, "CBF", "BR")],
                                      [evidence], archive_root=docs))
