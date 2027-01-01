"""B1997 five groups, two C1998 appearances; B1996 retained as cancellation context."""
from .serie_b_2005_archive import original,parse_table,tally,require
from itertools import permutations
import re
B_DIGEST='6ac0aba6718a90394a3a6b8b3b96f6111d16880ea352be0b88b20fc2ce3fced7'
C_DIGEST='21fed54fc56f70dceccc564e2cef2eb62815ac63ed7110cf48cc2833d1644029'
B96_DIGEST='f5d458a52cbd08eb8ea61496ac5ba4dd7c6a1b6652669f3f3a97d4872ceea92f'
ORIGIN={'A':('Gama','Tuna Luso','Atlético-GO','Remo','Moto Club'),'B':('Ceará','Paysandu','ABC','Santa Cruz','Central'),'C':('CRB','América-MG','Vila Nova','Náutico','Sergipe'),'D':('Ponte Preta','Desportiva','Americano','Botafogo-SP','Goiatuba'),'E':('Londrina','Joinville','XV de Novembro (Pir)','Volta Redonda','Mogi Mirim')}
DEST={2:('Moto Club','Viana','Picos','Ferroviário','Fortaleza','Cori-Sabbá'),8:('Mogi Mirim','Rio Branco-MG','Atlético Sorocaba','Nacional-SP','Madureira','CFZ do Rio')}
DESCENTS=(('Moto Club','moto_club','MA','A',2),('Central','central_pe','PE','B',None),('Sergipe','sergipe','SE','C',None),('Goiatuba','goiatuba_go','GO','D',None),('Mogi Mirim','mogi_mirim','SP','E',8))
ALIASES={'Atlético':'Atlético-GO','América':'América-MG','Botafogo':'Botafogo-SP','XV de Novembro':'XV de Novembro (Pir)'}
def replay_group(seg,teams,aliases):
 body,tab=seg.split('Table',1);rows=parse_table(tab);games={}
 for l in body.splitlines():
  m=re.fullmatch(r'([^\d\[]+?)\s+(\d+)\s*-\s*(\d+)\s+([^\d\[]+?)(?:\s*\[.*)?',l.strip())
  if not m:continue
  a,p,q,b=m.groups();a=aliases.get(a.strip(),a.strip());b=aliases.get(b.strip(),b.strip())
  require((a,b) not in games,'Duplicated match');games[a,b]=(0,int(p),int(q))
 require(len(games)==len(teams)*(len(teams)-1) and set(games)==set(permutations(teams,2)),'Directed pairs incomplete')
 st=tally(teams,games)
 require(tuple(n for _,n,_,_ in rows)==teams and all(v==st[n] for _,n,v,_ in rows),'Printed campaigns changed')
 return rows,st
def replay_origin(raw):
 s=original(raw,B_DIGEST).split('First Phase',1)[1].split('Second Phase',1)[0]
 p=re.split(r'(?m)^Group ([A-E])\s*$',s);groups={p[i]:p[i+1] for i in range(1,len(p),2)}
 require(set(groups)==set(ORIGIN),'Groups changed')
 out={}
 for g,teams in ORIGIN.items():
  rows,st=replay_group(groups[g],teams,ALIASES)
  order=sorted(st,key=lambda n:(-st[n][0],-st[n][2],st[n][6]-st[n][5],-st[n][5]))
  require(tuple(order)==teams and [n for _,n,_,note in rows if note=='Relegated']==[teams[-1]],'Cut changed')
  out[g]=st
 return out
def replay_destination(raw):
 s=original(raw,C_DIGEST)
 require(not re.search(r'\b(Central|Sergipe|Goiatuba)\b',s,re.I),'Absent team appears in C1998')
 first=s.split('First Phase',1)[1].split('Second Phase',1)[0];p=re.split(r'(?im)^\s*Group\s+(\d+)\s*$',first);groups={int(p[i]):p[i+1] for i in range(1,len(p),2)}
 out={}
 for g,teams in DEST.items():
  _,st=replay_group(groups[g],teams,{})
  out[g]=st
 return out
def replay_1996_context(raw,b97):
 s=original(raw,B96_DIGEST).split('First Phase',1)[1].split('Second Phase',1)[0]
 rows=[(n,v) for _,n,v,note in parse_table(s) if note=='Relegated']
 require(rows==[('Central',[4,8,1,1,6,9,16]),('Sergipe',[5,8,1,2,5,6,17]),('Goiatuba',[6,8,1,3,4,6,10])],'B1996 labels changed')
 require(all(any(n in table for table in b97.values()) for n,_ in rows),'B1997 retention not confirmed')
 return {'archive_marked':dict(rows),'retained_b1997':[n for n,_ in rows],'effective_descents':0,'scope':'1996 cancellation decided in 1997; no canonical result'}
