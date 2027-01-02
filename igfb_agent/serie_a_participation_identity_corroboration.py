"""Second, occurrence-scoped bridge; no scoring or identity-policy mutation."""
import json
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlparse
import re

RECEIPT = "docs/evidence/serie-a-presencas-15-identidades-recibo.json"
DIGEST = "30c9fa54b2c09e8954d120c64c86e9d5ee98f72ada4fea7de66c571fe2ceebdb"
CBF_IDS = {
    (2007, "figueirense"): "20040", (2011, "figueirense"): "20040",
    (2014, "figueirense"): "20040", (2015, "figueirense"): "53853",
    (2007, "nautico"): "20023", (2008, "nautico"): "20023",
    (2012, "nautico"): "20023", (2013, "nautico"): "20023",
}
EXPECTED_SOURCES = {
    (2003, "figueirense"): ("fig_history", "cbf_2003"),
    (2004, "figueirense"): ("fig_history",), (2005, "figueirense"): ("fig_history",),
    (2006, "figueirense"): ("fig_history", "spfc_2004"),
    (2003, "paysandu"): ("cbf_2003",), (2004, "paysandu"): ("spfc_2004",),
    (2009, "gremio_barueri"): ("fpf_2009",),
    **{(y, c): (f"cbf_{y}_{c}",) for y, c in CBF_IDS},
}


def reconcile_corroboration(root, candidates, tables, first_bridge, receipt):
    root = Path(root)
    if (receipt["scope"] != "rehearsal_identity_corroboration_not_approval"
            or receipt["source_digest_scope"] != "observed_html_bytes_not_archived"
            or receipt["approved_results"] != 0 or receipt["ranking_authorized"] is not False):
        raise ValueError("Escopo de recibo de identidade indevido")
    proposals = {(r["year"], r["club_id_candidate"]): r for r in candidates
                 if r["status"] == "proposed_identity_candidate" and r["approved"] is False}
    remain = set(proposals) - set(first_bridge)
    if len(proposals) != 28 or set(first_bridge) - set(proposals) or remain != set(EXPECTED_SOURCES):
        raise ValueError("Propostas residuais não coincidem")
    source_ids = {x for values in EXPECTED_SOURCES.values() for x in values}
    if set(receipt["sources"]) != source_ids:
        raise ValueError("Fontes complementares divergentes")
    for source in receipt["sources"].values():
        if (urlparse(source["url"]).scheme != "https"
                or not re.fullmatch("[0-9a-f]{64}", source["observed_html_sha256"])
                or source["publisher"] not in {"CBF", "FPF", "Figueirense FC", "São Paulo FC"}
                or not source["fact"]):
            raise ValueError("Fonte observada inválida")
    proof = {}
    for row in receipt["rows"]:
        key = row["year"], row["club_id"]
        if key in proof or key not in remain or row["participation_approved"] is not False:
            raise ValueError("Ocorrência complementar não prevista ou repetida")
        y,c = key
        candidate, table = proposals[key], tables[y]
        if (row["source_club"], row["position"], row["archive_evidence_id"]) != (
                candidate["source_club"], candidate["position"], candidate["source_evidence_id"]):
            raise ValueError("Nome, posição ou arquivo divergente")
        matched=[r for r in table["rows"] if r["position"] == row["position"]]
        if (len(matched)!=1 or matched[0]["source_club"]!=row["source_club"]
                or table["sha256"]!=row["archive_sha256"]
                or table["source_kind"]!="archived_rsssf"
                or table["digest_scope"]!="archived_original_bytes"
                or table["approved"] is not False or table["edition_id"]!=f"brasileirao:{y}"):
            raise ValueError("Classificação original não conciliada")
        # The pre-existing ledger is an independently observed schedule/roster,
        # not an approval. Hash covers its stored bytes, not the web page.
        ledger_name=row["ledger"]
        if Path(ledger_name).name!=ledger_name:
            raise ValueError("Arquivo documental inválido")
        raw=(root/"docs/evidence"/ledger_name).read_bytes()
        if sha256(raw).hexdigest()!=row["ledger_sha256"]:
            raise ValueError("Recibo de presença alterado")
        ledger=json.loads(raw)
        ed=ledger[f"{y}_serie_a_presence"]
        matches=[r for r in ed["club_editions"] if r["club_id"]==c]
        if (ledger["approved_results"]!=0 or ledger["ranking_authorized"] is not False
                or ledger["index_eligibility_decided"] is not False
                or ed["sha256"]!=table["sha256"] or ed["edition_id"]!=table["edition_id"]
                or ed["evidence_id"]!=row["archive_evidence_id"]
                or len(matches)!=1 or matches[0]!=row["ledger_club"]
                or matches[0]["played_in_archived_table"]!=matched[0]["played"]
                or row["ledger_source_key"] not in ledger["sources"]):
            raise ValueError("Presença de origem não conciliada")
        if tuple(row["source_ids"])!=EXPECTED_SOURCES[key]:
            raise ValueError("Fonte de identidade de outra ocorrência")
        if key in CBF_IDS:
            s=receipt["sources"][row["source_ids"][0]]
            code=CBF_IDS[key]
            if (s["publisher"]!="CBF" or s["cbf_id"]!=code
                    or s["team_link"]!=f"/futebol-brasileiro/times/campeonato-brasileiro/serie-a/{y}/{code}"):
                raise ValueError("ID externo CBF divergente")
        proof[key]={"year":y,"club_id":c,"source_club":row["source_club"],"position":row["position"],
                    "source_evidence_id":row["archive_evidence_id"],"source_sha256":row["archive_sha256"],
                    "ledger":ledger_name,"corroborating_sources":[receipt["sources"][i]["url"] for i in row["source_ids"]],
                    "identity_scope":"same_year_and_club_only","participation_approved":False}
    if set(proof)!=remain:
        raise ValueError("Ponte de identidades incompleta")
    return proof


def build_corroboration(root, candidates, tables, first_bridge):
    root=Path(root)
    raw=(root/RECEIPT).read_bytes()
    if sha256(raw).hexdigest()!=DIGEST:
        raise ValueError("Recibo complementar alterado")
    return reconcile_corroboration(root,candidates,tables,first_bridge,json.loads(raw))
