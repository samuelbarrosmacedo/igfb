"""Six isolated Copa do Brasil finals with non-catalog identity proposals."""
import json
from pathlib import Path

from .candidates import ROOT

COMPETITION = "copa_do_brasil"
NAMESPACE = "historical:copa_do_brasil"
PATH = ROOT / "config/copa_do_brasil_historical_final_candidates.json"
ROLES = ("champion", "runner_up")
CASES = {
    1990: ("flamengo", "goias_go", "runner_up", "Goiás Esporte Clube", "Goiânia", "GO", [["11-01","champion",1,0,"Estádio Municipal de Juiz de Fora"],["11-07","runner_up",0,0,"Serra Dourada"]]),
    1991: ("criciuma_sc", "gremio", "champion", "Criciúma Esporte Clube", "Criciúma", "SC", [["05-30","runner_up",1,1,"Olímpico"],["06-02","champion",0,0,"Heriberto Hülse"]]),
    2002: ("corinthians", "brasiliense_df", "runner_up", "Brasiliense Futebol Clube", "Distrito Federal", "DF", [["05-08","champion",2,1,"Morumbi"],["05-15","runner_up",1,1,"Boca do Jacaré"]]),
    2004: ("santo_andre_sp", "flamengo", "champion", "Esporte Clube Santo André", "Santo André", "SP", [["06-23","champion",2,2,"Palestra Itália"],["06-30","runner_up",0,2,"Maracanã"]]),
    2005: ("paulista_jundiai_sp", "fluminense", "champion", "Paulista Futebol Clube", "Jundiaí", "SP", [["06-15","champion",2,0,"Jayme Cintra"],["06-22","runner_up",0,0,"São Januário"]]),
    2007: ("fluminense", "figueirense_sc", "runner_up", "Figueirense Futebol Clube", "Florianópolis", "SC", [["05-30","champion",1,1,"Maracanã"],["06-06","runner_up",0,1,"Orlando Scarpelli"]]),
}
SOURCES = {
    1990: (
        "https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/flamengo-o-campeao-da-copa-do-brasil-de-1990",
        [],
        [],
        "https://antigo.goiasec.com.br/goias-e-c-78-anos-06-04-1943/",
    ),
    1991: (
        "https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/criciuma-o-campeao-da-copa-do-brasil-de-1991",
        ["https://www.criciuma.com.br/m/sala-de-imprensa/conquista-da-copa-do-brasil-completa-24-anos"],
        [],
        "https://www.criciuma.com.br/m/sala-de-imprensa/conquista-da-copa-do-brasil-completa-24-anos",
    ),
    2002: (
        "https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/corinthians-o-campeao-da-copa-do-brasil-de-2002",
        [],
        ["https://www.uol.com.br/esporte/futebol/ultimas/2002/05/08/ult59u55802.jhtm"],
        "https://www.ffdf.com.br/pt/clubes/view.php?q=447",
    ),
    2004: (
        "https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil/copa-brasil-masculino/gremio-iguala-flamengo-como-o-clube-com-mais-finais-de-copa-do-brasil",
        ["https://www.futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=32243","https://www.futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=25577"],
        ["https://www1.folha.uol.com.br/folha/esporte/ult92u77062.shtml","https://ge.globo.com/futebol/times/santo-andre/noticia/2024/07/03/o-dia-em-que-o-santo-andre-calou-maracana-melou-show-de-ivete-e-teve-festa-paga-por-idolo-do-tetra.ghtml"],
        "https://web.santoandre.sp.gov.br/portal/noticias/0/3/17932/ec-santo-andre-comemora-20-anos-do-titulo-da-copa-do-brasil-com-homenagens",
    ),
    2005: (
        "https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil/copa-brasil-masculino/gremio-iguala-flamengo-como-o-clube-com-mais-finais-de-copa-do-brasil",
        ["https://www.futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=15347","https://www.fluminense.com.br/noticia/veja-a-relacao-completa-dos-250-jogos-de-abel-no-comando-do-flu"],
        [],
        "https://jundiai.sp.gov.br/noticias/2014/05/16/paulista-faz-105-anos-e-ganha-homenagem-da-tve/",
    ),
    2007: (
        "https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/fluminense-campeao-da-copa-do-brasil-2007",
        ["https://www.fluminense.com.br/noticia/relembre-titulo-do-fluminense-na-copa-do-brasil-de-2007","https://figueirense.com.br/institucional/titulos/"],
        [],
        "https://figueirense.com.br/institucional/historia/",
    ),
}


