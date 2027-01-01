"""Reconstruct B1994 with two points per win and C1995 with three."""
import re
from itertools import permutations
from .serie_b_2005_archive import original,parse_table,tally,require
B_DIGEST='94ad25dfec5ee1927bb06e65c44a668f245ab83e269b46b0c68b49727a35e484'
C_DIGEST='98ffa4b0df52de82451d19222b8e1d5f6af997a804ea79bb60ba54ec8d0116c6'
ALIASES={'Democrata':'Democrata (GV)','Tiradentes':'Tiradentes-DF'}
def replay_origin(raw):
 s=original(raw,B_DIGEST).split('First Phase',1)[1].split('Second Phase',1)[0]
 parts=re.split(r'(?m)^Group ([A-D])\s*$',s)
 require(parts[1::2]==list('ABCD'),'Groups changed')
 stats={};marks=[];duplicates=[];prior={}
 for i in range(1,len(parts),2):
  g=parts[i];body,tab=parts[i+1].split('Table',1);rows=parse_table(tab);teams=[n for _,n,_,_ in rows];games={}
  for l in body.splitlines():
   m=re.fullmatch(r'([^\d\[]+?)\s+(\d+)\s*-\s*(\d+)\s+([^\d\[]+?)(?:\s*\[.*)?',l.strip())
   if not m:continue
   a,x,y,b=m.groups();a=ALIASES.get(a.strip(),a.strip());b=ALIASES.get(b.strip(),b.strip());score=(0,int(x),int(y))
   if g=='C' and (a,b)==('Desportiva','Americano') and score==(0,0,1):
    require(prior['B'].get((a,b))==score,'Not an exact duplicate');duplicates.append([g,a,0,1,b]);continue
   require((a,b) not in games,'Duplicate fixture');games[a,b]=score
  require(len(teams)==6 and set(games)==set(permutations(teams,2)),'Directed group pairs changed')
  st=tally(teams,games)
  for v in st.values():v[0]-=v[2]
  require(all(v==st[n] for _,n,v,_ in rows),'Origin campaign mismatch')
  stats[g]=st;prior[g]=games;marks.extend(n for _,n,_,note in rows if note=='Relegated')
 require(len(duplicates)==1,'Duplicate context changed')
 cut=sorted([v[0],v[2],v[5]-v[6],n] for ss in stats.values() for n,v in ss.items())[:4]
 require([v[3] for v in cut[:2]]==['Tiradentes-DF','Fortaleza'] and set(marks)=={'Tiradentes-DF','Fortaleza'},'Cut changed')
 return {'campaigns':stats,'duplicate_context':duplicates,'marked':marks,'cut':cut,'matches':120,'points_per_win':2}
def replay_destination(raw):
 c=original(raw,C_DIGEST).encode('latin1').decode('utf8');dest={}
 for g,teams in ((9,('Anápolis','Vila Nova','Ceilandense','Tiradentes')),(11,('Fortaleza','Ferroviário','Potiguar','Alecrim'))):
  seg=c.split(f'GROUP {g:02d}',1)[1].split(f'GROUP {g+1:02d}',1)[0];games={}
  for l in seg.splitlines():
   m=re.fullmatch(r'([^\d]+?)\s+(\d+)x(\d+)\s+([^\d]+?)',l.strip())
   if not m:continue
   a,x,y,b=m.groups();a=a.strip();b=b.strip();require((a,b) not in games,'Duplicate fixture');games[a,b]=(0,int(x),int(y))
  require(set(games)==set(permutations(teams,2)),'Destination pairs changed')
  st=tally(teams,games)
  printed=re.findall(r'(?m)^\s*\d\*?\s+([A-Z ]+?)(?:\([A-Z]{2}\))?\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-(\d+)\s+-?\d+\s*\|',seg)
  import unicodedata
  normalize=lambda n:''.join(x for x in unicodedata.normalize('NFD',n.upper().strip()) if not unicodedata.combining(x))
  require(len(printed)==4 and {n.strip():list(map(int,vals)) for n,*vals in printed}=={normalize(n):v for n,v in st.items()},'Destination campaign mismatch')
  dest[str(g)]=st
 return {'campaigns':dest,'matches':24,'points_per_win':3}
