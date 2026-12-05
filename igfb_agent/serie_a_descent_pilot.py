"""Piloto documental de descenso de 2020 a 2025; sem integrar resultado público."""
from .serie_a_identity_review import build_identity_review
from .serie_a_standings_review import ROOT, build_review

CBF = "https://www.cbf.com.br/futebol-brasileiro/"
TABLE_A = CBF + "tabelas/campeonato-brasileiro/serie-a/{}"
TABLE_B = CBF + "tabelas/campeonato-brasileiro/serie-b/{}"
REGULATIONS_MIRROR = "https://www.spfcpedia.com.br/ebooks/site/regulamento-campeonato-brasileiro-{}.pdf#page={}"
REC_2024_LANDING = CBF + "noticias/serie-a/a/campeonato-brasileiro-serie-a-2024-rec-1"
REC_2024 = REGULATIONS_MIRROR.format(2024, 7)
REC_2025 = ("https://objectstorage.sa-saopaulo-1.oraclecloud.com/n/grsa9ybqykir/b/portalcbf/o/"
            "REC%20-%20Brasileiro%20S%C3%A9rie%20A%202025.pdf#page=7")
CBF_2025_EXPLICIT = (
    CBF + "noticias/campeonato-brasileiro-serie-b/a/"
    "ceara-fortaleza-juventude-e-sport-como-estao-na-serie-b-os-quatro-times-que-cairam-da-serie-a-em-2025"
)

_REGULATIONS = {
    2020: (REGULATIONS_MIRROR.format(2020, 7), TABLE_A.format(2020) + "?documento=Regulamento"),
    2021: ("https://www.gremiopedia.com/images/e/e0/"
           "Regulamento_do_Campeonato_Brasileiro_de_Futebol_de_2021.pdf#page=6",
           TABLE_A.format(2021) + "?documento=Regulamento"),
    2022: (REGULATIONS_MIRROR.format(2022, 6), TABLE_A.format(2022) + "?documento=Regulamento"),
    2023: (REGULATIONS_MIRROR.format(2023, 6), TABLE_A.format(2023) + "?doc=Regulamento"),
    2024: (REC_2024, REC_2024_LANDING),
    2025: (REC_2025, TABLE_A.format(2025) + "?doc=Regulamento"),
}

# ID, posição A, pontos A, posição B na fase de pontos (sem inferir causalidade isoladamente).
_OBSERVATIONS = {
    2020: (
        ("vasco", 17, 41, 10), ("goias", 18, 37, 2),
        ("coritiba", 19, 31, 3), ("botafogo", 20, 27, 1),
    ),
    2021: (
        ("gremio", 17, 43, 2), ("bahia", 18, 43, 3),
        ("sport", 19, 38, 7), ("chapecoense", 20, 15, 14),
    ),
    2022: (
        ("ceara", 17, 37, 11), ("atletico_go", 18, 36, 4),
        ("avai", 19, 35, 13), ("juventude", 20, 22, 2),
    ),
    2023: (
        ("santos", 17, 43, 1), ("goias", 18, 38, 6),
        ("coritiba", 19, 30, 12), ("america_mg", 20, 24, 8),
    ),
    2024: (
        ("athletico_pr", 17, 42, 2), ("criciuma", 18, 38, 5),
        ("atletico_go", 19, 30, 11), ("cuiaba", 20, 30, 10),
    ),
    2025: (
        ("ceara", 17, 43, 16), ("fortaleza", 18, 43, 4),
        ("juventude", 19, 35, 2), ("sport", 20, 17, 9),
    ),
}


def reconcile(tables, identities):
    """Confronta candidatos existentes com transcrições, sem emitir decisão."""
    editions = []
    for year, expected in _OBSERVATIONS.items():
        selected = [t for t in tables if t["year"] == year]
        source_kind, evidence_id = (
            ("cbf_normalized_final_table", "cbf-a-final-2021") if year == 2021
            else ("archived_rsssf", f"rsssf-a-{year}")
        )
        if (len(selected) != 1 or selected[0].get("approved") is not False
                or selected[0].get("evidence_id") != evidence_id
                or selected[0].get("source_kind") != source_kind):
            raise ValueError(f"Fonte candidata inesperada em {year}")
        table = selected[0]
        rows = []
        for club, position, points, b_position in expected:
            source = [r for r in table["rows"] if r["position"] == position]
            matches = [r for r in identities if r["year"] == year and r["position"] == position]
            if (len(source) != 1 or source[0]["points"] != points or source[0]["played"] != 38
                    or len(matches) != 1 or matches[0].get("approved") is not False
                    or matches[0].get("source_evidence_id") != evidence_id
                    or matches[0].get("source_kind") != source_kind
                    or matches[0]["source_club"] != source[0]["source_club"]
                    or matches[0]["club_id_candidate"] != club):
                raise ValueError(f"Divergência documental em {year}, posição {position}")
            rows.append({
                "club_id_candidate": club,
                "serie_a_position": position,
                "serie_a_points": points,
                "next_serie_b_observed_position": b_position,
                "status": "documentary_candidate",
                "approved": False,
            })
        editions.append({
            "year": year,
            "candidate_archive_evidence_id": evidence_id if source_kind == "archived_rsssf" else None,
            "candidate_source_kind": source_kind,
            "candidate_source_evidence_id": evidence_id,
            "serie_a_cbf_table_url": TABLE_A.format(year),
            "next_serie_b_year": year + 1,
            "next_serie_b_cbf_table_url": TABLE_B.format(year + 1) + ("/2009" if year == 2025 else ""),
            "regulation": {
                "article": 8,
                "document_url": _REGULATIONS[year][0],
                "cbf_listing_url": _REGULATIONS[year][1],
            },
            "cbf_direct_descent_report_url": CBF_2025_EXPLICIT if year == 2025 else None,
            "administrative_sanctions_review": "out_of_scope_not_determined",
            "rows": rows,
        })
    return {"schema_version": 1, "editions": editions, "approved_results": 0,
            "ranking_authorized": False}


def build_descent_pilot(root=ROOT):
    return reconcile(build_review(root)["tables"], build_identity_review(root)["rows"])
