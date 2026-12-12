"""Reconstituição documental de 2013 para pesquisa; não atribui descenso."""
import argparse
import json
import re
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from .serie_a_standings_review import ARCHIVE, ROOT, _Text, parse_table

MEMBER = "br2013.bin"
ORIGINAL_SHA256 = "d7631d3a9ab62bd27d96772e8d56f35875a372cfe1b51be7f1ab646548d1a9de"
CBF_MATCH_122 = "https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-b/2013/fluminense-x-flamengo/800433"
CBF_2014 = {
    "Portuguesa": ("Série B", "https://www.cbf.com.br/futebol-brasileiro/jogos/undefined/portuguesa-x-vasco-da-gama/802807"),
    "Fluminense": ("Série A", "https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-a/2014/fluminense-x-figueirense/802137?view=escala-de-arbitros"),
}
STJ_THEME = "https://processo.stj.jus.br/repetitivos/temas_repetitivos/pesquisa.jsp?cod_tema_final=794&cod_tema_inicial=794&novaConsulta=true&tipo_pesquisa=T"
STJ_RETROSPECTIVE = "https://www.stj.jus.br/sites/portalp/Paginas/Comunicacao/Noticias-antigas/2018/2018-06-10_06-57_Dos-campos-aos-tribunais-o-futebol-sob-a-otica-do-STJ.aspx"
# Fontes primárias conferidas nas páginas indicadas; os PDFs não são redistribuídos.
STJD_CASES = (
    ("Portuguesa", "320/2013", "acordao", 1, None,
     "f474fb9801e6b1cef89871b083cb4981", "fb3e7b22aace60ad3f04ee65f35dcf32743234ac377f7f74cf559cc6061e4abf"),
    ("Flamengo", "319/2013", "relatorio_e_voto_do_relator", 6, 32,
     "9e220f2bf43492208cc6f8989c8a7f81", "3575ba9b5bcc8933ae7adddb031bd116e7bcbe29234d84777a96dbca5226294c"),
)
CBF_MATCH_372 = "https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-a/2013/flamengo-x-cruzeiro-esporte-clube/800688?view=escalacao"
ROUND = re.compile(r"Round (\d+)")
MATCH = re.compile(r"^(.+?)\s{2,}(\d+)-(\d+)\s{2,}(.+?)(?:\s{2,}\[.+\])?$")
CORRECTION_KEY = (13, "Fluminense", "Flamengo")
RAW_SCORE, CBF_SCORE = (3, 2), (2, 3)
EXPECTED_DEDUCTIONS = {"Flamengo": -4, "Portuguesa": -4}


def _read_fixtures(raw, clubs):
    parser = _Text()
    try:
        parser.feed(raw.decode("utf-8-sig"))
    except UnicodeDecodeError:
        parser.feed(raw.decode("latin-1"))
    parser.close()
    fixtures, rounds, round_clubs, pairs = [], [], set(), set()
    current_round = None
    for raw_line in "".join(parser.parts).splitlines():
        line = raw_line.strip()
        round_match = ROUND.fullmatch(line)
        if round_match:
            if current_round is not None and round_clubs != clubs:
                raise ValueError(f"Rodada incompleta: {current_round}")
            current_round = int(round_match.group(1))
            rounds.append(current_round)
            round_clubs = set()
            continue
        if current_round is None:
            continue
        if line == "Table:":
            break
        match = MATCH.fullmatch(line)
        if not match:
            continue
        home, h, a, away = match.groups()
        if home not in clubs or away not in clubs or home == away:
            raise ValueError(f"Identidade inválida em jogo de {current_round}")
        if (home, away) in pairs or {home, away} & round_clubs:
            raise ValueError(f"Jogo ou clube repetido na rodada {current_round}")
        pairs.add((home, away))
        round_clubs.update((home, away))
        fixtures.append((current_round, home, away, int(h), int(a)))
    if (rounds != list(range(1, 39)) or round_clubs != clubs or len(fixtures) != 380
            or pairs != {(a, b) for a in clubs for b in clubs if a != b}):
        raise ValueError("Calendário não contém os 380 confrontos em ambos os mandos")
    return fixtures


