"""Audit the existing final-result acceptance loaders as one inventory, without scoring."""
from collections import Counter
from importlib import import_module
import json

from .conmebol_mercosul_documentary import CONMEBOL, MERCOSUL
from .conmebol_mercosul_final_acceptance import load_accepted_conmebol_mercosul_finals
from .copa_do_brasil_semifinal_acceptance import load_accepted_copa_semifinals, recognized_semifinal, EXPECTED as COPA_SEMIFINAL_IDS
from .copa_do_brasil_documentary_coverage import LOADERS
from .copa_do_brasil_historical_result_overlay import load_overlay
from .copa_do_brasil_isolated_final_acceptance import load_isolated_final_results
from .libertadores_semifinal_acceptance import load_accepted_libertadores_knockout_eliminations, recognized_knockout_elimination, EXPECTED as LIB_KNOCKOUT_IDS
from .libertadores_semifinal_groups_acceptance import load_accepted_libertadores_group_eliminations, recognized_group_elimination
from .libertadores_final_acceptance import load_documentary_accepted_libertadores_finals
from .m07_documentary_summary import CUP_RANGES
from .serie_c_descent_2009_acceptance import AID as EVIDENCE_C_D_2009, IDS as CD_2009_IDS, load_accepted_c_d_2009
from .serie_c_descent_2010_acceptance import AID as EVIDENCE_C_D_2010, IDS as CD_2010_IDS, load_accepted_c_d_2010
from .serie_c_descent_2011_acceptance import AID as EVIDENCE_C_D_2011, IDS as CD_2011_IDS, load_accepted_c_d_2011
from .serie_c_descent_2012_acceptance import AID as EVIDENCE_C_D_2012, IDS as CD_2012_IDS, load_accepted_c_d_2012
from .serie_b_context_1989_1990 import AID as EVIDENCE_B_C_1989, IDS as BC_1989_IDS, load_accepted_b_c_1989
from .serie_b_descent_1994_acceptance import AID as EVIDENCE_B_C_1994, IDS as BC_1994_IDS, load_accepted_b_c_1994
from .serie_b_descent_1995_acceptance import AID as EVIDENCE_B_C_1995, IDS as BC_1995_IDS, load_accepted_b_c_1995
from .serie_b_descent_1997_acceptance import AID as EVIDENCE_B_C_1997, IDS as BC_1997_IDS, load_accepted_b_c_1997
from .serie_b_descent_1998_acceptance import AID as EVIDENCE_B_C_1998, IDS as BC_1998_IDS, load_accepted_b_c_1998
from .serie_b_descent_2001_acceptance import AID as EVIDENCE_B_C_2001, IDS as BC_2001_IDS, load_accepted_b_c_2001
from .serie_b_descent_2002_acceptance import AID as EVIDENCE_B_C_2002, IDS as BC_2002_IDS, load_accepted_b_c_2002
from .serie_b_descent_2003_acceptance import AID as EVIDENCE_B_C_2003, IDS as BC_2003_IDS, load_accepted_b_c_2003
from .serie_b_descent_2004_acceptance import AID as EVIDENCE_B_C_2004, IDS as BC_2004_IDS, load_accepted_b_c_2004
from .serie_b_descent_2005_acceptance import AID as EVIDENCE_B_C_2005, IDS as BC_2005_IDS, load_accepted_b_c_2005
from .serie_b_descent_2006_acceptance import AID as EVIDENCE_B_C_2006, IDS as BC_2006_IDS, load_accepted_b_c_2006
from .serie_b_descent_2007_acceptance import AID as EVIDENCE_B_C_2007, IDS as BC_2007_IDS, load_accepted_b_c_2007
from .serie_b_descent_2008_acceptance import AID as EVIDENCE_B_C_2008, IDS as BC_2008_IDS, load_accepted_b_c_2008
from .serie_b_descent_2009_acceptance import AID as EVIDENCE_B_C_2009, IDS as BC_2009_IDS, load_accepted_b_c_2009
from .serie_b_descent_2010_acceptance import AID as EVIDENCE_B_C_2010, IDS as BC_2010_IDS, load_accepted_b_c_2010
from .serie_b_descent_2011_acceptance import AID as EVIDENCE_B_C_2011, IDS as BC_2011_IDS, load_accepted_b_c_2011
from .serie_b_descent_2012_acceptance import AID as EVIDENCE_B_C_2012, IDS as BC_2012_IDS, load_accepted_b_c_2012
from .serie_c_descent_2013_acceptance import AID as EVIDENCE_C_D_2013, IDS as CD_2013_IDS, load_accepted_c_d_2013
from .lower_descents_2013_2014_acceptance import ARCHIVE as LOWER_1314_ARCHIVES, IDS as LOWER_1314_IDS, load_accepted_lower_2013_2014
from .lower_descents_2016_2017_acceptance import ARCHIVE as LOWER_1617_ARCHIVES, IDS as LOWER_1617_IDS, load_accepted_lower_2016_2017
from .lower_descents_2015_acceptance import AID_B as EVIDENCE_B_C_2015, AID_C as EVIDENCE_C_D_2015, BC_2015_IDS, CD_2015_IDS, load_accepted_lower_2015
from .public_export import build_public_data
from .recopa_final_acceptance import load_accepted_recopa_finals
from .serie_a_acceptance import ROOT, load_accepted_champions
from .serie_b_descent_acceptance import load_accepted_b_c_2025
from .serie_b_descent_2018_acceptance import AID as EVIDENCE_B_C_2018, load_accepted_b_c_2018
from .serie_b_descent_2019_2021_acceptance import load_accepted_b_c_2019_2021
from .serie_b_descent_2022_2023_acceptance import load_accepted_b_c_2022_2023
from .serie_b_descent_2024_acceptance import load_accepted_b_c_2024
from .serie_c_descent_acceptance import load_accepted_c_d_2025
from .serie_c_descent_2018_acceptance import AID as EVIDENCE_C_D_2018, load_accepted_c_d_2018
from .serie_c_descent_2019_2021_acceptance import load_accepted_c_d_2019_2021
from .serie_c_descent_2022_2023_acceptance import load_accepted_c_d_2022_2023
from .serie_c_descent_2024_acceptance import load_accepted_c_d_2024
from .serie_a_descent_acceptance import load_accepted_recent_descents
from .serie_a_descent_2003_2006_acceptance import load_accepted_a_b_2003_2006
from .serie_a_descent_2001_2002_acceptance import archive_id as evidence_a_b_2001_2002, load_accepted_a_b_2001_2002
from .serie_a_descent_1988_acceptance import AID as EVIDENCE_A_B_1988, load_accepted_a_b_1988
from .serie_a_descent_1989_acceptance import admissible_evidence as evidence_a_b_1989, load_accepted_a_b_1989
from .serie_a_descent_1990_1991_acceptance import archive_id as evidence_a_b_1990_1991, load_accepted_a_b_1990_1991
from .serie_a_descent_1993_acceptance import AID as EVIDENCE_A_B_1993, load_accepted_a_b_1993
from .serie_a_descent_1994_1995_acceptance import archive_id as evidence_a_b_1994_1995, load_accepted_a_b_1994_1995
from .serie_a_descent_1997_acceptance import EVIDENCE_ID as EVIDENCE_A_B_1997, load_accepted_a_b_1997
from .serie_a_descent_1998_acceptance import EVIDENCE_ID as EVIDENCE_A_B_1998, load_accepted_a_b_1998
from .serie_a_descent_2007_acceptance import EVIDENCE_ID as EVIDENCE_A_B_2007, load_accepted_a_b_2007
from .serie_a_descent_2008_2009_acceptance import load_accepted_a_b_2008_2009
from .serie_a_descent_2010_2012_acceptance import load_accepted_a_b_2010_2012
from .serie_a_descent_2014_2017_acceptance import load_accepted_a_b_2014_2017
from .serie_a_descent_2018_acceptance import load_accepted_a_b_2018
from .serie_a_modern_placement_acceptance import load_accepted_modern_placements
from .serie_a_placement_1989_acceptance import AID as EVIDENCE_PLACEMENTS_1989, PAIR as PLACEMENTS_1989, load_accepted_1989_placements
from .serie_a_placement_1998_acceptance import AID as EVIDENCE_PLACEMENTS_1998, load_accepted_1998_placements
from .serie_a_runner_up_packet import load_documentary_accepted_runner_ups
from .sul_americana_final_acceptance import load_accepted_sul_americana_finals
from .supercopa_brasil_acceptance import load_accepted_supercopa_brasil
from .world_champion_registry_acceptance import load_canonical_world_titles

