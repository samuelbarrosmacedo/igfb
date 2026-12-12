"""Quatro descensos C→D em 2025, aceitos internamente e sem pontos públicos."""
from hashlib import sha256
import json
from pathlib import Path
import re

from .decisions import Decision, materialize_approved
from .lower_division_identity_queue import build_registry_audit
from .lower_division_descent_pilot import build_pilot
from .registry import Edition, Evidence

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_ID = "rsssf-serie-c-2025-original"
DIGEST = "0e6b56163a59974f58b980730d22b1bd4341a57f16be677110f86d5a5f7bf37b"
RECEIPT = "docs/evidence/serie-c-descensos-2025-recibo.json"
RECEIPT_DIGEST = "7f26d7310b229ac96ac4f9aae1f8c141931ad0fbb2f14f2031a450f9b5d130ab"
EDITION = Edition("relegation_c_d:2025", "relegation_c_d", 2025, "CBF", "BR")
MATCH = re.compile(r"^(1[7-9]|20)\.([^\r\n]+?)\s+(19)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*-\s*(\d+)\s+(\d+)[ \t]*\r?$", re.M)

CLUBS = {
    (17, "CSA/AL", "Csa"): ("CSA", "AL", "csa", "20045", "A10"),
    (18, "ABC/RN", "Abc Fc"): ("ABC", "RN", "abc_rn", "20042", "A8"),
    (19, "Retrô/PE", "Retrô"): ("Retrô", "PE", "retro_pe", "55531", "A9"),
    (20, "Tombense/MG", "Tombense"): ("Tombense", "MG", "tombense", "34027", "A12"),
}


def reconcile(raw, receipt, pilot, registry, catalogue):
    if (receipt["scope"] != "normalized_facts_and_current_capture_hashes_not_approval"
            or receipt["year"] != 2025 or receipt["phase"] != "primeira_fase"
            or receipt["to"] != {"serie": "D", "year": 2026}
            or receipt["rsssf"]["sha256"] != DIGEST or receipt["rsssf"]["derived_from"] != "CBF"
            or (receipt["rule"]["article"], receipt["rule"]["page"]) != (6, 5)
            or receipt["rule"]["observed_via_web_page_extraction"] is not True):
        raise ValueError("Fase, ano ou regra não correspondem ao descenso C→D")
    if any(not re.fullmatch(r"[0-9a-f]{64}", receipt[k]) for k in ("cbf_capture_sha256","destination_capture_sha256")):
        raise ValueError("Recibo exige hashes completos da CBF")
    archive = [(int(y), n, *map(int, (p,j,v,e,d,gf,ga))) for y,n,j,v,e,d,gf,ga,p in MATCH.findall(raw.decode("utf-8"))]
    if [r[0] for r in archive] != [17,18,19,20] or len(receipt["rows"]) != 4 or len(receipt["registry"]) != 4:
        raise ValueError("Esperava as quatro posições finais da primeira fase")
    decisions = []
    for r, a, id_receipt in zip(receipt["rows"], archive, receipt["registry"], strict=True):
        route = CLUBS.get((r[0], a[1], r[1]))
        if not route or r[0] != a[0] or r[2:] != list(a[2:]):
            raise ValueError("Classificação CBF e RSSSF divergem")
        club, uf, cid, cbf, group = route
        if id_receipt != {"club_id":cid,"cbf_start":cbf,"cbf_end":cbf,"destination_group":group}:
            raise ValueError("Identidade ou participação na Série D não confirmada")
        from_pilot = [x for x in pilot if x["club"] == club and x["uf"] == uf]
        from_registry = [x for x in registry if x["club"] == club and x["uf"] == uf]
        if len(from_pilot) != 1 or len(from_registry) != 1 or catalogue.get(cid) != uf:
            raise ValueError("Identidade, clube ou procedência não confirmada")
        p, x = from_pilot[0], from_registry[0]
        if (p["position"], p["points"], p["event_year"], p["phase"], p["destination"], p["destination_year"]) != (r[0],r[2],2025,"primeira fase","D",2026):
            raise ValueError("Piloto não atesta a mesma fase e classificação")
        if ((p["table"], p["regulation"], p["article"], p["page"]) != (receipt["source_url"],receipt["rule"]["source_url"],6,5)
                or (x["start"], x["end"], x["origin"], x["destination"], x["year"], x["destination_table"])
                != (cbf, cbf, "C", "D", 2025, receipt["destination_url"])):
            raise ValueError("Fichas de origem ou destino divergem")
        decisions.append(Decision(f"serie-c-descenso-2025-{cid}-v1", EDITION.edition_id, cid, "relegated",
                                  ARCHIVE_ID, "igfb:validacao-documental-v1", "2026-12-12T16:30:00Z",
                                  f"Quatro últimos da primeira fase (REC art. 6). CBF {cbf} na Série D 2026, grupo {group}."))
    return decisions


def load_accepted_c_d_2025(root=ROOT):
    root = Path(root)
    folder = root / "docs/evidence"
    original = (folder / f"{ARCHIVE_ID}.bin").read_bytes()
    receipt = (root / RECEIPT).read_bytes()
    if sha256(original).hexdigest() != DIGEST or sha256(receipt).hexdigest() != RECEIPT_DIGEST:
        raise ValueError("Bytes da evidência do descenso C→D divergentes")
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]
    decisions = reconcile(original, json.loads(receipt), [x for x in build_pilot(2025) if x["origin"]=="C"],
                          [x for x in build_registry_audit() if x["year"]==2025 and x["origin"]=="C"],
                          {x["id"]:x["state"] for x in catalog})
    source = Evidence(ARCHIVE_ID, "https://rsssfbrasil.com/tablesae/br2025l3.htm", DIGEST, "historical_archive")
    return materialize_approved(decisions, [EDITION], [source], archive_root=folder)