def _apply_verified_correction(fixtures):
    matching = [i for i, f in enumerate(fixtures) if f[:3] == CORRECTION_KEY]
    if len(matching) != 1 or fixtures[matching[0]][3:] != RAW_SCORE:
        raise ValueError("A divergência arquivada da rodada 13 não corresponde ao registro revisado")
    result = list(fixtures)
    result[matching[0]] = (*CORRECTION_KEY, *CBF_SCORE)
    return result


def _totals(fixtures, clubs):
    tally = {club: Counter() for club in clubs}
    for _, home, away, h, a in fixtures:
        for club, gf, ga in [(home, h, a), (away, a, h)]:
            record = tally[club]
            record["played"] += 1
            record["goals_for"] += gf
            record["goals_against"] += ga
            record["wins" if gf > ga else "draws" if gf == ga else "losses"] += 1
    return tally


def build_administrative_review(root=ROOT):
    with ZipFile(Path(root) / ARCHIVE) as bundle:
        raw = bundle.read(MEMBER)
    digest = sha256(raw).hexdigest()
    if digest != ORIGINAL_SHA256:
        raise ValueError("Original de 2013 difere do SHA-256 revisado")
    standings = {r.source_club: r for r in parse_table(raw, 2013)}
    clubs = set(standings)
    fixtures = _read_fixtures(raw, clubs)
    uncorrected = _totals(fixtures, clubs)
    corrected = _totals(_apply_verified_correction(fixtures), clubs)
    fields = ("played", "wins", "draws", "losses", "goals_for", "goals_against")
    mismatch = lambda totals, club: any(
        getattr(standings[club], field) != totals[club][field] for field in fields
    )
    before = sorted(club for club in clubs if mismatch(uncorrected, club))
    if before != ["Flamengo", "Fluminense"] or any(mismatch(corrected, club) for club in clubs):
        raise ValueError("A reconciliação não isola exatamente a divergência documentada")
    points_from_matches = {club: 3 * corrected[club]["wins"] + corrected[club]["draws"] for club in clubs}
    differences = {club: standings[club].points - p for club, p in points_from_matches.items()
                   if standings[club].points != p}
    if differences != EXPECTED_DEDUCTIONS:
        raise ValueError("As diferenças de pontos não coincidem com as sanções de 2013")
    case_match = (38, "Flamengo", "Cruzeiro", 1, 1)
    if fixtures.count(case_match) != 1:
        raise ValueError("O jogo 372 não corresponde ao jogo da rodada 38 reconciliado")
    return {
        "year": 2013, "status": "documentary_research_only",
        "archive_member": MEMBER, "archive_sha256": digest,
        "matches_reconciled": len(fixtures), "clubs_reconciled": len(clubs),
        "archive_raw_mismatches": before,
        "in_memory_correction": {
            "round": 13, "home": "Fluminense", "away": "Flamengo",
            "archive_score": list(RAW_SCORE), "cbf_score": list(CBF_SCORE),
            "cbf_match_number": 122, "source_url": CBF_MATCH_122,
        },
        "points_views": [{
            "club": club, "points_from_match_results": points_from_matches[club],
            "points_in_archived_final_table": standings[club].points,
            "documented_deduction": differences.get(club, 0),
        } for club in ("Flamengo", "Portuguesa", "Fluminense")],
        "sanction_evidence": [STJ_THEME, STJ_RETROSPECTIVE],
        "primary_sanction_documents": [
            {"club": club, "process": process, "document_type": document_type,
             "penalty_page": page, "appeal_vote_page": vote_page,
             "source_url": f"https://conteudo.cbf.com.br/cdn/stjd/acordao/{file_id}.pdf",
             "sha256": digest, "deduction": differences[club]}
            for club, process, document_type, page, vote_page, file_id, digest in STJD_CASES
        ],
        "flamengo_case_round_discrepancy": {
            "process": "319/2013", "complaint_report_page": 2, "mentioned_round": 39,
            "cbf_round": case_match[0], "cbf_match_number": 372,
            "cbf_score": list(case_match[3:]), "source_url": CBF_MATCH_372,
            "calendar_changed": False,
        },
        "observed_2014_divisions": {club: {"division": division, "source_url": url}
                                    for club, (division, url) in CBF_2014.items()},
        "counterfactual_standings": None, "relegation_decisions": [],
        "approved_results": 0, "ranking_authorized": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    print(json.dumps(build_administrative_review(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
