"""Aceite documental dos quatro descensos; não altera a exportação pública."""
from hashlib import sha256
import json
from pathlib import Path
import re

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence

ROOT = Path(__file__).resolve().parents[1]
AID = "rsssf-serie-b-2018-original"
EID = "relegation_b_c:2018"
RECEIPT_SHA = "8bf078267b958e4e48ccd863df7cf67cc90383c6d78b1244959b02e1dca3e474"
ARCHIVE_URL = "https://rsssf.org/tablesb/braz2018.html"
CLUBS = (
    ("Paysandu", "Paysandu", "paysandu", "PA", 20017),
    ("Sampaio Corrêa", "Sampaio Corrêa", "sampaio_correa_ma", "MA", 20056),
    ("Juventude", "Juventude", "juventude", "RS", 20027),
    ("Boa Esporte", "Boa", "boa_esporte", "MG", 21926),
)


def reconcile(receipt, raw, catalogue):
    rows, sources = receipt["rows"], receipt["sources"]
    rule, archive = sources["regulation"], sources["archive"]
    if (receipt["origin_year"], receipt["destination_year"], receipt["scope"]) != (
            2018, 2019, "evidencia_documental_sem_pontos"):
        raise ValueError("Escopo das edições B 2018/C 2019 divergente")
    if (set(sources) != {"regulation", "archive", "origin", "destination"}
            or (rule["article"], rule["pdf_page"]) != (5, 6)
            or rule["url"] != "https://www.srgoool.com.br/downloads.php?id_anexo=1283"
            or sources["origin"]["url"] != "https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-b/2018"
            or sources["destination"]["url"] != "https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-c/2019/1277"
            or any(not re.fullmatch(r"[0-9a-f]{64}", x["sha256"]) for x in sources.values())
            or archive["url"] != ARCHIVE_URL or sha256(raw).hexdigest() != archive["sha256"]):
        raise ValueError("Fontes ou hash não coincidem com a prova B 2018/C 2019")
    table = raw.decode("latin-1")
    if "Author: RSSSF Brazil" not in table or "You are free to copy" not in table:
        raise ValueError("Atribuição original da RSSSF não localizada")
    if len(rows) != 4 or [r["position"] for r in rows] != list(range(17, 21)):
        raise ValueError("O lote precisa das posições 17 a 20, sem duplicar")
    accepted = []
    for row, (label, cbf, club_id, uf, reg) in zip(rows, CLUBS, strict=True):
        if (row["archive_label"], row["cbf_label"], row["club_id"], row["uf"],
                row["origin_registry"], row["destination_registry"], row["destination_games"]) != (
                label, cbf, club_id, uf, reg, reg, 18) or catalogue.get(club_id) != uf:
            raise ValueError("Identidade ou presença na Série C diverge")
        matches = re.findall(rf"^{row['position']}\.{re.escape(label)}\s+(38)\s+(\d+)\s+(\d+)\s+(\d+)\s+"
                             r"(\d+)-(\d+)\s+(\d+)\s+(?:\[P\]\s+)?Relegated", table, re.M)
        if len(matches) != 1 or list(map(int, matches[0])) != row["origin_values"]:
            raise ValueError("Os sete campos da classificação não coincidem")
        j, v, e, d, gf, ga, points = row["origin_values"]
        if v + e + d != j or 3 * v + e != points:
            raise ValueError("Campanha inconsistente")
        accepted.append(club_id)
    return tuple(accepted)


def load_accepted_b_c_2018(root=ROOT):
    root = Path(root)
    docs = root / "docs/evidence"
    receipt = (docs / "serie-b-descensos-2018-recibo.json").read_bytes()
    if sha256(receipt).hexdigest() != RECEIPT_SHA:
        raise ValueError("Recibo B 2018/C 2019 alterado")
    data = json.loads(receipt)
    clubs = {c["id"]: c["state"] for c in json.loads((root / "config/observatory.json").read_text())["clubs"]}
    ids = reconcile(data, (docs / f"{AID}.bin").read_bytes(), clubs)
    evidence = Evidence(AID, ARCHIVE_URL, data["sources"]["archive"]["sha256"], "historical_archive")
    decisions = [Decision(f"serie-b-descenso-2018-{club_id}-v1", EID, club_id, "relegated", AID,
                          "igfb:validacao-documental-v1", "2026-12-12T20:30:00Z",
                          "Art. 5, quatro últimas colocações conferidas e presença na Série C de 2019.")
                 for club_id in ids]
    return tuple(materialize_approved(decisions, [Edition(EID, "relegation_b_c", 2018, "CBF", "BR")],
                                      [evidence], archive_root=docs))
