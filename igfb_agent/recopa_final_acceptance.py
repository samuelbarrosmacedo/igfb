"""Aceite documental interno da Recopa. Não alimenta a pontuação."""
from collections import Counter
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re

from .decisions import Decision, materialize_approved
from .recopa_finals_documentary import RSSSF, build_recopa_finals
from .recopa_historical_documentary import build_historical_recopa
from .registry import Edition, Evidence

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = "docs/evidence/rsssf-recopa-finais.bin"
DIGEST = "531e6a71ffccfbd49ded72b45a603fa57e02ff6aebc40b8d3f9ad4736f3c364d"
EVIDENCE_ID = Path(ARCHIVE).stem
AFA = "https://www.afa.com.ar/11138/posts/historial-de-la-recopa-sudamericana-que-conquisto-el-club-atletico-lanus-de-argentina"
BRAZIL = {
    "Atlético Mineiro": "atletico_mg", "Athletico Paranaense": "athletico_pr",
    "Botafogo": "botafogo", "Chapecoense": "chapecoense", "Corinthians": "corinthians",
    "Cruzeiro": "cruzeiro", "Flamengo": "flamengo", "Fluminense": "fluminense",
    "Grêmio": "gremio", "Internacional": "internacional", "Palmeiras": "palmeiras",
    "Santos": "santos", "São Paulo": "sao_paulo",
}
ALIASES = {
    "São Paolo": "São Paulo", "Atl. Nacional Medellín": "Atlético Nacional",
    "LDU de Quito": "LDU Quito", "Estudiantes (La Plata)": "Estudiantes de La Plata",
    "Estudiantes (LP)": "Estudiantes de La Plata", "San Lorenzo de Almagro": "San Lorenzo",
    "Indep. Santa Fe": "Independiente Santa Fe", "Indep. del Valle": "Independiente del Valle",
}
YEAR = re.compile(r"^(\d{4}) (.+)$")


def parse_cycles(raw):
    blocks = re.findall(r"<pre[^>]*>(.*?)</pre>", raw.decode("latin-1"), re.I | re.S)
    lines = [[" ".join(unescape(re.sub(r"<[^>]+>", "", line)).split())
              for line in block.splitlines()] for block in blocks]
    finals = [block for block in lines if "1988 Nacional 1-0 Racing Club" in block]
    if len(finals) != 1:
        raise ValueError("Resumo de finais ausente ou duplicado")
    groups, cycle, gap = {}, None, False
    for line in finals[0]:
        if not line:
            continue
        if line == "win fin":
            break
        if line == "1998-2001 not played":
            if gap or cycle != 1997:
                raise ValueError("Pausa de ciclos deslocada ou duplicada")
            gap, cycle = True, None
            continue
        m = YEAR.fullmatch(line)
        if m:
            cycle = int(m[1])
            if cycle in groups:
                raise ValueError(f"Ciclo duplicado: {cycle}")
            groups[cycle] = [m[2]]
        elif cycle is not None:
            groups[cycle].append(line)
        else:
            raise ValueError(f"Linha sem ciclo: {line}")
    if not gap:
        raise ValueError("Pausa de ciclos ausente")
    return groups


def orient_match(line, winner, runner):
    names = {winner: winner, runner: runner,
             **{a: t for a, t in ALIASES.items() if t in (winner, runner)}}
    matches = []
    for home, home_team in names.items():
        for away, away_team in names.items():
            if home_team == away_team:
                continue
            m = re.fullmatch(re.escape(home) + r" (\d+)-(\d+) " + re.escape(away)
                             + r"(?P<notes>(?: .*)?)", line)
            if m and (not m["notes"] or re.fullmatch(
                    r" (?:aet(?:,)?(?: )?)?(?:\d+-\d+ pen(?: )?)?(?:\([^()]*\))?", m["notes"])):
                score = tuple(map(int, m.groups()[:2]))
                p = re.search(r"(\d+)-(\d+) pen\b", m["notes"])
                penalties = tuple(map(int, p.groups())) if p else None
                if home_team != winner:
                    score = score[::-1]
                    penalties = penalties[::-1] if penalties else None
                matches.append((score, penalties))
    if len(matches) != 1:
        raise ValueError(f"Placar ou identidade ambígua: {line}")
    return matches[0]