PREFIXES = {"brasileirao": "brasileirao", "libertadores": "libertadores", "copa_do_brasil": "copa_do_brasil", "sul_americana": "sul_americana", "recopa": "recopa", "supercopa": "supercopa", "relegation_a_b": "relegation_a_b", "relegation_c_d": "relegation_c_d", "relegation_b_c": "relegation_b_c",
            "world_classic": "intercontinental", "world_fifa_annual": "mundial_fifa"}
OUTCOMES = {"champion", "runner_up"}
MODERN_PLACEMENTS = {"third", "fourth"}


def _key(row):
    return row.edition_id, row.club, row.outcome


def _recognized_edition(row):
    if row.competition == "conmebol_mercosul":
        eligible = set()
        if 1992 <= row.year <= 1999:
            eligible.add(f"{CONMEBOL}:{row.year}")
        if 1998 <= row.year <= 2001:
            eligible.add(f"{MERCOSUL}:{row.year}")
        return row.edition_id in eligible
    return row.competition in PREFIXES and row.edition_id == f"{PREFIXES[row.competition]}:{row.year}"


def _recognized_outcome(row):
    if row.outcome == "semifinal":
        return recognized_semifinal(row) or recognized_group_elimination(row) or recognized_knockout_elimination(row)
    if row.competition == "relegation_a_b":
        if row.year == 1988:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_A_B_1988
        if row.year == 1989:
            return row.outcome == "relegated" and evidence_a_b_1989(row.club, row.evidence_id)
        if row.year in {1990, 1991}:
            return row.outcome == "relegated" and row.evidence_id == evidence_a_b_1990_1991(row.year)
        if row.year == 1993:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_A_B_1993
        if row.year in {1994, 1995}:
            return row.outcome == "relegated" and row.evidence_id == evidence_a_b_1994_1995(row.year)
        if row.year == 1997:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_A_B_1997
        if row.year == 1998:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_A_B_1998
        if row.year in {2001, 2002}:
            return row.outcome == "relegated" and row.evidence_id == evidence_a_b_2001_2002(row.year)
        if row.year == 2007:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_A_B_2007
        return (2003 <= row.year <= 2006 or 2008 <= row.year <= 2012 or 2014 <= row.year <= 2025) and row.outcome == "relegated"
    if row.competition == "relegation_b_c":
        if row.year == 1989:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_B_C_1989 and row.club in BC_1989_IDS
        if row.year == 1994:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_B_C_1994 and row.club in BC_1994_IDS
        if row.year == 1995:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_B_C_1995 and row.club in BC_1995_IDS
        if row.year == 1997:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_B_C_1997 and row.club in BC_1997_IDS
        if row.year == 1998:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_B_C_1998 and row.club in BC_1998_IDS
        if row.year == 2001:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_B_C_2001 and row.club in BC_2001_IDS
        if row.year == 2002:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_B_C_2002 and row.club in BC_2002_IDS
        if row.year == 2003:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_B_C_2003 and row.club in BC_2003_IDS
        if row.year == 2004:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_B_C_2004 and row.club in BC_2004_IDS
        if row.year == 2005:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_B_C_2005 and row.club in BC_2005_IDS
        if row.year == 2006:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_B_C_2006 and row.club in BC_2006_IDS
        if row.year == 2007:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_B_C_2007 and row.club in BC_2007_IDS
        if row.year == 2008:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_B_C_2008 and row.club in BC_2008_IDS
        if row.year == 2009:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_B_C_2009 and row.club in BC_2009_IDS
        if row.year == 2010:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_B_C_2010 and row.club in BC_2010_IDS
        if row.year == 2011:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_B_C_2011 and row.club in BC_2011_IDS
        if row.year == 2012:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_B_C_2012 and row.club in BC_2012_IDS
        if row.year in {2013, 2014}:
            key=f"b{row.year}"
            return row.outcome == "relegated" and row.evidence_id == LOWER_1314_ARCHIVES[key][0] and row.club in LOWER_1314_IDS[key]
        if row.year in {2016, 2017}:
            key = f"b{row.year}"
            return row.outcome == "relegated" and row.evidence_id == LOWER_1617_ARCHIVES[key][0] and row.club in LOWER_1617_IDS[key]
        if row.year == 2015:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_B_C_2015 and row.club in BC_2015_IDS
        if row.year == 2018:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_B_C_2018
        return 2019 <= row.year <= 2025 and row.outcome == "relegated"
    if row.competition == "relegation_c_d":
        if row.year == 2009:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_C_D_2009 and row.club in CD_2009_IDS
        if row.year == 2010:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_C_D_2010 and row.club in CD_2010_IDS
        if row.year == 2011:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_C_D_2011 and row.club in CD_2011_IDS
        if row.year == 2012:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_C_D_2012 and row.club in CD_2012_IDS
        if row.year == 2013:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_C_D_2013 and row.club in CD_2013_IDS
        if row.year == 2014:
            return row.outcome == "relegated" and row.evidence_id == LOWER_1314_ARCHIVES["c2014"][0] and row.club in LOWER_1314_IDS["c2014"]
        if row.year in {2016, 2017}:
            key = f"c{row.year}"
            return row.outcome == "relegated" and row.evidence_id == LOWER_1617_ARCHIVES[key][0] and row.club in LOWER_1617_IDS[key]
        if row.year == 2015:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_C_D_2015 and row.club in CD_2015_IDS
        if row.year == 2018:
            return row.outcome == "relegated" and row.evidence_id == EVIDENCE_C_D_2018
        return 2019 <= row.year <= 2025 and row.outcome == "relegated"
    if row.competition == "brasileirao" and row.year == 1989 and row.outcome in MODERN_PLACEMENTS:
        return row.evidence_id == EVIDENCE_PLACEMENTS_1989 and PLACEMENTS_1989.get(row.outcome) == row.club
    if row.competition == "brasileirao" and row.year == 1998 and row.outcome in MODERN_PLACEMENTS:
        return row.evidence_id == EVIDENCE_PLACEMENTS_1998
    return row.outcome in OUTCOMES or (
        row.competition == "brasileirao" and 2003 <= row.year <= 2025 and row.outcome in MODERN_PLACEMENTS
    )


