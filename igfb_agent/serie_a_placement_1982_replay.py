"""Reconcile the 1982 Taça de Ouro semifinalists without accepting placement."""
import json
import re
from hashlib import sha256
from zipfile import ZipFile

from .serie_a_participation_1971_1972 import _archive_lines
from .serie_a_placement_1977_replay import MATCH
from .serie_a_standings_review import ARCHIVE, ROOT

DIGEST = "c4903ed69afae20c1dbe162ffbc2a5f6a8658c23e10832c71c7febc5924fe688"
RECEIPT = "docs/evidence/serie-a-1982-semifinalistas-replay.json"
ROW = re.compile(r"^(\d+)-(.+?)\s{2,}(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-\s*(\d+)\s+(\d+)(?:\s.*)?$")
TIE = re.compile(r"^(.+?)\s{2,}(\d+)-(\d+)\s+(\d+)-(\d+)\s{2,}(.+?)$")


def stats(games):
    gf = sum(g[1] for g in games)
    ga = sum(g[2] for g in games)
    w = sum(g[1] > g[2] for g in games)
    d = sum(g[1] == g[2] for g in games)
    return [len(games), w, d, len(games)-w-d, gf, ga, 2*w+d]


def row(lines, club):
    found = [m for l in lines if (m := ROW.fullmatch(l)) and m[2] == club]
    if len(found) != 1:
        raise ValueError("Linha única ausente")
    return int(found[0][1]), list(map(int, found[0].groups()[2:]))


def replay(raw):
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Arquivo original divergente")
    lines = _archive_lines(raw)
    third, fourth, semi, final, terminal = [lines.index(x) for x in ("Third Phase", "Fourth Phase", "Semifinals", "Finals", "Final Table")]
    records = []
    for club, cid, groups, position, opponents in (
        ("Guarani", "guarani", ("B", "J"), 3, ("Operário-MS", "São Paulo-SP", "Flamengo")),
        ("Corinthians", "corinthians", ("K",), 4, ("Bahia", "Bangu", "Grêmio")),
    ):
        all_games = []
        phases = []
        for group in groups:
            start = lines.index("Group "+group)
            end = lines.index("Table", start)
            next_group = next(i for i in range(end+1,third+1) if lines[i].startswith(("Group ","Third Phase")))
            games = []
            for line in lines[start+1:end]:
                m = MATCH.fullmatch(line)
                if m:
                    h, a, b, v = m.groups()
                    if club in (h,v):
                        games.append([v if club == h else h, int(a if club == h else b),int(b if club == h else a)])
            rank, printed = row(lines[end+1:next_group], club)
            if stats(games) != printed or len(games) != (8 if group == "B" else 6):
                raise ValueError("Grupo divergente")
            phases.append({"group":group,"position":rank,"matches":games,"statistics":printed})
            all_games.extend(games)
        for label,start,end,opp in zip(("third","fourth","semifinal"),(third,fourth,semi),(fourth,semi,final),opponents):
            ties = [m for l in lines[start+1:end] if (m := TIE.fullmatch(l)) and {m[1],m[6]} == {club,opp}]
            if len(ties)!=1:
                raise ValueError("Chave divergente")
            h,a,b,c,d,v = ties[0].groups()
            scores = [(int(a),int(b)),(int(c),int(d))]
            games = [[opp, x if h==club else y,y if h==club else x] for x,y in scores]
            phases.append({"stage":label,"matches":games,"statistics":stats(games)})
            all_games.extend(games)
        rank, printed = row(lines[terminal+1:],club)
        if rank != position or stats(all_games)!=printed:
            raise ValueError("Campanha terminal divergente")
        records.append({"club":cid,"archive_position":rank,"phases":phases,"statistics":printed})
    return {"year":1982,"scope":"candidate_only","archive_sha256":DIGEST,"source":"https://www.rsssfbrasil.com/tablesae/br1982.htm","statistics_order":["games","wins","draws","losses","gf","ga","points"],"scope_note":"Taça de Ouro only; Taça de Prata games not counted in archive final table","museum_conflict":["atletico_mg","athletico_pr"],"club_petition":{"source":"https://hemeroteca-pdf.bn.gov.br/764701/per764701_1982_00099.pdf#page=8","date":"1982-09-07","verification":"OCR_only_PDF_unavailable","status":"request_not_organizer_decision","guarani_games":20,"guarani_points":31,"corinthians_points_reported":26},"organizer_placement_rule":"not_located","records":records}


def run(root=ROOT):
    with ZipFile(root/ARCHIVE) as z:
        return replay(z.read("br1982.bin"))


if __name__ == "__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
