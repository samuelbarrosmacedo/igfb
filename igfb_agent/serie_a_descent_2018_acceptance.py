"""Aceite do fato A→B de 2018; não decide posição, pontos ou sanção."""
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .serie_a_descent_pilot import TABLE_A, build_descent_pilot
from .serie_a_standings_review import ARCHIVE, ROOT, build_review

RECEIPT = "docs/evidence/serie-a-descensos-2018-recibo.json"
EDITION = Edition("relegation_a_b:2018", "relegation_a_b", 2018, "CBF", "BR")
ARCHIVE_ID = "serie-a-descenso-original-2018"
CLUBS = {
    "sport": ("Sport/PE", "Sport", "PE"),
    "america_mg": ("América/MG", "America Fc", "MG"),
    "vitoria": ("Vitória/BA", "Vitória", "BA"),
    "parana": ("Paraná/PR", "Paraná", "PR"),
}


def reconcile(rec, source, candidate, catalog):
    rule = rec["rule"]
    registry = candidate["regulation"]
    if (rec["status"] != "observed_not_accepted" or source["approved"] is not False
            or source["source_kind"] != "archived_rsssf" or source["year"] != 2018
            or candidate["year"] != 2018 or candidate["serie_a_cbf_table_url"] != TABLE_A.format(2018)
            or (rule["article"], rule["page"], rule["destination_edition"], rule["url"])
            != (7, 7, 2019, registry["document_url"])
            or registry["article"] != 7 or registry["primary_text_verified"] is not True
            or rec["destination_edition"] != 2019 or candidate["next_serie_b_year"] != 2019
            or rec["administrative_scope"] != "no inference of final STJD ruling or causality"):
        raise ValueError("Recibo não sustenta apenas a transição normativa e observada")
    if (not all(re.fullmatch(r"[0-9a-f]{64}", h) for h in (rec["cbf_a_capture_hash"], rule["sha256_original"]))
            or rec["archive_a_sha256"] != source["sha256"]):
        raise ValueError("Procedência do regulamento ou das classificações divergente")
    archive = source["rows"][-4:]
    partial = ("source_club", "position", "points", "played")
    if (rec["classification_rsssf"] != [{key:r[key] for key in partial} for r in archive]
            or [r["position"] for r in archive] != [17,18,19,20]
            or [r[1] for r in rec["classification_cbf"]] != [17,18,19,20]
            or any(r[4] != 38 for r in rec["classification_cbf"])):
        raise ValueError("As duas fontes devem sustentar os quatro últimos em seus próprios termos")
    cbf = {r[0]:tuple(r[1:]) for r in rec["classification_cbf"]}
    events = {r["club_id_candidate"]:r for r in candidate["rows"]}
    presence = {r["club_id_candidate"]:r for r in rec["destination_evidence"]}
    if (set(cbf) != set(events) or set(cbf) != set(presence) or set(cbf) != set(CLUBS)
            or len(presence) != len(rec["destination_evidence"])):
        raise ValueError("Os mesmos quatro clubes devem constar nas duas fontes e no destino")
    for cid, (source_name, official_name, uf) in CLUBS.items():
        row, ev, dst = next(r for r in archive if r["source_club"]==source_name), events[cid], presence[cid]
        pos, label, pts, games, *stats = cbf[cid]
        if (catalog.get(cid) != uf or label != official_name or ev["approved"] is not False
                or (row["position"], row["points"], pos, pts) != (
                    ev["serie_a_position"], ev["serie_a_points"], ev["serie_a_cbf_observed_position"], ev["serie_a_cbf_observed_points"])
                or stats != [row[k] for k in ("wins","draws","losses","goals_for","goals_against")]):
            raise ValueError("A identidade não concilia as classificações de origem")
        if (dst["appearances_url"] != ev["next_serie_b_participation_evidence_url"]
                or "/serie-b/2019/" not in dst["appearances_url"]
                or ev["next_serie_b_participation_source_kind"] != "cbf_match_or_club_record"
                or dst["final_position"] is not None or ev["next_serie_b_observed_position"] is not None):
            raise ValueError("Prova do destino atesta presença, não colocação final")
    if (cbf["sport"][0], cbf["sport"][2], events["sport"]["serie_a_position"], events["sport"]["serie_a_points"]) != (18,39,17,42):
        raise ValueError("Não normalizar ou omitir a divergência original do Sport")
    return tuple(CLUBS)


def load_accepted_a_b_2018(root=ROOT):
    root = Path(root)
    raw = (root / RECEIPT).read_bytes()
    if sha256(raw).hexdigest() != RECEIPT_DIGEST:
        raise ValueError("Bytes do recibo A→B de 2018 divergentes")
    rec = json.loads(raw)
    source = next(t for t in build_review(root)["tables"] if t["year"]==2018)
    candidate = next(t for t in build_descent_pilot(root)["editions"] if t["year"]==2018)
    catalogue = {c["id"]:c["state"] for c in json.loads((root/"config/observatory.json").read_text())["clubs"]}
    ids = reconcile(rec, source, candidate, catalogue)
    evidence = Evidence(ARCHIVE_ID, source["source_url"], source["sha256"], "historical_archive")
    rationale = "Apenas transição A→B comprovada nas fontes. Pontos, ordem e juízo de sanção não são homologados por este lote."
    ds = [Decision(f"serie-a-descenso-2018-{cid}-v1", EDITION.edition_id, cid, "relegated", ARCHIVE_ID,
                   "igfb:validacao-documental-v1","2026-12-12T17:00:00Z", rationale) for cid in ids]
    with ZipFile(root / ARCHIVE) as archive, TemporaryDirectory(prefix="igfb-descenso-2018-") as tmp:
        originals = [name for name in archive.namelist() if sha256(archive.read(name)).hexdigest() == source["sha256"]]
        if len(originals) != 1:
            raise ValueError("Original licenciado ausente ou ambíguo")
        (Path(tmp) / f"{ARCHIVE_ID}.bin").write_bytes(archive.read(originals[0]))
        return materialize_approved(ds, [EDITION], [evidence], archive_root=tmp)

RECEIPT_DIGEST = "6b0e5913c0c19a6c1db23d06c65c5dea69f9520f9aba8dd9d5ec6539868feb5f"