def validate_ledger(ledger, catalog_ids):
    if (set(ledger) != {"schema_version", "competition", "namespace", "ranking_authorized", "editions"}
            or ledger["schema_version"] != 1 or ledger["competition"] != COMPETITION
            or ledger["namespace"] != NAMESPACE or ledger["ranking_authorized"] is not False
            or tuple(x["year"] for x in ledger["editions"]) != tuple(CASES)):
        raise ValueError("Escopo histórico ou autorização divergente")
    proposals = []
    for row in ledger["editions"]:
        year = row["year"]
        ch, ru, outside, name, locality, uf, specs = CASES[year]
        identity_key = ch if outside == "champion" else ru
        historical_ref = f"{NAMESPACE}:{identity_key}"
        edition_id = f"{COMPETITION}:{year}"
        cbf, inst, secondary, identity = SOURCES[year]
        expected_evidence = {"cbf_url": cbf,
                             "cbf_coverage": "finalists_and_title" if year in (2004, 2005) else "both_legs_and_title",
                             "institutional_support": inst, "secondary_support": secondary,
                             "identity_url": identity}
        if row["edition_id"] != edition_id or row["evidence"] != expected_evidence:
            raise ValueError("Ano ou proveniência documental divergente")
        final = row["final"]
        if (set(final) != {"champion", "runner_up", "format", "legs", "decided_by", "penalties"}
                or final["format"] != "two_legs" or final["penalties"] is not None):
            raise ValueError("Formato histórico ou pênaltis divergentes")
        historical = {"historical_ref": historical_ref, "club_id": None, "name": name,
                      "locality": locality, "uf": uf}
        for r, key in zip(ROLES, (ch, ru), strict=True):
            if r == outside:
                if final[r] != historical or historical_ref in catalog_ids:
                    raise ValueError("Identidade histórica não pode receber ID de produção")
            elif final[r] != {"club_id": key} or key not in catalog_ids:
                raise ValueError("Contraparte canônica divergente")
        expected_legs = [{"played_on": f"{year}-{md}", "home": home, "score_home_away": [a, b], "venue": venue}
                         for md, home, a, b, venue in specs]
        if final["legs"] != expected_legs or any(
                type(n) is not int for m in final["legs"] for n in m["score_home_away"]):
            raise ValueError("Mando, data, sede ou placar divergente")
        aggregate = [0, 0]
        away_goals = [0, 0]
        for leg in final["legs"]:
            i = ROLES.index(leg["home"])
            h, a = leg["score_home_away"]
            aggregate[i] += h
            aggregate[1 - i] += a
            away_goals[1 - i] += a
        if year == 1991:
            if final["decided_by"] != "away_goals" or aggregate != [1, 1] or away_goals != [1, 0]:
                raise ValueError("Desempate por gol fora divergente")
        elif final["decided_by"] != "aggregate_goals" or aggregate[0] <= aggregate[1]:
            raise ValueError("Decisão por agregado divergente")
        claim = row["proposal"]
        if (claim != {"outcome_claim": outside, "historical_ref": historical_ref, "club_id": None,
                      "approved": False, "status": "candidate_requires_identity_and_result_review"}
                or claim["approved"] is not False):
            raise ValueError("Proposta sem identidade isolada ou indevidamente aprovada")
        proposals.append({**claim, "year": year, "edition_id": edition_id,
                          "score_order": list(ROLES), "aggregate": aggregate,
                          "away_goals_if_decisive": away_goals if year == 1991 else None})
    return {"competition": COMPETITION, "namespace": NAMESPACE, "ranking_authorized": False,
            "approved_results": 0, "editions": ledger["editions"], "proposals": proposals}


def build_review(*, root=ROOT):
    root = Path(root)
    ledger = json.loads((root / PATH.relative_to(ROOT)).read_text(encoding="utf-8"))
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    if COMPETITION not in {c["id"] for c in catalog["competitions"]}:
        raise ValueError("Competição ausente do catálogo")
    return validate_ledger(ledger, {c["id"] for c in catalog["clubs"]})
