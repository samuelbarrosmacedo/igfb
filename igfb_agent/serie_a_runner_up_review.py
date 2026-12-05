"""Confronta propostas de vice da Série A, sem homologar resultados."""
from collections import Counter
import json
import re
import unicodedata
from pathlib import Path
from zipfile import ZipFile
from .serie_a_standings_review import ARCHIVE, ROOT, _Text, build_review

ALIASES = {"atletico": "atletico_mg", "atletico-mg": "atletico_mg", "atletico-pr": "athletico_pr", "sao paulo": "sao_paulo", "vasco da gama": "vasco"}
ANCHORS = {
    1985: ("bangu", r"^2-Bangu\s+31\b"),
    1991: ("bragantino", r"^2-Bragantino\s+23\b"),
    1993: ("vitoria", r"^2-Vitória\s+24\b"),
    1996: ("portuguesa", r"^2\.Portuguesa\s+29\b"),
    2000: ("sao_caetano", r"^2º São Caetano \(SP\)\s*$"),
    2001: ("sao_caetano", r"^Atlético-PR\s+4-2\s+1-0\s+São Caetano\b"),
}


def _club_id(name):
    base = unicodedata.normalize("NFKD", re.sub(r"/(?:MG|RJ|SP)$", "", name))
    base = "".join(c for c in base if not unicodedata.combining(c)).casefold()
    return ALIASES.get(base, base)



FINAL_TABLE_YEARS = [1971,1972,1973,1974,1975,1976,1977,1978,1979,1980,1981,1982,1983,1984,1986,1988,1989,1990,1992,1994,1995,2004,2010]
FINAL_SERIES = {
    1997: ("palmeiras", "Final [Dec 14,21]", (r"^Palmeiras\s+0-0 Vasco$", r"^Vasco\s+0-0 Palmeiras$", r"^Vasco champions due to better season record\.$")),
    1998: ("cruzeiro", "Final", (r"^Cruzeiro\s+2-2 Corinthians$", r"^Corinthians\s+1-1 Cruzeiro$", r"^Corinthians\s+2-0 Cruzeiro$", r"^Corinthians champions of Brazil 1998\.$")),
    1999: ("atletico_mg", "Final", (r"^Atlético/MG\s+3-2 Corinthians$", r"^Corinthians\s+2-0 Atlético/MG$", r"^Corinthians\s+0-0 Atlético/MG$", r"^Corinthians champions of Brazil 1999\.$")),
    2002: ("corinthians", "Finals", (r"^Santos\s+2-0\s+3-2\s+Corinthians$", r"^Santos FC are the 2002 Brazilian champions\.?$")),
}
# Consultado em 05/12/2026; o original RSSSF arquivado é parcial em ambas.
CBF_FINAL_CHECKS = {2019: "santos", 2021: "flamengo"}
CBF_FINAL_URL = "https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/{}"


def _archive_lines(archive, year):
    raw = archive.read(f"br{year}.bin")
    try:
        decoded = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        decoded = raw.decode("latin-1")
    parser = _Text()
    parser.feed(decoded)
    parser.close()
    return [line.strip() for line in "".join(parser.parts).splitlines() if line.strip()]


def _read_final_table(lines, year):
    header = {
        1975: ("Table",), 1979: ("Final Table", "Table", "Champion"),
        1986: ("Final Table", "Participants of the Main Tournament (First Level)"),
        2004: ("Table",), 2010: ("Table:",),
    }.get(year, ("Final Table",))
    possible = set()
    for i in range(len(lines) - len(header) - 1):
        if tuple(lines[i:i + len(header)]) != header:
            continue
        i += len(header)
        if not re.match(r"^1[.-]\s*.+?\s+\d", lines[i]):
            continue
        if year == 1975 and not re.match(r"^1-Internacional\s+30\b", lines[i]):
            continue
        j = i + (2 if year == 1979 and lines[i + 1] == "Runner-Up" else 1)
        candidate = re.match(r"^2[.-]\s*(.+?)\s{2,}\d", lines[j]) if j < len(lines) else None
        if candidate:
            possible.add(_club_id(candidate.group(1)))
    if len(possible) != 1:
        raise ValueError(f"Classificação final ausente ou ambígua em {year}")
    return next(iter(possible))


def _verify_final_series(lines, year, header, patterns):
    for i, line in enumerate(lines):
        if line == header:
            block = iter(lines[i + 1:i + 35])
            if all(any(re.search(pattern, item) for item in block) for pattern in patterns):
                return
    raise ValueError(f"Série final não demonstrada no original de {year}")


def compare_candidates(root=ROOT):
    root = Path(root)
    ledger = json.loads((root / "config/serie_a_runner_up_candidates.json").read_text())
    if ledger["schema_version"] != 1 or ledger["ranking_authorized"] is not False:
        raise ValueError("Escopo documental obrigatório")
    rows = ledger["rows"]
    clubs = {c["id"] for c in json.loads((root / "config/observatory.json").read_text())["clubs"]}
    if [r["year"] for r in rows] != list(range(1971, 2026)):
        raise ValueError("Calendário de vices inválido")
    for r in rows:
        state = (None, "disputed") if r["year"] == 1987 else (r["club_id"], "candidate_requires_review")
        if (r["club_id"], r["status"]) != state or (
                r["year"] != 1987 and r["club_id"] not in clubs) or (
                r["evidence_id"] != f'rsssf-a-{r["year"]}'):
            raise ValueError("Clube, evidência ou estado fora da fila")
    # A revisão de tabelas verifica o inventário e todos os SHA-256 do acervo.
    tables = build_review(root, include_cbf=False)["tables"]
    checked = {t["year"]: (_club_id(t["rows"][1]["source_club"]), "complete_table") for t in tables}
    with ZipFile(root / ARCHIVE) as archive:
        for year, (club, pattern) in ANCHORS.items():
            if not any(re.search(pattern, line) for line in _archive_lines(archive, year)):
                raise ValueError(f"Âncora ausente no original de {year}")
            checked[year] = club, "reviewed_archive_anchor"
        for year in FINAL_TABLE_YEARS:
            checked[year] = _read_final_table(_archive_lines(archive, year), year), "final_archive_table"
        for year, (club, header, patterns) in FINAL_SERIES.items():
            _verify_final_series(_archive_lines(archive, year), year, header, patterns)
            checked[year] = club, "final_archive_series"
    if set(checked) & set(CBF_FINAL_CHECKS):
        raise ValueError("Revisão institucional não deve duplicar confronto arquivado")
    for r in rows:
        if r["year"] in checked and r["club_id"] != checked[r["year"]][0]:
            raise ValueError(f'Candidato e original divergem: {r["year"]}')
        if r["year"] in CBF_FINAL_CHECKS and r["club_id"] != CBF_FINAL_CHECKS[r["year"]]:
            raise ValueError(f'Candidato e classificação CBF divergem: {r["year"]}')
    out = [{**r, "approved": False,
            "archive_check": checked.get(r["year"], (None, "pending"))[1],
            "institutional_url": CBF_FINAL_URL.format(r["year"]) if r["year"] in CBF_FINAL_CHECKS else None} for r in rows]
    return {"rows": out, "archive_checks": dict(Counter(r["archive_check"] for r in out)),
            "archived_for_review": len(checked), "institutional_only_reviews": len(CBF_FINAL_CHECKS),
            "confirmed_for_review": len(checked) + len(CBF_FINAL_CHECKS),
            "approved_results": 0, "ranking_authorized": False}


if __name__ == "__main__":
    print(json.dumps(compare_candidates(), indent=2, ensure_ascii=False))
