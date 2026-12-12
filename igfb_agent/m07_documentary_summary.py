"""Resumo local de evidência para M07; não alimenta a publicação ou o ranking."""
from collections import Counter
from importlib import import_module
import json

from .copa_do_brasil_final_review import build_review as copa_review
from .copa_do_brasil_historical_final_review import build_review as copa_historical_review
from .copa_do_brasil_historical_result_overlay import summarize_internal_coverage
from .copa_do_brasil_semifinal_documentary import build_semifinal_review
from .copa_joao_havelange_2000_review import build_review as context_2000
from .public_export import build_public_data
from .libertadores_final_acceptance import load_documentary_accepted_libertadores_finals
from .libertadores_semifinal_groups import build_semifinal_group_review
from .libertadores_semifinal_documentary import build_semifinal_review as build_libertadores_semifinal_review
from .sul_americana_finals_documentary import build_documentary_finals as build_sul_americana_finals
from .sul_americana_exceptional_finals import build_exceptional_finals
from .recopa_finals_documentary import build_recopa_finals
from .serie_a_descent_pilot import build_descent_pilot
from .serie_a_documentary_crosscheck import summarize_crosschecked_m07
from .serie_a_documentary_presence_coverage import summarize_documentary_presence_coverage
from .serie_a_historical_identity_2001_2002 import build_review as overlay_01
from .serie_a_historical_identity_1975_1976 import build_review as overlay_75
from .serie_a_historical_identity_1977_1978 import build_review as overlay_77
from .serie_a_historical_identity_1979_1986 import build_review as overlay_79
from .serie_a_historical_identity_1988_1990 import build_review as overlay_88
from .serie_a_historical_identity_1991_1996 import build_review as overlay_91
from .serie_a_historical_identity_1997_1999 import build_review as overlay_97
from .serie_a_historical_identity_completion import build_review as overlay_71
from .serie_a_identity_review import build_identity_review
from .serie_a_participation_1991_1992 import build_review as review_91_92
from .serie_a_participation_1995_1996 import build_review as review_95_96
from .serie_a_participation_1997_1998 import build_review as review_97_98
from .serie_a_participation_2001_2002 import build_review as review_01_02
from .serie_a_placement_2003_2011 import build_placement_review as build_placement_2003_2011
from .serie_a_placement_2012_2014 import build_placement_review as build_placement_2012_2014
from .serie_a_placement_2015_2017 import build_placement_review as build_placement_2015_2017
from .serie_a_placement_2018_2019 import build_placement_review
from .serie_a_runner_up_packet import load_documentary_accepted_runner_ups
from .serie_a_runner_up_review import compare_candidates

# Adicione aqui somente pilotos já integrados e com contrato verificado.
SINGLE_FILE_HISTORICAL_THROUGH = 1990
SEPARATE_CONTEXT_YEARS = (1987,)
CUP_RANGES = ((1971, 1980), (1981, 1990), (1991, 1995), (1996, 2000), (2001, 2005), (2006, 2010), (2011, 2015), (2016, 2020))


def _report(module_name):
    return import_module(f".{module_name}", __package__).build_review()


def _candidate_only(report):
    if report["approved_results"] != 0 or report["ranking_authorized"] is not False:
        raise ValueError("O resumo local não aceita homologação ou ranking em lotes candidatos")


def _rows_candidate_only(rows):
    if any(row.get("approved") is not False for row in rows):
        raise ValueError("Linha de pesquisa sem sinalização explícita de não homologação")


