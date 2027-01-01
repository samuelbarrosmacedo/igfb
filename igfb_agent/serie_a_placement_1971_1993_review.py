"""Revisão documental da posição histórica, sem materializar resultados."""
import json
import re
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from .serie_a_acceptance import load_accepted_champions
from .serie_a_runner_up_packet import load_documentary_accepted_runner_ups
from .serie_a_participation_1971_1972 import _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEARS = tuple(y for y in range(1971, 1994) if y != 1987)
GALO = "https://www.centroatleticanodememoria.com.br/enciclopedia/Campeonato_Brasileiro"
OPERARIO = "https://www.centroatleticanodememoria.com.br/enciclopedia/Oper%C3%A1rio-MS"
RECEIPT = "docs/evidence/serie-a-1971-1993-colocacoes-candidatas.json"
ALIASES = {
    "Atlético-MG": "atletico_mg", "São Paulo": "sao_paulo", "Botafogo": "botafogo",
    "Corinthians": "corinthians", "Palmeiras": "palmeiras", "Internacional": "internacional",
    "Internacional-RS": "internacional", "Cruzeiro": "cruzeiro", "Vasco da Gama": "vasco",
    "Santos": "santos", "Fluminense-RJ": "fluminense", "Fluminense": "fluminense",
    "Operário/CG": "operario_campo_grande", "Londrina": "londrina", "Guarani": "guarani",
    "Coritiba": "coritiba", "Flamengo-RJ": "flamengo", "Flamengo": "flamengo",
    "Ponte Preta": "ponte_preta", "Grêmio": "gremio", "Atlético-PR": "athletico_pr",
    "Bangu": "bangu", "Brasil (Pel.)": "brasil_pelotas", "América-RJ": "america_gb",
    "Bahia": "bahia", "Bragantino": "bragantino", "Vitória": "vitoria",
    "Santa Cruz": "santa_cruz",
}
ROW = re.compile(r"^(\d+)[.-](.+?)\s{2,}(\d+.*)$")
HEADINGS = {"Table", "Champion", "Runner-Up", "Losers of Semifinals",
            "Participants of the Main Tournament (First Level)"}
MATCH = re.compile(r"^(.+?)\s{2,}(\d+)-(\d+)\s{2,}(.+)$")


def parse_final_table(lines):
    positions = [i for i, line in enumerate(lines) if line == "Final Table"]
    if len(positions) != 1:
        raise ValueError("Tabela final ausente ou ambígua")
    rows = []
    for line in lines[positions[0] + 1:]:
        if line in HEADINGS:
            continue
        m = ROW.fullmatch(line)
        if not m or int(m[1]) != len(rows) + 1:
            raise ValueError("Quatro linhas sucessivas da tabela final não comprovadas")
        label, tail = m[2].strip(), " ".join(m[3].split())
        if label not in ALIASES:
            raise ValueError(f"Identidade de tabela não reconhecida: {label}")
        rows.append({"position": int(m[1]), "source_club": label, "club_candidate": ALIASES[label],
                     "raw_stats": tail})
        if len(rows) == 4:
            break
    if len(rows) != 4 or len({r["club_candidate"] for r in rows}) != 4:
        raise ValueError("Tabela incompleta ou identidade duplicada")
    return rows


def final_group(lines, heading, names, expected):
    start = lines.index(heading)
    end = lines.index("Table", start+1)
    games, seen = [], set()
    pts = {club: 0 for club in names}
    for line in lines[start+1:end]:
        m = MATCH.fullmatch(line)
        if m is None:
            continue
        home, h, a, away = m.groups()
        if home not in names or away not in names or home == away:
            raise ValueError("Participante da fase final inesperado")
        key = frozenset((home, away))
        if key in seen:
            raise ValueError("Confronto repetido na fase final")
        seen.add(key)
        h, a = int(h), int(a)
        pts[home] += 2 if h > a else 1 if h == a else 0
        pts[away] += 2 if a > h else 1 if h == a else 0
        games.append({"home": ALIASES[home], "away": ALIASES[away], "score": [h,a]})
    if len(games) != len(names)*(len(names)-1)//2 or pts != expected:
        raise ValueError("Fase final não reconciliada")
    return {"matches": games, "points": {ALIASES[k]: v for k,v in pts.items()},
            "points_convention": "dois por vitória, um por empate; somente fase final"}


