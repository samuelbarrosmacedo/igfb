"""Recover the terminal Table of 1975 and reconcile two semifinalists; candidate only."""
import json
import re
from hashlib import sha256
from zipfile import ZipFile

from .serie_a_participation_1971_1972 import _archive_lines
from .serie_a_placement_1977_replay import stats, MATCH
from .serie_a_standings_review import ARCHIVE, ROOT

DIGEST = '8a3c9ccbafd6360ec511e012e97fcd22c53a69d41153630b5e7691956674db4c'
RECEIPT = 'docs/evidence/serie-a-1975-semifinalistas-replay.json'
SOURCE = 'https://www.rsssfbrasil.com/tablesae/br1975.htm'
CONTEMPORARY = 'https://hemeroteca.ciasc.sc.gov.br/oestadofpolis/1975/EST197518229.pdf#page=10'
ROW = re.compile(r'^(?:(\d+)-)?(.+?)\s{2,}(\d+)\s+(\d+)/\s*(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-\s*(\d+)\s+(\d+)(?:\s.*)?$')


def unique_row(lines, name):
    rows = [m for l in lines if (m := ROW.fullmatch(l)) and m[2] == name]
    if len(rows) != 1:
        raise ValueError('Linha única ausente')
    return (int(rows[0][1]) if rows[0][1] else None), list(map(int, rows[0].groups()[2:]))


def section(lines, start, end, club, n):
    games=[]
    for l in lines[start:end]:
        m=MATCH.fullmatch(l)
        if not m: continue
        home,h,a,away=m.groups()
        if club in (home,away):
            games.append([away if home==club else home,int(h if home==club else a),int(a if home==club else h)])
    if len(games)!=n or len({g[0] for g in games})!=n:
        raise ValueError('Número ou identidade dos adversários divergente')
    return games


def replay(raw):
    if sha256(raw).hexdigest()!=DIGEST:
        raise ValueError('Arquivo original divergente')
    lines=_archive_lines(raw)
    semi=lines.index('Semifinals')
    final=lines.index('Final',semi)
    terminal=lines.index('Table',final)
    # The old review looked for "Final Table" and missed this differently named terminal table.
    if lines[terminal+1].split()[0]!='1-Internacional' or lines[terminal+2].split()[0]!='2-Cruzeiro':
        raise ValueError('Finalistas divergentes')
    first=lines.index('First Phase'); second=lines.index('Second Phase'); third=lines.index('Third Phase')
    records=[]
    for club,cid,first_heading,n,group2,group3,opponent,position in (
        ('Fluminense','fluminense','Groups A and B',10,'Group 1','Group A','Internacional',3),
        ('Santa Cruz','santa_cruz','Groups C And D',11,'Group 2','Group B','Cruzeiro',4)):
        start=lines.index(first_heading,first,second); table=lines.index('Table',start,second)
        start2=lines.index('Groups 1 and 2',second,third); table2=lines.index('Table',start2,third)
        start3=lines.index(group3,third,semi); table3=lines.index('Table',start3,semi)
        phases=[]; all_scores=[]
        for s,t,row_end,g,count in ((start,table,lines.index('Groups C And D',table,second) if n==10 else second,first_heading,n),(start2,table2,lines.index('Group 3',table2,third),group2,10),(start3,table3,lines.index('Group B',table3,semi) if club=='Fluminense' else semi,group3,7)):
            games=section(lines,s+1,t,club,count)
            scores=[tuple(g[1:]) for g in games]; calculated=stats(scores)
            rank,printed=unique_row(lines[t+1:row_end],club)
            if calculated!=printed:
                raise ValueError('Parcial divergente')
            phases.append({'group':g,'archive_position':rank,'matches':games,'statistics':calculated})
            all_scores.extend(scores)
        before=stats(all_scores)
        ss=section(lines,semi+1,final,club,1)
        if ss[0][0]!=opponent or ss[0][1]>=ss[0][2]: raise ValueError('Semifinal divergente')
        all_scores.append(tuple(ss[0][1:])); total=stats(all_scores)
        rank,printed=unique_row(lines[terminal+1:],club)
        if rank!=position or total!=printed: raise ValueError('Tabela terminal divergente')
        records.append({'club':cid,'archive_position':rank,'phases':phases,'before_semifinal':before,'semifinal':ss[0],'statistics':total})
    return {'year':1975,'scope':'candidate_only','source':SOURCE,'archive_sha256':DIGEST,'terminal_heading':'Table','statistics_order':['games','wins_bonus','wins_standard','draws','losses','gf','ga','points'],'contemporary_pre_semifinal_table':CONTEMPORARY,'contemporary_pdf_sha256':'7d747acace77c5e5a99cf13b1bb14c825668bff91b4c808b59925b9e2b49bb09','organizer_placement_rule':'not_located','records':records}


def run(root=ROOT):
    with ZipFile(root/ARCHIVE) as z:
        return replay(z.read('br1975.bin'))

if __name__=='__main__': print(json.dumps(run(),ensure_ascii=False,indent=2))
