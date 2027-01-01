"""Replay the B1998 origin and C1999 destination; administrative scores are archive-reported."""
from .serie_b_2005_archive import original,parse_table,tally,require
from itertools import permutations
import re
B_DIGEST='8712b2071c1b810b756e02ec2baf44e32ac440143abe66446d024b6b553c0bc2'
C_DIGEST='8524a4b25d75e594355a71575aded1c8a3e277f6a247c0281f8a527f9183e708'
ORIGIN={
'A':('Remo','Desportiva','Londrina','União São João','Atlético-GO','Náutico'),
'B':('Botafogo-SP','Santa Cruz','Criciúma','Vila Nova','Sampaio Corrêa','Volta Redonda'),
'C':('XV de Novembro (Piracic.)','Ceará','Tuna Luso','Gama','Bahia','Americano'),
'D':('Joinville','ABC','Paysandu','CRB','Fluminense','Juventus-SP')}
DEST={
'C':('Náutico','Sergipe','CSA','Itabaiana','Unibol','Fluminense-BA'),
'D':('Serra','Fluminense-RJ','Villa Nova','Anapolina','Goiânia','Dom Pedro II'),
'E':('Americano','Juventus','Atlético-GO','Bangu','Juventude-MT','Operário-MS'),
'F':('Caxias','Figueirense','Brasil (Pelotas)','Rio Branco-PR','América-SP','Volta Redonda')}
DESCENTS=(('Atlético-GO','atletico_go','A','E','Atlético-GO'),('Náutico','nautico','A','C','Náutico'),('Volta Redonda','volta_redonda','B','F','Volta Redonda'),('Americano','americano_campos','C','E','Americano'),('Fluminense','fluminense','D','D','Fluminense-RJ'),('Juventus-SP','juventus_sp','D','E','Juventus'))
ORIGIN_ALIASES={'Botafogo':'Botafogo-SP','XV de Novembro':'XV de Novembro (Piracic.)','Juventus':'Juventus-SP'}
DEST_ALIASES={'C':{'Fluminense':'Fluminense-BA'},'D':{},'E':{'Atlético':'Atlético-GO','Juventude':'Juventude-MT','Operário':'Operário-MS'},'F':{'América':'América-SP','Brasil':'Brasil (Pelotas)','Rio Branco':'Rio Branco-PR'}}
ORIGIN_AWD={('Volta Redonda','Santa Cruz'):(0,2),('Sampaio Corrêa','Volta Redonda'):(2,0)}
DEST_AWD={('Villa Nova','Anapolina'):(1,0),('Fluminense-RJ','Anapolina'):(1,0),('Volta Redonda','Rio Branco-PR'):(0,1),('Volta Redonda','Caxias'):(0,1)}

def replay_group(body,teams,aliases,awards):
 games={}; observed={}
 for ln in body.splitlines():
  l=ln.strip()
  m=re.fullmatch(r'([^\d\[]+?)\s+(\d+)\s*-\s*(\d+)\s+([^\d\[]+?)(?:\s*\[.*)?',l)
  a=p=q=b=None
  if m:
   a,p,q,b=m.groups()
  elif re.fullmatch(r'[^\d\[]+?\s+awd\s+[^\d\[]+?\s*\[.*\]',l):
   a,b=re.split(r'\s+awd\s+',l.split('[',1)[0].strip())
   k=(aliases.get(a.strip(),a.strip()),aliases.get(b.strip(),b.strip()))
   require(k in awards,'Unexpected awarded match')
   p,q=awards[k]; observed[k]=(p,q)
  else:continue
  a=aliases.get(a.strip(),a.strip());b=aliases.get(b.strip(),b.strip())
  require((a,b) not in games,'Duplicated match')
  games[a,b]=(0,int(p),int(q))
 require(len(games)==30 and set(games)==set(permutations(teams,2)),'Missing or extra directed pair')
 require(observed=={k:v for k,v in awards.items() if k[0] in teams and k[1] in teams},'Awarded matches changed')
 return tally(teams,games)

def replay_origin(raw):
 s=original(raw,B_DIGEST).split('First Phase',1)[1].split('Second Phase',1)[0]
 parts=re.split(r'(?m)^Group ([ABCD])\s*\n(?=\s*Participants)',s); groups={parts[i]:parts[i+1] for i in range(1,len(parts),2)}
 out={};marked=[];diff=[]
 for g,teams in ORIGIN.items():
  seg=groups[g]; body,tab=seg.split('Table' if g!='D' else 'Group D',1)
  stats=replay_group(body,teams,ORIGIN_ALIASES,ORIGIN_AWD)
  rows=parse_table(tab)
  require(tuple(n for _,n,_,_ in rows)==teams,'Printed group order changed')
  marked.extend(n for _,n,_,note in rows if note=='Relegated')
  diff.extend((g,n,v,stats[n]) for _,n,v,_ in rows if v!=stats[n])
  out[g]=stats
 fifths=sorted((teams[4] for teams in ORIGIN.values()),key=lambda n:next(stats[n][0] for stats in out.values() if n in stats))
 require(fifths==['Atlético-GO','Fluminense','Bahia','Sampaio Corrêa'],'Fifth-place cut changed')
 require(set(marked)=={x[0] for x in DESCENTS}==({teams[-1] for teams in ORIGIN.values()}|set(fifths[:2])) and not diff,'Marked descents or printed campaigns changed')
 return out,diff

def replay_destination(raw):
 s=original(raw,C_DIGEST)
 qualified=s.split('The 6 relegated teams from 1998\'s Second Level:',1)[1].split('* The third',1)[0]
 require(set(x.strip() for x in qualified.splitlines() if x.strip())=={'Fluminense-RJ','Volta Redonda','Americano','Náutico','Atlético-GO','Juventus'},'Destination qualification list changed')
 body=s.split('Brazil Third Division 1999',1)[1].split('Second Phase',1)[0]
 parts=re.split(r'(?m)^Group ([A-F])\s*$',body); groups={parts[i]:parts[i+1] for i in range(1,len(parts),2)}
 out={};diff=[]
 for g,teams in DEST.items():
  body,tab=groups[g].split('Table',1)
  stats=replay_group(body,teams,DEST_ALIASES[g],DEST_AWD)
  rows=parse_table(tab)
  require(tuple(n for _,n,_,_ in rows)==teams,'Destination printed group order changed')
  diff.extend((g,n,v,stats[n]) for _,n,v,_ in rows if v!=stats[n]);out[g]=stats
 require(diff==[('C','Náutico',[26,10,8,2,0,25,7],[26,10,8,2,0,25,6]),('C','Fluminense-BA',[4,10,1,1,8,8,25],[4,10,1,1,8,7,25]),('D','Villa Nova',[18,10,5,3,2,13,10],[18,10,5,3,2,13,7]),('D','Anapolina',[14,10,4,2,4,11,9],[14,10,4,2,4,8,9])],'Destination printed discrepancies changed')
 return out,diff
