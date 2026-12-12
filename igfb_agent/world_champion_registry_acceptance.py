"""Reproduz os oito títulos mundiais internos sem pontuar ou exportar."""
from hashlib import sha256
from html import unescape
from pathlib import Path
import json
import re

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .world_champion_acceptance import ROOT, ROWS, SOURCES, load_accepted_world_titles

ARCHIVE_KEYS = {"rsssf", "r00", "r05", "r06", "r12"}
INSTITUTIONAL = {"fla", "gremio", "spfc", "winners"}
RECEIPT = "docs/evidence/recibo-mundiais-institucional-2026-12-12.json"
RECEIPT_SHA256 = "69320d5b506631b0641555af82380e5d1c42a24b875876da6d3f7d961fd375b4"
ORG = {"world_classic": "CONMEBOL/UEFA", "world_fifa_annual": "FIFA"}


def _text(raw, encoding):
    html = raw.decode(encoding)
    html = re.sub(r"<(?:script|style)\b[^>]*>.*?</(?:script|style)\s*>", " ", html, flags=re.S | re.I)
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).split())


def _match(pattern, text, edition):
    found = re.search(pattern, text, re.I)
    if found is None:
        raise ValueError(f"Trecho de fato não confirmado: {edition}")
    return sha256(found.group(0).encode("utf-8")).hexdigest()


def capture_institutional_receipt(source_dir):
    """Confere as páginas locais de novo; captura inteira não é redistribuída."""
    path = Path(source_dir)
    out = {}
    for key in sorted(INSTITUTIONAL):
        raw = (path / key).read_bytes()
        text = _text(raw, "utf-8")
        out[key] = {"url": SOURCES[key][0], "capture_sha256": sha256(raw).hexdigest(),
                    "fact_sha256": {row[0]: _match(row[7], text, row[0]) for row in ROWS if row[5] == key}}
    return {"schema_version": 1, "checked_on": "2026-12-12",
            "capture_scope": "current_publisher_html_not_contemporaneous", "institutional": out}


def _verified_receipt(root):
    raw = (root / RECEIPT).read_bytes()
    if sha256(raw).hexdigest() != RECEIPT_SHA256:
        raise ValueError("Recibo institucional fora da versão verificada")
    receipt = json.loads(raw)
    winners = receipt["institutional"]
    if (receipt["schema_version"] != 1 or receipt["capture_scope"] != "current_publisher_html_not_contemporaneous"
            or set(winners) != INSTITUTIONAL):
        raise ValueError("Escopo do recibo institucional inválido")
    for key, proof in winners.items():
        if (proof["url"] != SOURCES[key][0] or set(proof["fact_sha256"]) != {r[0] for r in ROWS if r[5] == key}
                or not all(re.fullmatch("[a-f0-9]{64}", x) for x in (proof["capture_sha256"], *proof["fact_sha256"].values()))):
            raise ValueError("Recibo institucional com fonte ou alegação divergente")
    return winners


def load_canonical_world_titles(root=ROOT):
    root = Path(root)
    archive = root / "docs/evidence"
    official = _verified_receipt(root)
    observed = {r["edition_id"]: r for r in load_accepted_world_titles(root)}
    source_text, evidence, editions, decisions = {}, {}, [], []
    for key in sorted(ARCHIVE_KEYS):
        eid = f"rsssf-world-{key}-original"
        url, digest = SOURCES[key]
        raw = (archive / f"{eid}.bin").read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError(f"Hash do original de Mundiais diverge: {key}")
        text = _text(raw, "latin-1")
        if not re.search(r"free to copy this document in whole or part provided that proper acknowledgement is given to the authors?\b", text, re.I):
            raise ValueError(f"Permissão ou atribuição ausente: {key}")
        source_text[key], evidence[key] = text, Evidence(eid, url, digest, "historical_archive")
    for eid, club, _opponent, _score, _penalties, inst, key, _ip, ap in ROWS:
        _match(ap, source_text[key], eid)
        row = observed[eid]
        editions.append(Edition(eid, row["competition"], int(eid.rsplit(":", 1)[1]), ORG[row["competition"]]))
        decisions.append(Decision(f"mundial-{eid.replace(':','-')}-documental-v1", eid, club, "champion",
                                  evidence[key].evidence_id, "igfb:validacao-documental-v1", "2026-12-12T12:30:00Z",
                                  f"Acervo e recibo institucional conciliados: {official[inst]['url']} "
                                  f"(trecho SHA-256 {official[inst]['fact_sha256'][eid]})."))
    if len(decisions) != len(observed) or len(decisions) != 8:
        raise ValueError("Lote mundial incompleto")
    return materialize_approved(decisions, editions, evidence.values(), archive_root=archive)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--institutional-dir", type=Path)
    args = parser.parse_args()
    if args.institutional_dir is not None:
        print(json.dumps(capture_institutional_receipt(args.institutional_dir), ensure_ascii=False, indent=2, sort_keys=True))
    else:
        print(json.dumps({"accepted_internal_results": len(load_canonical_world_titles()),
                          "ranking_authorized": False}))
