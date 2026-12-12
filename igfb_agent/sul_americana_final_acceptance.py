"""Aceite canônico interno da Sul-Americana; não publica ranking."""
from pathlib import Path
import json

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .sul_americana_exceptional_finals import build_exceptional_finals
from .sul_americana_finals_documentary import ARCHIVE, DIGEST, ROOT, RSSSF, build_documentary_finals

COMPETITION = "sul_americana"
EVIDENCE_ID = Path(ARCHIVE).stem
PONTE_PRETA = "https://pontepreta.com.br/nossa-historia/"
CONFIRMATIONS = {
    2008: "https://internacional.com.br/clube/titulos/campeao-invicto-da-copa-sul-americana",
    2009: "https://www.fluminense.com.br/noticia/meia-marquinho-recorda-atmosfera-sensacional-no-ultimo-jogo-com-ldu",
    2010: "https://www.conmebol.com/wp-content/uploads/documents/SUDAMERICANA-2020-port.pdf#page=21",
    2012: "https://www.saopaulofc.net/e-campeao-tricolor-conquista-a-sul-americana/",
    2013: "https://www.conmebol.com/wp-content/uploads/documents/SUDAMERICANA-2020-port.pdf#page=21",
    2016: "https://www.conmebol.com/wp-content/uploads/2022/01/Suplemento-6-An%CC%83os-Conmebol_Esp.pdf#page=6",
    2017: "https://gol.conmebol.com/libertadores/es/news/los-maracanazos-de-los-clubes-argentinos-en-la-conmebol-libertadores",
    2018: "https://www.conmebol.com/wp-content/uploads/2019/04/2018-Reinvirtiendo-en-el-Futbol-CONMEBOL.pdf#page=16",
    2021: "https://gol.conmebol.com/sudamericana/es/news/red-bull-bragantino-en-la-conmebol-sudamericana-2026-resultados-plantel-y-calendario",
    2022: "https://cdn.conmebol.com/wp-content/uploads/2023/01/Informe-Medico-Antidopaje-2022-ING-CONMEBOL.pdf#page=14",
    2023: "https://fortaleza1918.com.br/fortaleza-e-vice-campeao-da-conmebol-sudamericana/",
    2024: "https://gol.conmebol.com/sudamericana/en/fixture/view/506",
    2025: "https://gol.conmebol.com/sudamericana/pt-br/news/grande-conquista-de-2025-e-do-lanus",
}
EXPECTED = {
    2008: (("internacional", "champion"),), 2009: (("fluminense", "runner_up"),),
    2010: (("goias", "runner_up"),), 2012: (("sao_paulo", "champion"),),
    2013: (("ponte_preta", "runner_up"),), 2016: (("chapecoense", "champion"),),
    2017: (("flamengo", "runner_up"),), 2018: (("athletico_pr", "champion"),),
    2021: (("athletico_pr", "champion"), ("bragantino", "runner_up")),
    2022: (("sao_paulo", "runner_up"),), 2023: (("fortaleza", "runner_up"),),
    2024: (("cruzeiro", "runner_up"),), 2025: (("atletico_mg", "runner_up"),),
}


def reconcile(ordinary, exceptional, catalog):
    for report in (ordinary, exceptional):
        if report["approved_results"] != 0 or report["ranking_authorized"] is not False:
            raise ValueError("Trilha documental não pode alterar o aceite existente")
    clubs = {c["id"]: c for c in catalog["clubs"]}
    ponte = clubs.get("ponte_preta", {})
    if (ponte.get("state"), ponte.get("city"), ponte.get("official_name")) != (
            "SP", "Campinas", "Associação Atlética Ponte Preta") or not ponte.get("identity_source_ids"):
        raise ValueError("Ponte Preta em 2013 exige identidade de Campinas e fonte")
    claims = {}
    ordinary_years = set()
    for ed in ordinary["editions"]:
        y = ed["year"]
        if y in ordinary_years or not 2002 <= y <= 2025 or y in {2012, 2016}:
            raise ValueError("Resultados ordinários fora de escopo ou duplicados")
        ordinary_years.add(y)
        rows = ed["brazilian_results"]
        if any(r["identity_scope"] != ("documentary_only" if y == 2013 and r["club_id"] == "ponte_preta" else "catalog")
               for r in rows):
            raise ValueError("Identidade da final não foi reconciliada")
        if rows:
            claims[y] = tuple((r["club_id"], r["outcome"]) for r in rows)
    if ordinary_years != set(range(2002, 2026)) - {2012, 2016} or ordinary["brazilian_results_documented"] != 12:
        raise ValueError("Cobertura ordinária incompleta")
    special = {ed["year"]: ed for ed in exceptional["editions"]}
    if len(exceptional["editions"]) != 2 or set(special) != {2012, 2016}:
        raise ValueError("Exceções incompletas ou duplicadas")
    for y, mode, first, observed in (
        (2012, "interrupted_return_leg", (0, 0), (2, 0)),
        (2016, "administrative_award_without_play", None, None),
    ):
        ed = special[y]
        if (ed["resolution"], ed["first_leg_score"], ed["observed_return_leg_score"],
                ed["completed_return_leg_score"]) != (mode, first, observed, None):
            raise ValueError(f"Resultado não disputado ou interrompido não pode receber placar final: {y}")
        claims[y] = ((ed["champion"], "champion"),)
    if claims != EXPECTED or set(claims) != set(CONFIRMATIONS) or any(
            club not in clubs for rows in claims.values() for club, _ in rows):
        raise ValueError("Edições, resultados ou fichas divergentes do conjunto verificado")
    return claims


def load_accepted_sul_americana_finals(root=ROOT):
    root = Path(root)
    data = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    claims = reconcile(build_documentary_finals(root), build_exceptional_finals(root), data)
    editions, decisions = [], []
    for year, rows in sorted(claims.items()):
        eid = f"{COMPETITION}:{year}"
        editions.append(Edition(eid, COMPETITION, year, "CONMEBOL"))
        source = CONFIRMATIONS[year] + (f"; identidade: {PONTE_PRETA}" if year == 2013 else "")
        for club, role in rows:
            decisions.append(Decision(f"sul-americana-final-{year}-{role}-documental-v1", eid, club, role,
                                      EVIDENCE_ID, "igfb:validacao-documental-v1", "2026-12-12T13:00:00Z",
                                      f"Resultado brasileiro conferido no acervo e na fonte institucional: {source}"))
    return materialize_approved(decisions, editions, [Evidence(EVIDENCE_ID, RSSSF, DIGEST, "historical_archive")],
                                archive_root=(root / ARCHIVE).parent)
