"""Reconcile two 1977 semifinalists, without authorizing placements."""
from hashlib import sha256
import json
import re
from zipfile import ZipFile

from .serie_a_participation_1971_1972 import _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

DIGEST = "109eb8edeb46902513075ca820eda3b3cf9926cff43f197b9a3f2a1f1966cd6d"
SOURCE = "https://www.rsssfbrasil.com/tablesae/br1977.htm"
RECEIPT = "docs/evidence/serie-a-1977-semifinalistas-replay.json"
CONTEMPORARY = "https://hemeroteca.ciasc.sc.gov.br/oestadofpolis/1978/EST197818981.pdf#page=8"
MATCH = re.compile(r"^(.+?)\s{2,}(\d+)-(\d+)\s{2,}(.+?)$")
ROW = re.compile(r"^(\d+)-(.+?)\s{2,}(\d+)\s+(\d+)/\s*(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-\s*(\d+)\s+(\d+)(?:\s.*)?$")
CLUBS = {
    "Operário": ("operario_campo_grande", "Operário/CG", ("A", "J", "V"), "São Paulo", 3),
    "Londrina": ("londrina", "Londrina", ("D", "P", "S"), "Atlético-MG", 4),
}

def stats(games):
    out = [0] * 8
    for gf,ga in games:
        out[0] += 1
        out[5] += gf
        out[6] += ga
        if gf-ga >= 2:
            out[1] += 1
            out[7] += 3
        elif gf > ga:
            out[2] += 1
            out[7] += 2
        elif gf == ga:
            out[3] += 1
            out[7] += 1
        else:
            out[4] += 1
    return out

def table_row(lines, name):
    rows = [m for l in lines if (m := ROW.fullmatch(l)) and m[2] == name]
    if len(rows) != 1:
        raise ValueError("Linha única do clube ausente")
    return int(rows[0][1]), list(map(int, rows[0].groups()[2:]))

def replay(raw):
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Arquivo original divergente")
    lines = _archive_lines(raw)
    semi = lines.index("Semifinals")
    final = lines.index("Final", semi)
    final_table = lines.index("Final Table", final)
    records = []
    for club,(identity,label,groups,opponent,position) in CLUBS.items():
        all_scores = []
        phases = []
        for group,n in zip(groups,(9,4,5)):
            start = lines.index(f"Group {group}")
            end = lines.index("Table",start)
            next_group = next((i for i in range(end+1,semi+1) if lines[i].startswith(("Group ","First Phase","Second Phase","Final Phase","Semifinals"))),semi)
            matches = []
            for l in lines[start+1:end]:
                m = MATCH.fullmatch(l)
                if not m:
                    continue
                home,h,a,away = m.groups()
                if club in (home,away):
                    matches.append([away if home==club else home,int(h if home==club else a),int(a if home==club else h)])
            scores = [(h,a) for _,h,a in matches]
            calculated = stats(scores)
            rank,printed = table_row(lines[end+1:next_group],label)
            if len(matches)!=n or len({x[0] for x in matches})!=n or calculated!=printed:
                raise ValueError(f"Fase {group} não reconciliada")
            phases.append({"group":group,"position":rank,"matches":matches,"statistics":calculated})
            all_scores.extend(scores)
        pattern = re.compile(rf"^{re.escape(club)}\s+(\d+)-(\d+)\s+(\d+)-(\d+)\s+{re.escape(opponent)}$")
        rows = [m for l in lines[semi+1:final] if (m:=pattern.fullmatch(l))]
        if len(rows)!=1: raise ValueError("Semifinal ausente")
        a,b,c,d=map(int,rows[0].groups())
        semi_scores=[(c,d),(a,b)]  # first away leg, then home leg
        all_scores.extend(semi_scores)
        total = stats(all_scores)
        rank,printed = table_row(lines[final_table+1:],label)
        if rank!=position or total!=printed or total[0]!=20:
            raise ValueError("Campanha final não reconciliada")
        records.append({"club":identity,"archive_position":rank,"groups":phases,"semifinal":{"opponent":opponent,"scores":[list(x) for x in semi_scores]},"statistics":total})
    return {"year":1977,"scope":"candidate_only","source":SOURCE,"archive_sha256":DIGEST,"statistics_order":["games","wins_bonus","wins_standard","draws","losses","gf","ga","points"],"points_convention":"3 for wins by at least two goals, 2 for other wins, 1 for draws, as stated by the archived table","contemporary_semifinals":CONTEMPORARY,"organizer_placement_rule":"not_located","records":records}

def run(root=ROOT):
    with ZipFile(root/ARCHIVE) as z:
        return replay(z.read("br1977.bin"))

if __name__ == "__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
