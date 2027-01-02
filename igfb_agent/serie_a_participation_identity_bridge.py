"""Scoped identity evidence from independently corroborated A→B transitions.

This is a technical rehearsal bridge only. It neither modifies historical
identity proposals nor grants participation eligibility or approval.
"""
from .serie_a_descent_2003_2006_acceptance import load_accepted_a_b_2003_2006
from .serie_a_descent_2007_acceptance import load_accepted_a_b_2007
from .serie_a_descent_2008_2009_acceptance import load_accepted_a_b_2008_2009
from .serie_a_descent_2010_2012_acceptance import load_accepted_a_b_2010_2012
from .serie_a_descent_2014_2017_acceptance import load_accepted_a_b_2014_2017

EXPECTED = {
    (2005, "paysandu"): ("Paysandu", 21),
    (2005, "brasiliense"): ("Brasiliense", 22),
    (2006, "santa_cruz"): ("Santa Cruz", 20),
    (2007, "america_rn"): ("América-RN", 20),
    (2008, "figueirense"): ("Figueirense", 17),
    (2008, "ipatinga"): ("Ipatinga", 20),
    (2009, "santo_andre"): ("Santo André", 18),
    (2009, "nautico"): ("Náutico", 19),
    (2010, "gremio_barueri"): ("Grêmio Prudente", 20),
    (2012, "figueirense"): ("Figueirense", 20),
    (2015, "joinville"): ("Joinville", 20),
    (2016, "figueirense"): ("Figueirense", 18),
    (2016, "santa_cruz"): ("Santa Cruz", 19),
}
LOADERS = (load_accepted_a_b_2003_2006, load_accepted_a_b_2007,
           load_accepted_a_b_2008_2009, load_accepted_a_b_2010_2012,
           load_accepted_a_b_2014_2017)


def reconcile_identity_bridge(candidates, tables, accepted):
    proposed = {}
    for row in candidates:
        if row["status"] == "proposed_identity_candidate":
            key = row["year"], row["club_id_candidate"]
            if key in proposed or row["approved"] is not False:
                raise ValueError("Proposta de identidade repetida ou aprovada")
            proposed[key] = row
    if len(proposed) != 28:
        raise ValueError("Retrato documental das 28 propostas diverge")
    by_key = {}
    for result in accepted:
        key = result.year, result.club
        if (key in by_key or result.approved is not True
                or result.competition != "relegation_a_b" or result.outcome != "relegated"
                or result.edition_id != f"relegation_a_b:{result.year}"
                or result.evidence_id != f"serie-a-descenso-original-{result.year}"):
            raise ValueError("Aceite de descenso inválido ou repetido")
        by_key[key] = result
    if set(proposed) & set(by_key) != set(EXPECTED):
        raise ValueError("Interseção de identidades diferente do recorte auditado")
    proof = {}
    for key, (name, pos) in EXPECTED.items():
        year, cid = key
        candidate, source, result = proposed[key], tables[year], by_key[key]
        matches = [r for r in source["rows"] if r["position"] == pos]
        if (candidate["source_club"], candidate["position"]) != (name, pos) or (
                source["source_kind"] != "archived_rsssf" or source["approved"] is not False
                or source["edition_id"] != f"brasileirao:{year}"
                or source["evidence_id"] != f"rsssf-a-{year}"
                or source["digest_scope"] != "archived_original_bytes"
                or len(matches) != 1 or matches[0]["source_club"] != name
                or candidate["source_evidence_id"] != source["evidence_id"]):
            raise ValueError("Origem ou identidade da ponte diverge")
        proof[key] = {"year": year, "club_id": cid, "source_club": name,
                      "position": pos, "source_evidence_id": source["evidence_id"],
                      "source_sha256": source["sha256"],
                      "corroborating_edition_id": result.edition_id,
                      "corroborating_evidence_id": result.evidence_id,
                      "identity_scope": "same_year_and_club_only",
                      "participation_approved": False}
    return proof


def build_identity_bridge(root, candidates, tables):
    return reconcile_identity_bridge(candidates, tables,
                                     [r for loader in LOADERS for r in loader(root)])
