"""Valida o lote documental de finais da Copa do Brasil, fora da exportação."""
from datetime import date
import json
from pathlib import Path
from urllib.parse import urlparse

from .candidates import ROOT

COMPETITION = "copa_do_brasil"
YEARS = (1989, *range(1992, 2002), 2003, 2006, *range(2008, 2026))
PATH = ROOT / "config/copa_do_brasil_final_candidates.json"
VASCO_2011_AWAY_GOALS = "https://vasco.com.br/futebol/eder-luis-relembra-titulo-da-copa-do-brasil-e-gol-marcante-na-final-o-mais-importante-da-minha-vida/"
SPORT_2008_AWAY_GOALS = "https://sportrecife.com.br/futebol/62209/"
INTER_1992_AWAY_GOALS = "https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/internacional-o-campeao-da-copa-do-brasil-1992"
GREMIO_1997_AWAY_GOALS = "https://gremio.net/noticias/detalhes/24092/gremio-e-tetracampeao-da-copa-do-brasil-com-vitoria-historica-sobre-o-corinthians-em-pleno-morumbi"
JUVENTUDE_1999_SCORES = "https://www.juventude.com.br/blog/juventude-celebra-21-anos-da-conquista-da-copa-do-brasil"
AWAY_GOAL_CASES = {
    1992: (INTER_1992_AWAY_GOALS, ("runner_up", "champion")),
    1997: (GREMIO_1997_AWAY_GOALS, ("champion", "runner_up")),
    2008: (SPORT_2008_AWAY_GOALS, ("runner_up", "champion")),
    2011: (VASCO_2011_AWAY_GOALS, ("champion", "runner_up")),
}


def _score_pair(value):
    return isinstance(value, list) and len(value) == 2 and all(
        type(score) is int and score >= 0 for score in value
    )



def _is_cbf_url(value):
    if not isinstance(value, str):
        return False
    url = urlparse(value)
    return (url.scheme == "https" and url.netloc == "www.cbf.com.br"
            and url.path.startswith("/futebol-brasileiro/") and not url.fragment)


def _validate_away_goals(year, legs, aggregate, penalties, rule):
    case = AWAY_GOAL_CASES.get(year)
    if (case is None or penalties is not None or aggregate[0] != aggregate[1]
            or not isinstance(rule, dict) or rule.get("source_url") != case[0]):
        raise ValueError("Gols fora exigem edição e fonte documentadas, empate e ausência de pênaltis")
    home_order, goals = rule.get("home_order"), rule.get("away_goals")
    if (home_order != list(case[1]) or not _score_pair(goals)):
        raise ValueError("Mandos ou placares de gols fora inválidos")
    # Nas duas pernas o par é sempre orientado campeão × vice.
    expected = [legs[home_order.index("runner_up")][0], legs[home_order.index("champion")][1]]
    if goals != expected or goals[0] <= goals[1]:
        raise ValueError("Os gols fora recalculados não demonstram o vencedor")


def build_review(path=PATH, *, root=ROOT):
    ledger = json.loads(Path(path).read_text(encoding="utf-8"))
    if (ledger["schema_version"] != 1 or ledger["competition"] != COMPETITION
            or ledger["ranking_authorized"] is not False):
        raise ValueError("Lote documental sem autorização de ranking")
    catalog = json.loads((Path(root) / "config/observatory.json").read_text(encoding="utf-8"))
    if COMPETITION not in {entry["id"] for entry in catalog["competitions"]}:
        raise ValueError("Competição ausente do catálogo")
    clubs = {entry["id"] for entry in catalog["clubs"]}
    editions = ledger["editions"]
    if tuple(row["year"] for row in editions) != YEARS:
        raise ValueError("Edições fora do lote piloto")
    candidates = []
    for row in editions:
        year, edition_id, evidence = row["year"], row["edition_id"], row["evidence"]
        evidence_id = evidence["evidence_id"]
        if edition_id != f"{COMPETITION}:{year}" or evidence_id != f"cbf-copa-do-brasil-final-{year}":
            raise ValueError("Fonte e edição divergentes")
        links = evidence.get("supporting_urls", [])
        if (evidence["publisher"] != "CBF" or not _is_cbf_url(evidence["url"])
                or not isinstance(links, list) or not all(_is_cbf_url(url) for url in links)
                or len(set(links)) != len(links) or evidence["url"] in links
                or evidence["source_archived"] is not False
                or {"sha", "sha256", "archive_member", "file"} & evidence.keys()):
            raise ValueError("Referência CBF de página conferida, sem arquivo ou SHA, obrigatória")
        if (year == 1999 and evidence.get("club_scores_url") != JUVENTUDE_1999_SCORES
                or year != 1999 and "club_scores_url" in evidence):
            raise ValueError("A fonte oficial de placares de 1999 é obrigatória apenas naquela edição")
        date.fromisoformat(evidence["checked_on"])
        claims = row["claims"]
        if [claim["outcome_claim"] for claim in claims] != ["champion", "runner_up"]:
            raise ValueError("Exatamente um candidato de cada papel por edição")
        if len({claim["club_id"] for claim in claims}) != 2:
            raise ValueError("Alegações precisam apontar dois clubes diferentes")
        final = row["final"]
        legs, aggregate, penalties = final["legs"], final["aggregate"], final["penalties"]
        if not isinstance(legs, list) or len(legs) != 2 or not all(_score_pair(leg) for leg in legs):
            raise ValueError("São necessários placares de ida e volta")
        if not _score_pair(aggregate) or aggregate != [sum(leg[i] for leg in legs) for i in range(2)]:
            raise ValueError("Agregado deve somar os placares sem pênaltis")
        if year in AWAY_GOAL_CASES or "away_goals_tiebreak" in final:
            _validate_away_goals(year, legs, aggregate, penalties, final.get("away_goals_tiebreak"))
        elif penalties is None:
            if aggregate[0] <= aggregate[1]:
                raise ValueError("Agregado não demonstra o vencedor")
        elif not _score_pair(penalties) or aggregate[0] != aggregate[1] or penalties[0] <= penalties[1]:
            raise ValueError("Pênaltis exigem agregado empatado e vencedor distinto")
        for claim in claims:
            if (claim["club_id"] not in clubs or claim["evidence_id"] != evidence_id
                    or claim["status"] != "candidate_requires_review" or claim["approved"] is not False):
                raise ValueError("Clube, evidência ou estado de revisão inválido")
            candidates.append({
                "club_id": claim["club_id"], "competition": COMPETITION, "year": year,
                "edition_id": edition_id, "outcome_claim": claim["outcome_claim"],
                "claim_verification": "unverified", "source_page_checked": True,
                "source_archived": False, "source_id": evidence_id, "evidence_id": evidence_id,
                "source_url": evidence["url"], "status": "candidate_requires_review", "approved": False,
            })
    return {"schema_version": 1, "competition": COMPETITION, "editions": editions,
            "candidates": candidates, "approved_results": 0, "ranking_authorized": False}


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
