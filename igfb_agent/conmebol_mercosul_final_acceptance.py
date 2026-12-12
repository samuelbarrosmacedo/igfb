"""Aceite interno das Copas CONMEBOL e Mercosul; não consulta nem publica online."""
from html import unescape
import json
from pathlib import Path
import re

from .conmebol_mercosul_documentary import CONMEBOL, MERCOSUL, build_conmebol_mercosul
from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence

ARCHIVES = {
    CONMEBOL: ("conmebol.html", "1dfd4c6f2dbd6e07c229c49ffe25c15a8c4bf1a90a648aae78bfebafb6f3189b"),
    MERCOSUL: ("mercosur.html", "3ddb28b61fd228d9308bd5e64f79b86ce288ad999107c5be3940b768a022e9e5"),
}
NAME_MAP = {
    "Atlético Mineiro": "Atlético-MG", "Olimpia Asunción": "Olimpia",
    "Indep. Sante Fe": "Independiente Santa Fe", "Talleres": "Talleres de Córdoba",
}
BR = {
    "Atlético-MG": ("atletico_mg", "MG"), "Botafogo": ("botafogo", "RJ"), "São Paulo": ("sao_paulo", "SP"),
    "Santos": ("santos", "SP"), "CSA": ("csa", "AL"), "Palmeiras": ("palmeiras", "SP"),
    "Cruzeiro": ("cruzeiro", "MG"), "Flamengo": ("flamengo", "RJ"), "Vasco da Gama": ("vasco", "RJ"),
}

def text_block(content, header):
    match = re.search(r"<h4>" + header + r"</h4>\s*(?:<p>\s*)?<pre>(.*?)</pre>", content, re.I | re.S)
    if not match:
        raise ValueError(f"Seção ausente: {header}")
    return unescape(re.sub(r"<[^>]*>", "", match[1]))

def clean(name):
    return NAME_MAP.get(name.strip(), name.strip())

def read_archive(cup, raw):
    page = raw.decode("latin-1")
    titles = {int(y): clean(club) for y, club in re.findall(r"^(\d{4}) +([^\n]+)$", text_block(page,"Palmares"), re.M)}
    groups = {}
    current = None
    for line in text_block(page,"Finals").splitlines():
        row = re.fullmatch(r"(?:(\d{4})\s+|\s+)(\D.*?)\s+((?:\d+-\d+ ?)+)\s+(\D+?)(?:\s+\[?(\d+-\d+) pen\]?)?\s*", line)
        if not row:
            continue
        year, a, scores, b, pk = row.groups()
        if year:
            current = int(year)
            if current in groups:
                raise ValueError("Edição repetida")
            groups[current] = []
        if current is None or current not in titles:
            raise ValueError("Jogo sem edição identificada")
        first, second = clean(a), clean(b)
        winner = titles[current]
        if winner not in {first,second}:
            raise ValueError("Campeão não é finalista")
        def orient(token):
            x,y = map(int,token.split("-"))
            return (x,y) if first==winner else (y,x)
        groups[current].append((winner, second if first==winner else first, tuple(map(orient,scores.split())),orient(pk) if pk else None))
    if set(groups)!=set(titles):
        raise ValueError("Palmarés e finais com escopos diferentes")
    out={}
    for year, rows in groups.items():
        sides={r[:2] for r in rows}
        shootouts=[r[3] for r in rows if r[3]]
        if len(sides)!=1 or len(shootouts)>1:
            raise ValueError("Finalistas ou desempate ambíguos")
        out[cup,year]=(*next(iter(sides)),tuple(score for r in rows for score in r[2]),shootouts[0] if shootouts else None)
    return out


ROOT = Path(__file__).resolve().parents[1]
SUPPLEMENTAL = {
    (CONMEBOL, 1995): "https://rosariocentral.com/noticia/central-de-america-la-historia-canalla-en-copas/",
    (CONMEBOL, 1999): "https://www.futeboldealagoas.net/novo//clube/csa",
    (MERCOSUL, 1999): "https://www.palmeiras.com.br/jogo/?idjogo=1470",
}


def load_accepted_conmebol_mercosul_finals(root=ROOT):
    root = Path(root)
    original = {}
    evidence = {}
    for cup, (remote_file, digest) in ARCHIVES.items():
        aid = f"rsssf-{cup.replace('_', '-')}-finais"
        original.update(read_archive(cup, (root / "docs/evidence" / f"{aid}.bin").read_bytes()))
        evidence[cup] = Evidence(aid, "https://www.rsssf.org/sacups/" + remote_file, digest, "historical_archive")
    report = build_conmebol_mercosul()
    if report["approved_results"] != 0 or report["ranking_authorized"] is not False:
        raise ValueError("A trilha documental não concede aceite")
    code = {(r["cup"], r["year"]): (r["champion"], r["runner_up"], r["legs"], r["penalties"])
            for r in report["editions"]}
    if original != code or len(original) != len(report["editions"]):
        raise ValueError("Finais documentais divergem dos originais arquivados")
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))["clubs"]
    editions, decisions = [], []
    for r in report["editions"]:
        cup, year = r["cup"], r["year"]
        year_of_final = 2002 if (cup, year) == (MERCOSUL, 2001) else year
        if r["decided_year"] != year_of_final:
            raise ValueError("Edição e ano da decisão foram confundidos")
        eid = f"{cup}:{year}"
        editions.append(Edition(eid, "conmebol_mercosul", year, "CONMEBOL"))
        sources = list(r["primary"])
        if (cup, year) in SUPPLEMENTAL:
            sources.append(SUPPLEMENTAL[cup, year])
        accepted = 0
        for outcome in ("champion", "runner_up"):
            name = r[outcome]
            if name not in BR:
                continue
            cid, state = BR[name]
            display = "Vasco" if cid == "vasco" else name
            names = [(c["name"], c["state"]) for c in catalog if c["id"] == cid]
            if names != [(display, state)]:
                raise ValueError(f"Identidade sem vínculo único: {name}")
            decisions.append(Decision(f"{cup}-{year}-{outcome}-documental-v1", eid, cid, outcome,
                                      evidence[cup].evidence_id, "igfb:validacao-documental-v1", "2026-12-12T16:00:00Z",
                                      "Final brasileira confirmada no acervo e em fonte institucional: " + "; ".join(sources)))
            accepted += 1
        if accepted != r["brazilian_results"]:
            raise ValueError("Escopo brasileiro da final diverge do dossiê")
    if len(decisions) != 14:
        raise ValueError("O lote deve conter 14 resultados brasileiros")
    return materialize_approved(decisions, editions, evidence.values(), archive_root=root / "docs/evidence")
