"""Scoped canonical acceptance of Brazilian eliminations in knockout semifinals."""
import json
import re
import html
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from .decisions import Decision, materialize_approved
from .libertadores_semifinal_documentary import build_semifinal_review
from .libertadores_semifinal_archive import replay
from .registry import Edition, Evidence

ROOT = Path(__file__).resolve().parents[1]
YEARS = tuple(range(1988, 2026))
ARCHIVE_YEARS = YEARS[:-1]
ARCHIVE = "rsssf-libertadores-semifinais-1988-2024.zip"
RECEIPT = "libertadores-semifinais-1988-2025-recibo.json"
ARCHIVE_HASH = "7d9346a3e56fe1749a87ee0a97c9f91aa979504ba810297b4400cc7b5fdcf34c"
RECEIPT_HASH = "f20e2a16b16fb5f8628ae4cd2e243ba32b50344f57120de568a156bfa2904b31"
EXPECTED = {
    1989: ("internacional",), 1996: ("gremio",), 2000: ("corinthians",),
    2001: ("palmeiras",), 2002: ("gremio",), 2004: ("sao_paulo",),
    2007: ("santos",), 2009: ("gremio",), 2010: ("sao_paulo",),
    2012: ("santos",), 2015: ("internacional",), 2016: ("sao_paulo",),
    2018: ("gremio", "palmeiras"), 2019: ("gremio",), 2021: ("atletico_mg",),
    2022: ("palmeiras",), 2023: ("internacional", "palmeiras"),
}
FIELDS = ("winner", "eliminated", "first_leg", "return_leg", "aggregate", "penalties", "source_urls")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def evidence_id(year):
    return f"rsssf-libertadores-semifinais-{year}"


def source_url(y):
    return f"https://www.rsssf.org/sacups/copa{str(y) if y >= 2010 else str(y % 100).zfill(2)}.html"


def credit(raw):
    match = re.search(r"<b>\(c\) Copyright\s+(.*?)</b>", raw.decode("latin1"), re.I | re.S)
    require(match is not None, "Atribuição de copyright ausente")
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", match[1])).split())


def recognized_knockout_elimination(row):
    return (row.competition == "libertadores" and row.outcome == "semifinal"
            and row.club in EXPECTED.get(row.year, ()) and row.evidence_id == evidence_id(row.year))


def reconcile(receipt, report, archives, catalogue):
    require(receipt["scope"] == "brazilian_eliminations_knockout_1988_2025_only"
            and receipt["ranking_authorized"] is False and receipt["archive_sha256"] == ARCHIVE_HASH
            and receipt["documentary_ties"] == 76 and receipt["replayed_brazilian_eliminations"] == 19
            and receipt["archive_years"] == list(ARCHIVE_YEARS), "Recibo ou escopo incompatível")
    require(report["scope"] == "libertadores_semifinal_documentary_only"
            and report["ties_documented"] == 76 and report["brazilian_eliminations_documented"] == 19
            and report["approved_results"] == 0 and report["ranking_authorized"] is False
            and tuple(e["year"] for e in report["editions"]) == YEARS, "Dossiê incompatível")
    require(tuple(s["year"] for s in receipt["sources"]) == ARCHIVE_YEARS
            and set(archives) == set(ARCHIVE_YEARS) and set(receipt["eliminations"]) == set(map(str, EXPECTED)),
            "Arquivo ou eliminações incompletos")
    require(set(receipt["unavailable"]) == {"2025"}
            and receipt["unavailable"]["2025"]["brazilian_eliminations"] == 0
            and receipt["unavailable"]["2025"]["url"] == source_url(2025)
            and receipt["unavailable"]["2025"]["observed_http_status"] == 404,
            "Lacuna de 2025 não explicitada")
    rows = []
    for e in report["editions"]:
        y = e["year"]
        require(e["edition_id"] == f"libertadores:{y}" and len(e["ties"]) == 2, "Chaves incompletas")
        if y in ARCHIVE_YEARS:
            raw = archives[y]
            src = receipt["sources"][y - ARCHIVE_YEARS[0]]
            require(src["file"] == f"{evidence_id(y)}.bin"
                    and src["url"] == source_url(y) and src["sha256"] == sha256(raw).hexdigest()
                    and src["credit"] == credit(raw) and b"free to copy" in raw.lower(),
                    "Bytes, atribuição ou origem RSSSF divergentes")
            if e.get("independent_sha256"):
                require((e["independent_url"], e["independent_sha256"]) == (src["url"], src["sha256"]),
                        "Hash pinado no dossiê diverge")
        actual = [t for t in e["ties"] if isinstance(t["eliminated"], str)]
        require(tuple(t["eliminated"] for t in actual) == EXPECTED.get(y, ())
                and [{k:t[k] for k in FIELDS} for t in actual] == receipt["eliminations"].get(str(y), []),
                f"Eliminações brasileiras inesperadas em {y}")
        if y == 2025:
            require({t["winner"] for t in e["ties"]} == {"flamengo", "palmeiras"}
                    and not actual, "Não aceitar 2025 sem original independente")
            continue
        winners = [t["winner"] for t in e["ties"]]
        for t in actual:
            cid = t["eliminated"]
            require(cid in catalogue and cid not in winners and bool(t["source_urls"])
                    and source_url(y) not in t["source_urls"], "Identidade ou segunda fonte insuficiente")
            if isinstance(t["winner"], str):
                require(t["winner"] in catalogue, "Finalista brasileiro sem identidade")
            replay(raw, t)
            rows.append(Decision(f"libertadores-semifinal-{y}-{cid}-documental-v1",
                e["edition_id"], cid, "semifinal", evidence_id(y),
                "igfb:validacao-documental-v1", "2027-01-01T07:36:00Z",
                "Eliminação semifinal confirmada por ida, volta, agregado e desempate no acervo RSSSF "
                "e dossiê reconciliado com as finais; sem pontuação pública. Corroboração: "
                + " ; ".join(t["source_urls"])))
    require(len(rows) == 19 and len({(r.edition_id, r.club) for r in rows}) == 19, "Eliminações duplicadas")
    return rows


def load_accepted_libertadores_knockout_eliminations(root=ROOT):
    root = Path(root)
    docs = root / "docs/evidence"
    rb = (docs / RECEIPT).read_bytes()
    zb = (docs / ARCHIVE).read_bytes()
    require(sha256(rb).hexdigest() == RECEIPT_HASH and sha256(zb).hexdigest() == ARCHIVE_HASH,
            "Recibo ou ZIP alterado")
    rec = json.loads(rb)
    catalogue = {c["id"] for c in json.loads((root / "config/observatory.json").read_text())["clubs"]}
    with ZipFile(docs / ARCHIVE) as z, TemporaryDirectory(prefix="igfb-libertadores-semis-") as tmp:
        require(z.namelist() == [f"{evidence_id(y)}.bin" for y in ARCHIVE_YEARS], "Membros ZIP divergentes")
        raw = {y:z.read(f"{evidence_id(y)}.bin") for y in ARCHIVE_YEARS}
        decisions = reconcile(rec, build_semifinal_review(root), raw, catalogue)
        editions = [Edition(f"libertadores:{y}", "libertadores", y, "CONMEBOL") for y in YEARS]
        evidence = [Evidence(evidence_id(s["year"]), s["url"], s["sha256"], "historical_archive")
                    for s in rec["sources"]]
        for y, b in raw.items():
            (Path(tmp) / f"{evidence_id(y)}.bin").write_bytes(b)
        return tuple(materialize_approved(decisions, editions, evidence, archive_root=tmp))