def review_edition(year, raw, entry, champion, vice, catalog):
    digest = sha256(raw).hexdigest()
    if (year not in YEARS or entry["sha256"] != digest or entry["archive_member"] != f"br{year}.bin"
            or entry["edition_id"] != f"brasileirao:{year}" or entry["file"] != ARCHIVE):
        raise ValueError("Original ou escopo divergente")
    lines = _archive_lines(raw)
    record = {"year": year, "archive_sha256": digest, "archive_source": entry["source_url"],
              "archive_member": entry["archive_member"], "status": "candidate_only",
              "champion": champion, "runner_up": vice, "retrospective_source": GALO,
              "retrospective_independence": "not_established"}
    if year == 1975:
        if "Final Table" in lines:
            raise ValueError("Tabela final apareceu; reavaliar lacuna")
        i = lines.index("Semifinals")
        end = lines.index("Final",i+1)
        matches = [m.groups() for x in lines[i+1:end] if (m := MATCH.fullmatch(x))]
        if matches != [("Fluminense","0","2","Internacional"),("Santa Cruz","2","3","Cruzeiro")]:
            raise ValueError("Semifinais de 1975 divergentes")
        if (champion,vice) != ("internacional","cruzeiro"):
            raise ValueError("Finalistas não correspondem aos aceites")
        record.update(archive_rows=[], archive_semifinal_losers=["fluminense","santa_cruz"],
                      retrospective_candidate_order=["fluminense","santa_cruz"],
                      blocker="ordem apenas retrospectiva; acervo não contém tabela final")
    else:
        rows = parse_final_table(lines)
        if [r["club_candidate"] for r in rows[:2]] != [champion,vice]:
            raise ValueError("Campeão/vice divergem do registro aceito")
        for r in rows:
            cid=r["club_candidate"]
            if cid not in catalog and not (year==1977 and cid=="operario_campo_grande"):
                raise ValueError("Identidade não revisada")
            r["catalog_present"] = cid != "operario_campo_grande"  # situação na data da revisão; não muda com adendos
        record["archive_rows"]=rows
        record["blocker"]="regra de classificação ou publicação original do organizador pendente"
        if year==1977:
            record["identity_note"]="Operário de Campo Grande, MT à época; candidato sem ficha canônica, distinto de Operário-PR"
            record["identity_source"]=OPERARIO
        if year==1971:
            record["final_group"]=final_group(lines,"Final Playoff",("Atlético-MG","São Paulo","Botafogo"),
                {"Atlético-MG":4,"São Paulo":2,"Botafogo":0})
            record["blocker"]="terceiro confirmado pela fase final; quarto depende da regra geral fora do triangular"
        if year==1973:
            record["final_group"]=final_group(lines,"Final Playoff",("Palmeiras","São Paulo","Cruzeiro","Internacional"),
                {"Palmeiras":5,"São Paulo":3,"Cruzeiro":2,"Internacional":2})
            record["blocker"]="empate de terceiro/quarto, regra original de desempate ainda necessária"
        if year==1974:
            record["final_group"]=final_group(lines,"Final Phase",("Cruzeiro","Vasco da Gama","Santos","Internacional"),
                {"Cruzeiro":4,"Vasco da Gama":4,"Santos":2,"Internacional":2})
            record["blocker"]="empate de terceiro/quarto, regra original de desempate ainda necessária"
        if year==1992:
            record["stats_note"]="o original repete campo de pontos; cauda preservada sem reinterpretar as colunas"
    return record


def build_review(root=ROOT):
    root=Path(root)
    entries={r["year"]:r for r in json.loads((root/"config/evidence_inventory.json").read_text())["evidence"]
             if r["evidence_id"]==f"rsssf-a-{r['year']}"}
    champion={r.year:r.club for r in load_accepted_champions(root)}
    vice={r.year:r.club for r in load_documentary_accepted_runner_ups(root)}
    catalog={c["id"] for c in json.loads((root/"config/observatory.json").read_text())["clubs"]}
    with ZipFile(root/ARCHIVE) as z:
        rows=[review_edition(y,z.read(f"br{y}.bin"),entries[y],champion[y],vice[y],catalog) for y in YEARS]
    return {"scope":"historical_candidate_inventory_1971_1993_excluding_1987",
            "retrospective_review":{"url":GALO,"checked_on":"2027-01-01",
             "matching_order_editions":21,"unordered_archive_edition":1975,
             "limitation":"ordem factual comparada manualmente; origem e independência da tabela retrospectiva não comprovadas",
             "control_1998":"1998 fora do recorte: retrospectiva coincide com a ordem aceita conforme art. 10; sem prova de independência"},
            "editions":rows,"approved_results":0,"ranking_authorized":False}


def verify_receipt(root=ROOT):
    packet=json.loads((Path(root)/RECEIPT).read_text())
    if packet!=build_review(root):
        raise ValueError("Recibo documental difere da reprodução")
    return packet