def summarize_history(participation_reports, overlay_reports):
    by_year = {}
    for report in participation_reports:
        _candidate_only(report)
        for edition in report.get("editions", [report]):
            year, rows = edition["year"], edition["participants"]
            if year in by_year or not rows:
                raise ValueError("Edição histórica duplicada ou sem ocorrências")
            _rows_candidate_only(rows)
            mapped = sum(row["club_id"] is not None for row in rows)
            if mapped != edition["mapped_count"] or len(rows) != edition.get("participant_count", len(rows)):
                raise ValueError("Contagem histórica divergente")
            by_year[year] = {"candidates": len(rows), "canonical_links": mapped,
                             "identity_proposals": 0, "unresolved": len(rows) - mapped}
    overlaid_years = set()
    for report in overlay_reports:
        _candidate_only(report)
        _rows_candidate_only(report["rows"])
        grouped, linked, hits = Counter(), Counter(), Counter()
        for row in report["rows"]:
            year = row["year"]
            grouped[year] += 1
            if row["club_id"] is not None:
                linked[year] += 1
            if row["club_id_candidate"] is not None:
                if row["club_id"] is not None:
                    raise ValueError("Proposta de identidade não pode substituir ID canônico")
                hits[year] += 1
        if sum(hits.values()) != report["proposed_count"] or overlaid_years & grouped.keys():
            raise ValueError("Propostas históricas sobrepostas ou com total divergente")
        for year, count in grouped.items():
            if (year not in by_year or count != by_year[year]["candidates"]
                    or linked[year] != by_year[year]["canonical_links"]
                    or hits[year] > by_year[year]["unresolved"]):
                raise ValueError("Propostas sem base histórica correspondente")
            by_year[year]["identity_proposals"] = hits[year]
            by_year[year]["unresolved"] -= hits[year]
        overlaid_years.update(grouped)
    keys = ("candidates", "canonical_links", "identity_proposals", "unresolved")
    return {"years": sorted(by_year), "by_year": dict(sorted(by_year.items())),
            **{key: sum(data[key] for data in by_year.values()) for key in keys}}


def summarize_finals(reports, competition):
    years = set()
    claims = set()
    for report in reports:
        _candidate_only(report)
        if report["competition"] != competition:
            raise ValueError("Competição divergente no lote de finais")
        local_years = {e["year"] for e in report["editions"]}
        if len(local_years) != len(report["editions"]) or local_years & years:
            raise ValueError("Final em edição duplicada")
        years.update(local_years)
        _rows_candidate_only(report["candidates"])
        for row in report["candidates"]:
            key = (row["year"], row["outcome_claim"])
            if row["year"] not in local_years or key in claims:
                raise ValueError("Alegação duplicada ou sem final no acervo")
            claims.add(key)
    return {"finals_documented": len(years), "candidate_claims": len(claims), "years": sorted(years)}


def reconcile_libertadores(reports, accepted):
    summary = summarize_finals(reports, "libertadores")
    expected = {(r["year"], r["edition_id"], r["club_id"], r["outcome_claim"])
                for report in reports for r in report["candidates"]}
    actual = {(r.year, r.edition_id, r.club, r.outcome) for r in accepted}
    if (len(expected) != summary["candidate_claims"] or len(actual) != len(accepted)
            or actual != expected or any(r.competition != "libertadores" or r.approved is not True
                                         for r in accepted)):
        raise ValueError("Aceite interno da Libertadores diverge da revisão documental")
    return {**summary, "accepted_internal_results": len(actual),
            "accepted_internal_outcomes": dict(sorted(Counter(r.outcome for r in accepted).items()))}


def summarize_libertadores():
    reports, accepted = [], []
    for first, last in CUP_RANGES:
        suffix = f"{first}_{last}"
        reports.append(_report(f"libertadores_{suffix}_final_review"))
        existing = import_module(f".libertadores_{suffix}_final_acceptance", __package__)
        accepted.extend(getattr(existing, f"load_documentary_accepted_libertadores_{suffix}")())
    reports.append(_report("libertadores_final_review"))
    accepted.extend(load_documentary_accepted_libertadores_finals())
    return reconcile_libertadores(reports, accepted)


