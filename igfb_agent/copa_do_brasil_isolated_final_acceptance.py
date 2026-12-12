"""Reproduz o aceite interno canônico de seis finais antes isoladas."""
from hashlib import sha256
from html import unescape
import re
from pathlib import Path

from .copa_do_brasil_catalog_crosswalk import build_crosswalk
from .copa_do_brasil_historical_final_review import COMPETITION, ROOT, build_review
from .copa_do_brasil_historical_result_overlay import load_overlay
from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence

# Primeiro o campeão, depois o vice. Mantém a grafia na edição datada.
SOURCES = {
    1990: ("Flamengo", "Goiás", "26fe47e65642a2323be47f6026d98aee6881a9ba3edcae9e0b8998b6d03c4668"),
    1991: ("Criciúma", "Grêmio", "be5c02230269c82a067a1910b87428c2c0c8e6eead9e9ba145a4e662beaf12a9"),
    2002: ("Corinthians", "Brasiliense", "d3e00e6da945618fdc3f1749f81b4da097d7c6b418da58c106fcbffdaadd0ac1"),
    2004: ("Santo André", "Flamengo", "defe9042ce98117ca9887f1558c2b92ce0cd6737d3af13b730b488a2f1c6426e"),
    2005: ("Paulista", "Fluminense", "bb85dfead0594b27bffdcd64f0f50c5c8978e1dbcb0ef3d4cba8044416cd43f4"),
    2007: ("Fluminense", "Figueirense", "f3df7aba010ae95763f4e678b5f026957f6156e0189f3ba095c74928d344a2de"),
}
SOURCE_URL = "https://rsssfbrasil.com/tablesae/cbr{}.htm"


def dated_final(raw, year, *, expected_digest=None):
    champion, runner, digest = SOURCES[year]
    if sha256(raw).hexdigest() != (digest if expected_digest is None else expected_digest):
        raise ValueError(f"Hash do acervo datado diverge: {year}")
    plain = unescape(re.sub(r"<[^>]*>", " ", raw.decode("latin-1")))
    lines = [" ".join(s.split()) for s in plain.splitlines()]
    body = "\n".join(lines)
    if not re.search(r"free to copy this document in whole or part provided that\s+proper acknowledgement is given to the authors?\b", body, re.I):
        raise ValueError(f"Permissão ou atribuição do acervo ausente: {year}")
    marker = re.compile(r"^final(?:\s*\([\d/ ]+to[\d/ ]+\))?$", re.I)
    starts = [i for i, line in enumerate(lines) if marker.fullmatch(line)]
    if len(starts) != 1:
        raise ValueError(f"Seção final ausente ou ambígua: {year}")
    final = "\n".join(lines[starts[0]+1:])
    names = f"({re.escape(champion)}|{re.escape(runner)})"
    if year < 2000:
        pattern = rf"^(\d\d)/(\d\d)/{year} {names} (\d+)-(\d+) {names}$"
        matches = re.findall(pattern, final, re.M)
        if len(matches) != 2 or {home for _, _, home, *_ in matches} != {champion, runner}:
            raise ValueError(f"Acervo não contém as duas partidas: {year}")
        rows = []
        for day, month, home, a, b, away in matches:
            if home == away:
                raise ValueError(f"Finalista repetido como adversário: {year}")
            scores = (int(a), int(b))
            rows.append((f"{year}-{month}-{day}", scores if home == champion else scores[::-1]))
        return tuple(rows)
    pattern = (rf"^{re.escape(champion)} - {re.escape(runner)} "
               r"(\d+)-(\d+) \((\d\d)/(\d\d)\) (\d+)-(\d+) \((\d\d)/(\d\d)\)(?:\s|$)")
    matches = re.findall(pattern, final, re.M)
    if len(matches) != 1:
        raise ValueError(f"Acervo não contém uma final datada inequívoca: {year}")
    a, b, day1, month1, c, d, day2, month2 = matches[0]
    return ((f"{year}-{month1}-{day1}", (int(a), int(b))),
            (f"{year}-{month2}-{day2}", (int(c), int(d))))


def evidence_for(year):
    return Evidence(f"rsssf-copa-do-brasil-{year}-original", SOURCE_URL.format(year), SOURCES[year][2], "historical_archive")


def load_isolated_final_results(root=ROOT):
    """Retorna os 12 registros em memória, sem alterar a exportação pública."""
    root = Path(root)
    archive = root / "docs/evidence"
    editions = {e["edition_id"]: e for e in build_review(root=root)["editions"]}
    overlay = load_overlay(root)
    crosswalk = {(r["edition_id"],r["outcome"]):r for r in build_crosswalk(root)}
    results, used = [], set()
    for eid, edition in editions.items():
        year = edition["year"]
        evidence = evidence_for(year)
        dates_scores = tuple((leg["played_on"], tuple(leg["score_home_away"][::1 if leg["home"] == "champion" else -1]))
                             for leg in edition["final"]["legs"])
        if dated_final((archive / f"{evidence.evidence_id}.bin").read_bytes(), year) != dates_scores:
            raise ValueError(f"Datas ou placares divergem do dossiê institucional: {year}")
        side = [r for r in overlay if r["edition_id"] == eid]
        ids, roles = set(), set()
        for r in side:
            role = r["outcome"]
            cid = r["catalog_club_id"]
            if cid is None:
                match = crosswalk.get((eid, role))
                if match is None or match["identity_only"] is not True or match["club_id"] != r["historical_identity_id"]:
                    raise ValueError(f"Identidade não reconciliada na edição: {eid}/{role}")
                cid = match["club_id"]
                used.add((eid,role))
            if cid in ids or role in roles:
                raise ValueError(f"Resultado ou finalista repetido: {eid}/{role}")
            ids.add(cid)
            roles.add(role)
            results.append(Decision(f"copa-do-brasil-final-{year}-{role}-datado-v1", eid,
                                    cid, role, evidence.evidence_id, "igfb:validacao-documental-v1",
                                    "2026-12-12T12:00:00Z",
                                    f"Acervo datado, dossiê institucional e identidade por edição conciliados. "
                                    f"Fonte institucional: {edition['evidence']['cbf_url']}"))
        if roles != {"champion","runner_up"}:
            raise ValueError(f"Faltou participante da final: {eid}")
    if len(results) != 12 or used != set(crosswalk):
        raise ValueError("Lote isolado incompleto")
    return materialize_approved(results, [Edition(eid, COMPETITION, e["year"], "CBF") for eid, e in editions.items()],
                                [evidence_for(y) for y in SOURCES], archive_root=archive)
