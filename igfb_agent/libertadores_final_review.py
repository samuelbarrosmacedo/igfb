"""Valida a revisão documental de cinco finais únicas da Libertadores."""
from datetime import date
import json
from pathlib import Path
from urllib.parse import urlparse

from .candidates import ROOT

COMPETITION = "libertadores"
YEARS = (2021, 2022, 2023, 2024, 2025)
EXTRA_TIME_YEARS = frozenset({2021, 2023})
BRAZILIAN_FINALISTS = frozenset({"palmeiras", "flamengo", "athletico_pr", "fluminense", "botafogo", "atletico_mg"})
PATH = ROOT / "config/libertadores_final_candidates.json"
CONFLICT_2022 = "https://cdn.conmebol.com/wp-content/uploads/2023/04/Anuario-Conmebol-Libertadores-2022-PT.pdf#page=63"


def _score(value):
    return isinstance(value, list) and len(value) == 2 and all(type(n) is int and n >= 0 for n in value)


def _source(value):
    if not isinstance(value, str):
        return False
    url = urlparse(value)
    if url.scheme != "https" or not url.path:
        return False
    if url.netloc == "gol.conmebol.com":
        return not url.fragment and url.path.startswith("/libertadores/")
    return (url.netloc == "cdn.conmebol.com" and url.path.startswith("/wp-content/uploads/")
            and url.path.endswith(".pdf")
            and (not url.fragment or url.fragment.startswith("page=") and url.fragment[5:].isdigit()))


def validate_ledger(ledger, club_ids):
    if (ledger["schema_version"] != 1 or ledger["competition"] != COMPETITION
            or ledger["score_order"] != ["champion", "runner_up"]
            or ledger["ranking_authorized"] is not False):
        raise ValueError("Escopo documental ou ordem de placar divergente")
    editions = ledger["editions"]
    if tuple(row["year"] for row in editions) != YEARS:
        raise ValueError("Conjunto de edições divergente")
    candidates = []
    for row in editions:
        year = row["year"]
        edition_id = row["edition_id"]
        evidence = row["evidence"]
        evidence_id = evidence["evidence_id"]
        links = evidence["supporting_urls"]
        if (edition_id != f"{COMPETITION}:{year}" or evidence_id != f"conmebol-libertadores-final-{year}"
                or evidence["publisher"] != "CONMEBOL" or evidence["source_archived"] is not False
                or {"sha", "sha256", "archive_member", "file"} & evidence.keys()
                or not _source(evidence["url"]) or evidence["url"] == CONFLICT_2022
                or not isinstance(links, list) or not all(_source(url) for url in links)
                or len(set(links)) != len(links) or evidence["url"] in links or CONFLICT_2022 in links):
            raise ValueError("Evidência CONMEBOL divergente, conflitante ou arquivamento indevido")
        date.fromisoformat(evidence["checked_on"])
        conflict = evidence.get("conflicting_reference")
        if year == 2022:
            if not isinstance(conflict, dict) or conflict.get("url") != CONFLICT_2022 or not conflict.get("note"):
                raise ValueError("Divergência no anuário de 2022 precisa ficar documentada")
        elif conflict is not None:
            raise ValueError("Conflito de fonte fora do recorte documentado")

        final = row["final"]
        score_90, score_final = final["score_90"], final["score_final"]
        if (final["format"] != "single_match" or final["penalties"] is not None
                or not _score(score_90) or not _score(score_final) or score_final[0] <= score_final[1]):
            raise ValueError("Placar final único inválido")
        if final["extra_time"] is not (year in EXTRA_TIME_YEARS):
            raise ValueError("Prorrogação diverge da edição documentada")
        if final["extra_time"]:
            if score_90[0] != score_90[1] or any(b < a for a, b in zip(score_90, score_final, strict=True)):
                raise ValueError("Prorrogação exige empate aos 90 e evolução de placar")
        elif score_90 != score_final:
            raise ValueError("Placares devem coincidir sem prorrogação")
        if year == 2022 and score_final != [1, 0]:
            raise ValueError("Placar de 2022 não corresponde às fontes reconciliadas")

        claims = row["claims"]
        if year == 2023:
            if final.get("external_runner_up") != {"name": "Boca Juniors", "country": "AR"}:
                raise ValueError("Vice estrangeiro de 2023 é somente contexto sem ID")
            expected_roles = ["champion"]
        else:
            if "external_runner_up" in final:
                raise ValueError("Adversário externo fora de 2023")
            expected_roles = ["champion", "runner_up"]
        if ([c["outcome_claim"] for c in claims] != expected_roles
                or len({c["club_id"] for c in claims}) != len(claims)):
            raise ValueError("Papéis candidatos ou clubes repetidos")
        for claim in claims:
            if (claim["club_id"] not in club_ids & BRAZILIAN_FINALISTS or claim["evidence_id"] != evidence_id
                    or claim["status"] != "candidate_requires_review" or claim["approved"] is not False):
                raise ValueError("Clube brasileiro, evidência ou estado inválido")
            candidates.append({**claim, "competition": COMPETITION, "year": year,
                               "edition_id": edition_id, "source_id": evidence_id, "source_url": evidence["url"],
                               "claim_verification": "unverified", "source_page_checked": True, "source_archived": False})
    return {"schema_version": 1, "competition": COMPETITION, "editions": editions, "candidates": candidates,
            "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    if COMPETITION not in {row["id"] for row in catalog["competitions"]}:
        raise ValueError("Competição ausente do catálogo")
    club_ids = {row["id"] for row in catalog["clubs"]}
    ledger = json.loads((root / PATH.relative_to(ROOT)).read_text(encoding="utf-8"))
    return validate_ledger(ledger, club_ids)


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