def summarize_copa(catalog, historical):
    regular = summarize_finals([catalog], "copa_do_brasil")
    _candidate_only(historical)
    if historical["competition"] != "copa_do_brasil":
        raise ValueError("Competição divergente nas finais históricas")
    editions = {e["year"] for e in historical["editions"]}
    if len(editions) != len(historical["editions"]) or editions & set(regular["years"]):
        raise ValueError("Final em edição duplicada")
    proposals = historical["proposals"]
    _rows_candidate_only(proposals)
    if (len(proposals) != len(editions) or {p["year"] for p in proposals} != editions
            or any(p["club_id"] is not None for p in proposals)):
        raise ValueError("Proposta histórica duplicada, sem edição ou com vínculo de produção")
    years = sorted(set(regular["years"]) | editions)
    return {**regular, "finals_with_catalog_ids": regular["finals_documented"],
            "isolated_identity_result_proposals": len(proposals),
            "finals_documented": len(years), "years": years}


def summarize_copa_with_acceptance(catalog, historical, accepted):
    """Reconcile the candidate ledger with internal acceptance, not with publication."""
    candidates = summarize_copa(catalog, historical)
    if (accepted["validated_internal_finals"] != candidates["finals_documented"]
            or accepted["validated_internal_results"] != 2 * candidates["finals_documented"]
            or accepted["finals_with_catalog_ids"] != candidates["finals_with_catalog_ids"]
            or accepted["finals_with_internal_identity"] != candidates["isolated_identity_result_proposals"]
            or accepted["ranking_authorized"] is not False):
        raise ValueError("Aceite da Copa não reconcilia com o inventário documental")
    return {**candidates, "validated_internal_finals": accepted["validated_internal_finals"],
            "validated_internal_results": accepted["validated_internal_results"],
            "finals_with_internal_identity": accepted["finals_with_internal_identity"],
            "ranking_authorized": False}


def reconcile_runner_ups(review, accepted):
    """Separe o pacote de pesquisa, o aceite interno e a publicação."""
    _candidate_only(review)
    candidates = {r["year"]: (r["edition_id"] if "edition_id" in r else f'brasileirao:{r["year"]}',
                             r["club_id"]) for r in review["rows"] if r["year"] != 1987}
    actual = {r.year: (r.edition_id, r.club) for r in accepted}
    if (len(actual) != len(accepted) or len(candidates) != review["confirmed_for_review"]
            or len(review["rows"]) != len(candidates) + 1
            or actual != candidates or any(r.outcome != "runner_up" or r.approved is not True
                                          or r.competition != "brasileirao" for r in accepted)):
        raise ValueError("Aceite interno de vices diverge das edições e dos clubes conferidos")
    return len(actual)


