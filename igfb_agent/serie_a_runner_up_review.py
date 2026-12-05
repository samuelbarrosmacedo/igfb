"""Confronta propostas de vice da Série A, sem homologar resultados."""
from collections import Counter
import json
import re
import unicodedata
from pathlib import Path
from zipfile import ZipFile
from .serie_a_standings_review import ARCHIVE, ROOT, _Text, build_review

ALIASES = {"atletico": "atletico_mg", "sao paulo": "sao_paulo", "vasco da gama": "vasco"}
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
    tables = build_review(root)["tables"]
    checked = {t["year"]: (_club_id(t["rows"][1]["source_club"]), "complete_table") for t in tables}
    with ZipFile(root / ARCHIVE) as archive:
        for year, (club, pattern) in ANCHORS.items():
            raw = archive.read(f"br{year}.bin")
            try:
                decoded = raw.decode("utf-8-sig")
            except UnicodeDecodeError:
                decoded = raw.decode("latin-1")
            parser = _Text()
            parser.feed(decoded)
            parser.close()
            if not any(re.search(pattern, line.strip()) for line in "".join(parser.parts).splitlines()):
                raise ValueError(f"Âncora ausente no original de {year}")
            checked[year] = club, "reviewed_archive_anchor"
    for r in rows:
        if r["year"] in checked and r["club_id"] != checked[r["year"]][0]:
            raise ValueError(f'Candidato e original divergem: {r["year"]}')
    out = [{**r, "approved": False,
            "archive_check": checked.get(r["year"], (None, "pending"))[1]} for r in rows]
    return {"rows": out, "archive_checks": dict(Counter(r["archive_check"] for r in out)),
            "confirmed_for_review": len(checked), "approved_results": 0, "ranking_authorized": False}


if __name__ == "__main__":
    print(json.dumps(compare_candidates(), indent=2, ensure_ascii=False))