def audit_batch(published, internal, catalogue):
    published, internal = tuple(published), tuple(internal)
    all_rows = published + internal
    for row in all_rows:
        if (row.approved is not True or not _recognized_edition(row)
                or not _recognized_outcome(row)
                or (row.competition.startswith("world_") and row.outcome != "champion") or not 1971 <= row.year <= 2025
                or row.club not in catalogue or not row.evidence_id
                or (row.competition == "brasileirao" and row.year == 1987)):
            raise ValueError("Registro fora do aceite canônico auditado")
    if any(row.competition != "brasileirao" or row.outcome != "champion" for row in published):
        raise ValueError("Escopo público deve conter apenas os campeões da Série A")
    if any(row.competition == "brasileirao" and row.outcome == "champion" for row in internal):
        raise ValueError("Campeões da Série A não entram pela trilha interna")
    if len({_key(r) for r in all_rows}) != len(all_rows):
        raise ValueError("Resultado repetido entre lotes, inclusive com evidência diferente")
    one_club_outcomes = [r for r in all_rows if r.outcome not in {"relegated", "semifinal"}]
    if len({(r.edition_id, r.outcome) for r in one_club_outcomes}) != len(one_club_outcomes):
        raise ValueError("Mais de um clube para a mesma colocação da edição")
    if len({(r.edition_id, r.club) for r in all_rows}) != len(all_rows):
        raise ValueError("Mesmo clube em colocações incompatíveis na edição")
    cup_semi = Counter(r.edition_id for r in internal if r.competition == "copa_do_brasil" and r.outcome == "semifinal")
    cup_finals = {r.edition_id: set() for r in internal if r.competition == "copa_do_brasil" and r.outcome in {"champion","runner_up"}}
    for r in internal:
        if r.edition_id in cup_finals and r.competition == "copa_do_brasil" and r.outcome in {"champion","runner_up"}:
            cup_finals[r.edition_id].add(r.outcome)
    for eid,count in cup_semi.items():
        ys = int(eid.split(":")[1])
        ids = {r.club for r in internal if r.edition_id == eid and r.outcome == "semifinal"}
        if count != 2 or ids != set(COPA_SEMIFINAL_IDS[ys]) or cup_finals.get(eid) != {"champion","runner_up"}:
            raise ValueError("Semifinais da Copa do Brasil exigem dois eliminados distintos e finalistas aceitos")
    modern_lib = {r.year for r in internal if recognized_knockout_elimination(r)}
    for y in modern_lib:
        actual = {r.club for r in internal if r.year == y and recognized_knockout_elimination(r)}
        if actual != set(LIB_KNOCKOUT_IDS[y]):
            raise ValueError("Semifinais da Libertadores exigem o conjunto de eliminados brasileiros da edição")
    champion_editions = {r.edition_id for r in published}
    if any(r.competition == "brasileirao" and r.edition_id not in champion_editions for r in internal):
        raise ValueError("Vice interno sem campeão da mesma edição na base publicada")
    descents = Counter(r.year for r in internal if r.competition == "relegation_a_b")
    expected_a_b_count = dict.fromkeys((1990, 1991, 1994, 1995, 2003), 2) | {1993: 8}
    if any(count != expected_a_b_count.get(year, 4) or f"brasileirao:{year}" not in champion_editions
           for year, count in descents.items()):
        raise ValueError("Descenso exige dois clubes em 1990, 1991, 1994, 1995 e 2003 oito clubes em 1993 ou quatro clubes nas demais edições auditadas da Série A")
    b_c = Counter(r.year for r in internal if r.competition == "relegation_b_c")
    if any(count != (len(BC_1989_IDS) if year == 1989 else 1 if year == 1995 else 2 if year in (1994, 2003) else 5 if year == 1997 else 6 if year in (1998, 2001, 2002, 2004, 2005) else 4) for year,count in b_c.items()):
        raise ValueError("Descenso B→C exige quatro clubes distintos; 1995 admite um; 1994 e 2003 admitem dois; 1989 admite o lote nominal parcial de onze; 1997 admite cinco; 1998, 2001–2002 e 2004–2005 admitem os seis documentados")
    if 1989 in b_c and {r.club for r in internal if r.competition=="relegation_b_c" and r.year==1989} != BC_1989_IDS:
        raise ValueError("Lote parcial B1989 exige o conjunto nominal documentado de onze clubes")
    if 1994 in b_c and {r.club for r in internal if r.competition=="relegation_b_c" and r.year==1994} != BC_1994_IDS:
        raise ValueError("Descenso B1994 exige Fortaleza e Tiradentes-DF")
    if 1995 in b_c and {r.club for r in internal if r.competition=="relegation_b_c" and r.year==1995} != BC_1995_IDS:
        raise ValueError("Descenso B1995 exige Democrata-GV")
    if 1997 in b_c and {r.club for r in internal if r.competition=="relegation_b_c" and r.year==1997} != BC_1997_IDS:
        raise ValueError("Descenso B1997 exige o conjunto exato de cinco clubes")
    if 1998 in b_c and {r.club for r in internal if r.competition=="relegation_b_c" and r.year==1998} != BC_1998_IDS:
        raise ValueError("Descenso B1998 exige o conjunto exato de seis clubes")
    if 2001 in b_c and {r.club for r in internal if r.competition=="relegation_b_c" and r.year==2001} != BC_2001_IDS:
        raise ValueError("Descenso B2001 exige o conjunto exato de seis clubes")
    if 2002 in b_c and {r.club for r in internal if r.competition=="relegation_b_c" and r.year==2002} != BC_2002_IDS:
        raise ValueError("Descenso B2002 exige o conjunto exato de seis clubes")
    if 2003 in b_c and {r.club for r in internal if r.competition=="relegation_b_c" and r.year==2003} != BC_2003_IDS:
        raise ValueError("Descenso B2003 exige o conjunto exato de dois clubes")
    if 2004 in b_c and {r.club for r in internal if r.competition=="relegation_b_c" and r.year==2004} != BC_2004_IDS:
        raise ValueError("Descenso B2004 exige o conjunto exato de seis clubes")
    if 2005 in b_c and {r.club for r in internal if r.competition=="relegation_b_c" and r.year==2005} != BC_2005_IDS:
        raise ValueError("Descenso B2005 exige o conjunto exato de seis clubes")
    c_d = Counter(r.year for r in internal if r.competition == "relegation_c_d")
    if any(count != (5 if year == 2013 else 4) for year,count in c_d.items()):
        raise ValueError("Descenso C→D exige quatro clubes distintos; somente 2013 admite os cinco documentados")
    if 2013 in c_d and {r.club for r in internal if r.competition == "relegation_c_d" and r.year == 2013} != CD_2013_IDS:
        raise ValueError("Exceção C2013 exige o conjunto documental exato")
    transitions = [(r.year, r.club) for r in internal if r.outcome == "relegated"]
    if len(set(transitions)) != len(transitions):
        raise ValueError("Mesmo clube com dois descensos na mesma edição")
    # Os IDs das edições são distintos, mas o clube não pode ocupar o G4 e cair
    # na mesma edição deste lote de 20 clubes.
    top = {(r.year, r.club) for r in all_rows if r.competition == "brasileirao"}
    if any((r.year, r.club) in top for r in internal if r.competition == "relegation_a_b"):
        raise ValueError("Clube não pode estar entre os quatro primeiros e cair na mesma edição")
    positions = {}
    for r in internal:
        if r.competition == "brasileirao":
            positions.setdefault(r.edition_id, set()).add(r.outcome)
    if any(roles & MODERN_PLACEMENTS and roles != MODERN_PLACEMENTS | {"runner_up"} for roles in positions.values()):
        raise ValueError("Terceiro e quarto exigem par completo e vice na mesma edição")
    return {
        "published_approved": len(published),
        "internal_approved": len(internal),
        "unique_canonical_rows": len(all_rows),
        "unique_edition_ids": len({r.edition_id for r in all_rows}),
        "internal_by_competition": dict(sorted(Counter(r.competition for r in internal).items())),
    }