def build_summary():
    history = summarize_history(
        [_report(f"serie_a_participation_{a}_{a + 1}") for a in (1971, 1973, 1975, 1977)]
        + [_report(f"serie_a_participation_{y}") for y in range(1979, SINGLE_FILE_HISTORICAL_THROUGH + 1)
           if y not in SEPARATE_CONTEXT_YEARS]
        + [review_91_92(y) for y in (1991, 1992)]
        + [_report(f"serie_a_participation_{y}") for y in (1993, 1994)]
        + [review_95_96(y) for y in (1995, 1996)]
        + [review_97_98(y) for y in (1997, 1998)]
        + [_report("serie_a_participation_1999")]
        + [review_01_02(y) for y in (2001, 2002)],
        [overlay_71(), overlay_75(), overlay_77(), overlay_79(), overlay_88(), overlay_91(), overlay_97(), overlay_01()],
    )
    context = _report("serie_a_participation_1987_context")
    _candidate_only(context)
    if context["included_in_standard_participation"] is not False or context["year"] in history["years"]:
        raise ValueError("Os módulos de 1987 devem permanecer fora do agregado ordinário")
    modular = context_2000()
    _candidate_only(modular)
    if modular["ordinary_participation_rollup_authorized"] is not False or modular["year"] in history["years"]:
        raise ValueError("A Copa João Havelange deve permanecer fora do agregado ordinário")
    azul, oitavas = modular["blue_phase_candidates"], modular["overall_round_of_16_candidates"]
    _rows_candidate_only(azul + oitavas)
    blue_names = {r["source_table_name"] for r in azul}
    playoff_names = {r["match_name"] for r in oitavas}
    if blue_names & playoff_names != {r["match_name"] for r in oitavas if r["module_origin"] == "azul"}:
        raise ValueError("Os recortes modulares não reconciliam pelos nomes da tabela Azul")
    identities, vices, transitions = build_identity_review(), compare_candidates(), build_descent_pilot()
    for lot in [identities, vices, transitions]:
        _candidate_only(lot)
    rows = [row for e in transitions["editions"] for row in e["rows"]]
    _rows_candidate_only(rows)
    verified = transitions["candidates_with_verified_primary_rule_text"]
    unverified = transitions["candidates_with_unverified_primary_rule_text"]
    primary_presence = transitions["candidates_with_primary_serie_b_presence"]
    secondary_only_presence = transitions["candidates_with_secondary_only_serie_b_presence"]
    corroborated_next_tier_only = sum(
        len(e["rows"]) for e in transitions["editions"]
        if e["regulation"]["next_tier_primary_corroboration"] is not None
        and not e["regulation"]["primary_text_verified"]
    )
    if len(rows) != primary_presence + secondary_only_presence:
        raise ValueError("As presenças e suas fontes de confirmação não reconciliam")
    if len(rows) != verified + unverified:
        raise ValueError("As presenças e a cobertura de regulamento não reconciliam")
    participation_batch, placement_batch = summarize_crosschecked_m07()
    public = build_public_data(generated_at="2026-12-05T00:00:00Z")
    manifest, ranking = public["manifest.json"], public["ranking.json"]
    return {
        "schema_version": 1, "scope": "m07_documentary_only",
        "historical_participations": history, "modern_participation_links": identities["mapped_candidates"],
        "crosschecked_participations": participation_batch,
        "documentary_presence_coverage": summarize_documentary_presence_coverage(),
        "crosschecked_placements": placement_batch,
        "crosschecked_placements_2003_2011": build_placement_2003_2011(),
        "crosschecked_placements_2012_2014": build_placement_2012_2014(),
        "crosschecked_placements_2015_2017": build_placement_2015_2017(),
        "crosschecked_placements_2018_2019": build_placement_review(),
        "separate_1987_module_context": {name: {"played_clubs": module["played_club_count"],
                                                   "first_stage_matches": module["numeric_fixtures"]}
                                         for name, module in context["modules"].items()},
        "separate_2000_module_context": {
            "blue_clubs": len(azul), "blue_matches": modular["blue_phase_numeric_fixtures"],
            "round_of_16_clubs": len(oitavas), "round_of_16_origins": modular["overall_round_of_16_origins"],
            "distinct_clubs_in_both_scopes": len(blue_names | playoff_names),
        },
        "serie_a_runners_up_reviewed": vices["confirmed_for_review"],
        "serie_a_runners_up_accepted_internal": reconcile_runner_ups(
            vices, load_documentary_accepted_runner_ups()),
        "transitions": {"observed": len(rows), "primary_rule_verified": verified,
                        "primary_rule_unverified": unverified,
                        "primary_next_tier_presence": primary_presence,
                        "rule_corroborated_only_by_next_tier_regulation": corroborated_next_tier_only,
                        "secondary_only_next_tier_presence": secondary_only_presence,
                        "rule_years_pending": [e["year"] for e in transitions["editions"]
                                               if not e["regulation"]["primary_text_verified"]]},
        "copa_do_brasil": summarize_copa_with_acceptance(
            copa_review(), copa_historical_review(), summarize_internal_coverage()),
        "copa_do_brasil_semifinals": build_semifinal_review(),
        "libertadores": summarize_libertadores(),
        "libertadores_semifinals": build_libertadores_semifinal_review(),
        "libertadores_semifinal_groups": build_semifinal_group_review(),
        "sul_americana_finals": build_sul_americana_finals(),
        "sul_americana_exceptional_finals": build_exceptional_finals(),
        "recopa_finals": build_recopa_finals(),
        "public_baseline": {"approved_results": manifest["approved_results"],
                            "datasets": len(manifest["datasets"]),
                            "ranking_authorized": ranking["publication_authorized"],
                            "ranked_entries": len(ranking["ranking"])},
    }


if __name__ == "__main__":
    print(json.dumps(build_summary(), ensure_ascii=False, indent=2))