def reconcile(raw, historical, modern, catalog):
    for report in (historical, modern):
        if report["approved_results"] != 0 or report["ranking_authorized"] is not False:
            raise ValueError("Aceite ou publicação inesperados na trilha documental")
    groups = parse_cycles(raw)
    award = historical["awarded_edition"]
    if (award["afa_label"], award["rsssf_label"], award["champion"], award["runner_up"],
            award["played_year"], award["legs"], award["penalties"], award["aggregate"], award["resolution"]
        ) != (1991, 1990, "Olimpia", None, None, (), None, None, "dual_winner_no_final") or groups.pop(1990, None) != [
            "Olimpia Asunción (as winner of Copa Libertadores and Supercopa)"]:
        raise ValueError("O título atribuído em 1991 não pode ter partidas, placar ou vice")
    if groups.pop(2025, None) != ["Lanús 1-0 Flamengo (19/2/26)", "Flamengo 2-3 Lanús aet (26/2/26)"]:
        raise ValueError("Limite do recorte 2025 precisa excluir a edição disputada em 2026")
    rows = [(
        e["afa_label"], e["rsssf_label"], e["played_year"], e["champion"], e["runner_up"],
        e["legs"], e["penalties"], (e["source"],)) for e in historical["played_editions"]]
    rows.extend((e["year"], e["rsssf_label"], e["year"], e["champion"], e["runner_up"],
                 (e["first_leg"],) + ((e["return_leg"],) if e["return_leg"] is not None else ()),
                 e["penalties"], e["sources"]) for e in modern["editions"])
    scope = (set(range(1989, 1999)) - {1991}) | set(range(2003, 2026))
    if len(rows) != 32 or {e[0] for e in rows} != scope or {e[1] for e in rows} != set(groups):
        raise ValueError("Cobertura de ciclos incompleta ou duplicada")
    clubs = {c["id"]: c for c in catalog["clubs"]}
    claims, games = [], 0
    for year, cycle, played, winner, runner, legs, pens, sources in rows:
        if cycle != year - 1 or played != (1999 if year == 1998 else year) or not sources:
            raise ValueError(f"Ano de edição, ciclo, disputa ou fonte incoerente: {year}")
        if year == 1998 and not re.search(rb'href="mercosur99\.html">1997</a>\s+Cruzeiro', raw):
            raise ValueError("Os jogos da edição de 1998 também pertencem à Mercosul de 1999")
        matches = tuple(orient_match(line, winner, runner) for line in groups[cycle])
        if matches != tuple(zip(legs, [None] * (len(legs) - 1) + [pens])):
            raise ValueError(f"Pernas ou pênaltis divergem do acervo: {year}")
        games += len(matches)
        for club_name, outcome in ((winner, "champion"), (runner, "runner_up")):
            if club_name in BRAZIL:
                cid = BRAZIL[club_name]
                if cid not in clubs or not clubs[cid].get("state"):
                    raise ValueError(f"Falta identidade brasileira: {club_name}")
                claims.append((year, cid, outcome, sources))
    modern_claims = {(r["year"], r["club_id"], r["placing"]) for r in modern["brazilian_results"]}
    if len(modern_claims) != 18 or len(modern["brazilian_results"]) != 18 or modern_claims != {
            (y, c, o) for y, c, o, _ in claims if y >= 2003}:
        raise ValueError("Resultados brasileiros da exibição não reconciliados")
    if games != 56 or Counter(o for _, _, o, _ in claims) != {"champion": 13, "runner_up": 12}:
        raise ValueError("Cobertura incompleta de jogos ou resultados brasileiros")
    return claims


def load_accepted_recopa_finals(root=ROOT):
    root = Path(root)
    raw = (root / ARCHIVE).read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Hash do acervo RSSSF da Recopa diverge")
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    claims = reconcile(raw, build_historical_recopa(), build_recopa_finals(), catalog)
    editions = [Edition(f"recopa:{y}", "recopa", y, "CONMEBOL") for y in sorted({r[0] for r in claims})]
    decisions = [
        Decision(f"recopa-final-{y}-{role}-documental-v1", f"recopa:{y}", club, role,
                 EVIDENCE_ID, "igfb:validacao-documental-v1", "2026-12-12T13:30:00Z",
                 f"Acervo RSSSF e confirmação institucional: {AFA}; " + "; ".join(sources))
        for y, club, role, sources in claims
    ]
    return materialize_approved(decisions, editions, [Evidence(EVIDENCE_ID, RSSSF, DIGEST, "historical_archive")],
                                archive_root=(root / ARCHIVE).parent)
