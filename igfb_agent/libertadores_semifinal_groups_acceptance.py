"""Accept only Brazilian clubs eliminated in the documented semifinal groups."""
import json
from pathlib import Path
from .decisions import Decision, materialize_approved
from .libertadores_semifinal_groups import build_semifinal_group_review
from .registry import Edition, Evidence

ROOT = Path(__file__).resolve().parents[1]
YEARS = tuple(range(1971, 1988))
# year: (canonical ID, group, matches, points, goals for, goals against)
EXPECTED = {
    1971: ("palmeiras", 1, 4, 4, 6, 7),
    1972: ("sao_paulo", 2, 4, 4, 2, 3),
    1973: ("botafogo", 2, 4, 3, 8, 8),
    1975: ("cruzeiro", 2, 4, 4, 5, 6),
    1977: ("internacional", 2, 4, 3, 2, 5),
    1978: ("atletico_mg", 1, 4, 2, 3, 6),
    1979: ("guarani", 2, 4, 3, 4, 5),
    1982: ("flamengo", 1, 4, 4, 7, 4),
    1984: ("flamengo", 2, 4, 6, 9, 7),
}


def evidence_id(year):
    return f"rsssf-libertadores-grupos-semifinais-{year}"


def recognized_group_elimination(row):
    return (row.competition == "libertadores" and row.outcome == "semifinal"
            and row.year in EXPECTED and row.club == EXPECTED[row.year][0]
            and row.evidence_id == evidence_id(row.year))


def reconcile(report, catalogue):
    if (report["scope"] != "libertadores_semifinal_groups_documentary_only"
            or report["groups_documented"] != 34 or report["matches_documented"] != 203
            or report["approved_results"] != 0 or report["ranking_authorized"] is not False
            or tuple(e["year"] for e in report["editions"]) != YEARS):
        raise ValueError("Acervo de grupos semifinais incompleto")
    decisions = []
    for e in report["editions"]:
        y = e["year"]
        if e["edition_id"] != f"libertadores:{y}" or [g["group"] for g in e["groups"]] != [1, 2]:
            raise ValueError("Dois grupos de cada edição são obrigatórios")
        found = []
        for g in e["groups"]:
            members = [r["club"] for r in g["standings"]]
            if len(members) != 3 or len({tuple(sorted(m.items())) for m in members}) != 3 or g["qualifier"] not in members:
                raise ValueError("Composição ou classificado do grupo divergente")
            if not g["source_urls"]:
                raise ValueError("Corroboração externa ausente")
            for r in g["standings"]:
                club = r["club"]
                if club["country"] != "BR" or club == g["qualifier"]:
                    continue
                cid = club["club_id"]
                if cid not in catalogue:
                    raise ValueError("Identidade brasileira ausente")
                found.append((cid, g["group"], r["played"], r["points"], r["gf"], r["ga"]))
                decisions.append(Decision(f"libertadores-grupo-semifinal-{y}-{cid}-documental-v1",
                    e["edition_id"], cid, "semifinal", evidence_id(y),
                    "igfb:validacao-documental-v1", "2027-01-01T07:20:00Z",
                    "Eliminado no grupo semifinal histórico reproduzido dos originais RSSSF, "
                    "conciliado com o classificado e a final documental; sem pontuação pública. "
                    + " Corroboração: " + " ; ".join(g["source_urls"])))
        if found != ([EXPECTED[y]] if y in EXPECTED else []):
            raise ValueError(f"Eliminações brasileiras divergem do recorte conferido: {y}")
    if len(decisions) != len(EXPECTED):
        raise ValueError("Nove eliminações distintas esperadas")
    return decisions


def load_accepted_libertadores_group_eliminations(root=ROOT):
    root = Path(root)
    docs = root / "docs/evidence"
    report = build_semifinal_group_review(root)
    for e in report["editions"]:
        raw = (docs / f"{evidence_id(e['year'])}.bin").read_bytes()
        if b"free to copy" not in raw.lower():
            raise ValueError("Permissão de cópia do original não localizada")
    catalogue = {c["id"] for c in json.loads((root / "config/observatory.json").read_text())["clubs"]}
    decisions = reconcile(report, catalogue)
    editions = [Edition(e["edition_id"], "libertadores", e["year"], "CONMEBOL") for e in report["editions"]]
    evidence = [Evidence(evidence_id(e["year"]), e["source_url"], e["source_sha256"], "historical_archive") for e in report["editions"]]
    return tuple(materialize_approved(decisions, editions, evidence, archive_root=docs))
