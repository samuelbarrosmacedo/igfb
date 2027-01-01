"""Reconcile campaigns and demonstrate tie-break scope, not an acceptance."""
import json
import re
from hashlib import sha256
from zipfile import ZipFile

from .serie_a_participation_1971_1972 import _archive_lines
from .serie_a_placement_1977_replay import MATCH
from .serie_a_placement_1982_replay import stats, row
from .serie_a_standings_review import ARCHIVE, ROOT

DIGESTS = {1973:"08bc134c7f2a816c3fca0e704a138efeeef69bef3bfe786d96f836fef27b5a07",1974:"2bba4743553da5a6a8affb27f86d2458f0769fe00287a5d691a6bcd53759021f"}
RECEIPT = "docs/evidence/serie-a-1973-1974-colocacoes-replay.json"
EARLY = re.compile(r"^(\d+)-(.+?)\s{2,}(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(-?\d+)$")


def early_row(lines, club):
    matches = [m for line in lines if (m := EARLY.fullmatch(line)) and m[2] == club]
    if len(matches) != 1:
        raise ValueError("Tabela preliminar divergente")
    p,j,w,d,l,gf,ga,gd = map(int, matches[0].groups()[2:])
    if gf-ga != gd:
        raise ValueError("Saldo divergente")
    return int(matches[0][1]),[j,w,d,l,gf,ga,p]


def games_for(lines, club):
    games = []
    for line in lines:
        m = MATCH.fullmatch(line)
        if m:
            home,h,a,away = m.groups()
            if club in (home,away):
                games.append({"home":home,"away":away,"score":[int(h),int(a)]})
    if len({(g["home"],g["away"]) for g in games}) != len(games):
        raise ValueError("Partida repetida na fase")
    return games


def perspective(games, club):
    return stats([[g["away"] if g["home"]==club else g["home"],*(g["score"] if g["home"]==club else g["score"][::-1])] for g in games])


def replay(year, raw):
    if sha256(raw).hexdigest() != DIGESTS[year]:
        raise ValueError("Arquivo original divergente")
    lines=_archive_lines(raw)
    terminal=lines.index("Final Table")
    if year == 1973:
        start1=lines.index("First Stage")
        end1=lines.index("Group A",start1)
        start2=lines.index("Second Stage",end1)
        end2=lines.index("Group 1",start2)
        phase2=lines.index("Second Phase",end2)
        final=lines.index("Final Playoff",phase2)
        clubs=(("Cruzeiro","cruzeiro","Group 1","Group 2",3),("Internacional","internacional","Group 2","Group 1",4))
    else:
        first=lines.index("First Phase")
        phase2=lines.index("Group 1",first)
        final=lines.index("Final Phase",phase2)
        clubs=(("Santos","santos","Group B","Group 3",3),("Internacional","internacional","Group A","Group 4",4))
    final_end=lines.index("Table",final)
    records=[]
    for club,cid,pre,group,pos in clubs:
        if year==1973:
            pre2=lines.index(pre,end2,phase2)
            tbl2=lines.index("Table",pre2,phase2)
            tbl1=lines.index("Table",end1,start2)
            pre_end=next(i for i in range(tbl2+1,phase2) if lines[i].startswith(("Group ","Overall Table")))
            sections=[("first_stage",start1+1,end1,tbl1+1,lines.index("Group B",tbl1,start2),early_row,19),
                      ("second_stage",start2+1,end2,tbl2+1,pre_end,early_row,9)]
        else:
            a=lines.index(pre,first,phase2)
            t=lines.index("Table",a,phase2)
            b=lines.index("Group B",t,phase2) if pre=="Group A" else phase2
            sections=[("first_phase",a+1,t,t+1,b,row,19)]
        a=lines.index(group,phase2,final)
        t=lines.index("Table",a,final)
        b=next(i for i in range(t+1,final+1) if lines[i].startswith(("Group ","Final ")))
        sections.extend([("second_phase",a+1,t,t+1,b,row,9 if year==1973 else 5),
                         ("final_group",final+1,final_end,final_end+1,terminal,row,3)])
        phases=[]; allgames=[]
        for label,start,end,ts,te,parse,n in sections:
            games=games_for(lines[start:end],club)
            rank,printed=parse(lines[ts:te],club)
            if len(games)!=n or perspective(games,club)!=printed:
                raise ValueError("Fase não reconciliada")
            phases.append({"phase":label,"archive_position":rank,"matches":games,"statistics":printed})
            allgames+=games
        rank,printed=row(lines[terminal+1:],club)
        if rank!=pos or perspective(allgames,club)!=printed:
            raise ValueError("Tabela final não reconciliada")
        records.append({"club":cid,"archive_position":rank,"phases":phases,"statistics":printed})
    a,b=records
    af,bf=[r["phases"][-1]["statistics"] for r in records]
    at,bt=[r["statistics"] for r in records]
    head_to_head=[g["score"] for g in a["phases"][-1]["matches"] if {g["home"],g["away"]} == {clubs[0][0],clubs[1][0]}]
    if len(head_to_head)!=1 or af[6]!=bf[6]:
        raise ValueError("Empate final divergente")
    return {"year":year,"archive_sha256":DIGESTS[year],"scope":"candidate_only","records":records,
        "comparison":{"final_points":[af[6],bf[6]],"final_wins":[af[1],bf[1]],"final_goal_difference":[af[4]-af[5],bf[4]-bf[5]],"all_points":[at[6],bt[6]],"all_wins":[at[1],bt[1]],"all_goal_difference":[at[4]-at[5],bt[4]-bt[5]]},
        "organizer_placement_rule":"not_located"}


def run(root=ROOT):
    with ZipFile(root/ARCHIVE) as z:
        editions=[replay(year,z.read(f"br{year}.bin")) for year in (1973,1974)]
    return {"statistics_order":["games","wins","draws","losses","gf","ga","points"],"editions":editions,
        "evidence":[{"year":1973,"source":"https://hemeroteca.ciasc.sc.gov.br/oestadofpolis/1973/EST197317298.pdf#page=15","pdf_sha256":"d0d2a673f1f4dcc0b444e9f06319d290d525b5820f2ffe54f79de4c9c90e75c5","verification":"visual","scope":"preliminary_qualification_and_three_or_four_team_champion_tie_not_third_fourth"},
            {"year":1974,"source":"https://placar.com.br/revista/enciclopedia-do-futebol-1974-1975/","transcription":"https://pt.scribd.com/document/703309219/Enciclopedia-do-Futebol-1974-1975-Revista-Placar-Abril","page":15,"verification":"OCR_only_primary_reader_requires_account","scope":"contemporary_report_explicit_third_fourth_and_wins_not_original_regulation"}]}


if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