def build_audit():
    root = ROOT
    clubs = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]
    ids = {club["id"] for club in clubs}
    published = load_accepted_champions(root)
    internal = list(load_documentary_accepted_runner_ups(root))
    for a, b in CUP_RANGES:
        name = f"libertadores_{a}_{b}_final_acceptance"
        loader = getattr(import_module(f".{name}", __package__),
                         f"load_documentary_accepted_libertadores_{a}_{b}")
        internal.extend(loader(root))
    internal.extend(load_documentary_accepted_libertadores_finals(root))
    internal.extend(row for load in LOADERS for row in load(root))
    overlay = load_overlay(root)
    held = {(r["edition_id"], r["outcome"]) for r in overlay}
    registered = {(r.edition_id, r.outcome) for r in internal if r.competition == "copa_do_brasil"}
    if held & registered or len(held) != len(overlay):
        raise ValueError("Sobreposição entre a trilha histórica isolada e as finais canônicas")
    recovered = tuple(load_isolated_final_results(root))
    if held != {(r.edition_id, r.outcome) for r in recovered} or len(held) != len(recovered):
        raise ValueError("A trilha datada não cobre exatamente os resultados mantidos fora do primeiro lote")
    internal.extend(recovered)
    lib_group_semis=load_accepted_libertadores_group_eliminations(root)
    internal.extend(lib_group_semis)
    lib_knockout_semis=load_accepted_libertadores_knockout_eliminations(root)
    internal.extend(lib_knockout_semis)
    copa_semis=load_accepted_copa_semifinals(root)
    internal.extend(copa_semis)
    worlds = tuple(load_canonical_world_titles(root))
    internal.extend(worlds)
    sudamericana = tuple(load_accepted_sul_americana_finals(root))
    internal.extend(sudamericana)
    recopa = tuple(load_accepted_recopa_finals(root))
    internal.extend(recopa)
    supercopa = tuple(load_accepted_supercopa_brasil(root))
    internal.extend(supercopa)
    continental = tuple(load_accepted_conmebol_mercosul_finals(root))
    internal.extend(continental)
    placements = tuple(load_accepted_modern_placements(root))
    internal.extend(placements)
    historical_1989 = load_accepted_1989_placements(root)
    internal.extend(historical_1989)
    historical_1998 = load_accepted_1998_placements(root)
    internal.extend(historical_1998)
    descents = tuple(load_accepted_recent_descents(root))
    internal.extend(descents)
    descents_2018 = load_accepted_a_b_2018(root)
    internal.extend(descents_2018)
    earlier_descents = load_accepted_a_b_2014_2017(root)
    internal.extend(earlier_descents)
    descents_2010_2012 = load_accepted_a_b_2010_2012(root)
    internal.extend(descents_2010_2012)
    descents_2008_2009 = load_accepted_a_b_2008_2009(root)
    internal.extend(descents_2008_2009)
    descents_2003_2006 = load_accepted_a_b_2003_2006(root)
    internal.extend(descents_2003_2006)
    descents_2007 = load_accepted_a_b_2007(root)
    internal.extend(descents_2007)
    descents_1998=load_accepted_a_b_1998(root)
    internal.extend(descents_1998)
    descents_1997=load_accepted_a_b_1997(root)
    internal.extend(descents_1997)
    descents_2001_2002=load_accepted_a_b_2001_2002(root)
    internal.extend(descents_2001_2002)
    descents_1994_1995=load_accepted_a_b_1994_1995(root)
    internal.extend(descents_1994_1995)
    descents_1990_1991 = load_accepted_a_b_1990_1991(root)
    internal.extend(descents_1990_1991)
    descents_1993 = load_accepted_a_b_1993(root)
    internal.extend(descents_1993)
    descents_1989 = load_accepted_a_b_1989(root)
    internal.extend(descents_1989)
    descents_1988 = load_accepted_a_b_1988(root)
    internal.extend(descents_1988)
    b_c = tuple(load_accepted_b_c_2025(root))
    internal.extend(b_c)
    b_c_2024 = tuple(load_accepted_b_c_2024(root))
    internal.extend(b_c_2024)
    b_c_2022_2023 = tuple(load_accepted_b_c_2022_2023(root))
    internal.extend(b_c_2022_2023)
    b_c_2019_2021 = tuple(load_accepted_b_c_2019_2021(root))
    internal.extend(b_c_2019_2021)
    b_c_2018 = load_accepted_b_c_2018(root)
    internal.extend(b_c_2018)
    c_d = tuple(load_accepted_c_d_2025(root))
    internal.extend(c_d)
    c_d_2024 = tuple(load_accepted_c_d_2024(root))
    internal.extend(c_d_2024)
    c_d_2022_2023 = load_accepted_c_d_2022_2023(root)
    internal.extend(c_d_2022_2023)
    c_d_2019_2021 = load_accepted_c_d_2019_2021(root)
    internal.extend(c_d_2019_2021)
    c_d_2018 = load_accepted_c_d_2018(root)
    internal.extend(c_d_2018)
    lower_2015 = load_accepted_lower_2015(root)
    internal.extend(lower_2015)
    lower_1617 = load_accepted_lower_2016_2017(root)
    internal.extend(lower_1617)
    lower_1314 = load_accepted_lower_2013_2014(root)
    internal.extend(lower_1314)
    c_d_2013=load_accepted_c_d_2013(root)
    internal.extend(c_d_2013)
    b_c_1989=load_accepted_b_c_1989(root)
    internal.extend(b_c_1989)
    b_c_1994=load_accepted_b_c_1994(root)
    internal.extend(b_c_1994)
    b_c_1995=load_accepted_b_c_1995(root)
    internal.extend(b_c_1995)
    b_c_1997=load_accepted_b_c_1997(root)
    internal.extend(b_c_1997)
    b_c_1998=load_accepted_b_c_1998(root)
    internal.extend(b_c_1998)
    b_c_2001=load_accepted_b_c_2001(root)
    internal.extend(b_c_2001)
    b_c_2002=load_accepted_b_c_2002(root)
    internal.extend(b_c_2002)
    b_c_2003=load_accepted_b_c_2003(root)
    internal.extend(b_c_2003)
    b_c_2004=load_accepted_b_c_2004(root)
    internal.extend(b_c_2004)
    b_c_2005=load_accepted_b_c_2005(root)
    internal.extend(b_c_2005)
    b_c_2006=load_accepted_b_c_2006(root)
    internal.extend(b_c_2006)
    b_c_2007=load_accepted_b_c_2007(root)
    internal.extend(b_c_2007)
    b_c_2008=load_accepted_b_c_2008(root)
    internal.extend(b_c_2008)
    b_c_2009=load_accepted_b_c_2009(root)
    internal.extend(b_c_2009)
    b_c_2010=load_accepted_b_c_2010(root)
    internal.extend(b_c_2010)
    b_c_2011=load_accepted_b_c_2011(root)
    internal.extend(b_c_2011)
    b_c_2012=load_accepted_b_c_2012(root)
    internal.extend(b_c_2012)
    c_d_2009=load_accepted_c_d_2009(root)
    internal.extend(c_d_2009)
    c_d_2010=load_accepted_c_d_2010(root)
    internal.extend(c_d_2010)
    c_d_2011=load_accepted_c_d_2011(root)
    internal.extend(c_d_2011)
    c_d_2012=load_accepted_c_d_2012(root)
    internal.extend(c_d_2012)
    report = audit_batch(published, internal, ids)
    # Observa a saída pública existente. Não gera uma saída com o lote interno.
    public = build_public_data(current_year=2026)
    observations = {(r["id"], r["champion"]["club_id"], "champion") for r in public["editions.json"]["editions"]
                    if r["champion"] is not None}
    if observations != {_key(row) for row in published} or public["manifest.json"]["approved_results"] != len(published):
        raise ValueError("A publicação diverge dos campeões homologados")
    rank = public["ranking.json"]
    if rank["ranking"] or rank["publication_authorized"] is not False:
        raise ValueError("O ensaio não autoriza ranking")
    return {**report, "recovered_historical_cup_rows": len(recovered),
            "recovered_historical_cup_editions": len({r.edition_id for r in recovered}),
            "copa_do_brasil_semifinal_rows_replayed": len(copa_semis),
            "libertadores_group_semifinal_rows_replayed": len(lib_group_semis),
            "libertadores_knockout_semifinal_rows_replayed": len(lib_knockout_semis),
            "world_documentary_rows_replayed": len(worlds),
            "sul_americana_documentary_rows_replayed": len(sudamericana),
            "recopa_documentary_rows_replayed": len(recopa),
            "supercopa_documentary_rows_replayed": len(supercopa),
            "conmebol_mercosul_documentary_rows_replayed": len(continental),
            "serie_a_modern_placement_rows_replayed": len(placements),
            "serie_a_1989_placement_rows_replayed": len(historical_1989),
            "serie_a_1998_placement_rows_replayed": len(historical_1998),
            "recent_a_b_descent_rows_replayed": len(descents),
            "a_b_2018_descent_rows_replayed": len(descents_2018),
            "a_b_2014_2017_descent_rows_replayed": len(earlier_descents),
            "a_b_2010_2012_descent_rows_replayed": len(descents_2010_2012),
            "a_b_2008_2009_descent_rows_replayed": len(descents_2008_2009),
            "a_b_2003_2006_descent_rows_replayed": len(descents_2003_2006),
            "a_b_2007_descent_rows_replayed": len(descents_2007),
            "a_b_1998_descent_rows_replayed": len(descents_1998),
            "a_b_1997_descent_rows_replayed": len(descents_1997),
            "a_b_2001_2002_descent_rows_replayed": len(descents_2001_2002),
            "a_b_1994_1995_descent_rows_replayed": len(descents_1994_1995),
            "a_b_1990_1991_descent_rows_replayed": len(descents_1990_1991),
            "a_b_1993_descent_rows_replayed": len(descents_1993),
            "a_b_1989_descent_rows_replayed": len(descents_1989),
            "a_b_1988_descent_rows_replayed": len(descents_1988),
            "b_c_2025_descent_rows_replayed": len(b_c),
            "b_c_2024_descent_rows_replayed": len(b_c_2024),
            "b_c_2022_2023_descent_rows_replayed": len(b_c_2022_2023),
            "b_c_2019_2021_descent_rows_replayed": len(b_c_2019_2021),
            "b_c_2018_descent_rows_replayed": len(b_c_2018),
            "c_d_2025_descent_rows_replayed": len(c_d),
            "c_d_2024_descent_rows_replayed": len(c_d_2024),
            "c_d_2022_2023_descent_rows_replayed": len(c_d_2022_2023),
            "c_d_2019_2021_descent_rows_replayed": len(c_d_2019_2021),
            "c_d_2018_descent_rows_replayed": len(c_d_2018),
            "b_c_2015_descent_rows_replayed": sum(r.competition == "relegation_b_c" for r in lower_2015),
            "c_d_2015_descent_rows_replayed": sum(r.competition == "relegation_c_d" for r in lower_2015),
            "b_c_2016_2017_descent_rows_replayed": sum(r.competition == "relegation_b_c" for r in lower_1617),
            "c_d_2016_2017_descent_rows_replayed": sum(r.competition == "relegation_c_d" for r in lower_1617),
            "b_c_2013_2014_descent_rows_replayed": sum(r.competition == "relegation_b_c" for r in lower_1314),
            "c_d_2014_descent_rows_replayed": sum(r.competition == "relegation_c_d" for r in lower_1314),
            "c_d_2013_descent_rows_replayed": len(c_d_2013),
            "b_c_1989_named_descent_rows_replayed": len(b_c_1989),
            "b_c_1994_descent_rows_replayed": len(b_c_1994),
            "b_c_1995_descent_rows_replayed": len(b_c_1995),
            "b_c_1997_descent_rows_replayed": len(b_c_1997),
            "b_c_1998_descent_rows_replayed": len(b_c_1998),
            "b_c_2001_descent_rows_replayed": len(b_c_2001),
            "b_c_2002_descent_rows_replayed": len(b_c_2002),
            "b_c_2003_descent_rows_replayed": len(b_c_2003),
            "b_c_2004_descent_rows_replayed": len(b_c_2004),
            "b_c_2005_descent_rows_replayed": len(b_c_2005),
            "b_c_2006_descent_rows_replayed": len(b_c_2006),
            "b_c_2007_descent_rows_replayed": len(b_c_2007),
            "b_c_2008_descent_rows_replayed": len(b_c_2008),
            "b_c_2009_descent_rows_replayed": len(b_c_2009),
            "b_c_2010_descent_rows_replayed": len(b_c_2010),
            "b_c_2011_descent_rows_replayed": len(b_c_2011),
            "b_c_2012_descent_rows_replayed": len(b_c_2012),
            "c_d_2009_descent_rows_replayed": len(c_d_2009),
            "c_d_2010_descent_rows_replayed": len(c_d_2010),
            "c_d_2011_descent_rows_replayed": len(c_d_2011),
            "c_d_2012_descent_rows_replayed": len(c_d_2012),
            "new_public_approvals": 0, "ranking_authorized": False}


if __name__ == "__main__":
    print(json.dumps(build_audit(), ensure_ascii=False, indent=2))
