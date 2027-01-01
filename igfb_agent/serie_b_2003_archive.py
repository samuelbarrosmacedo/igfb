"""Reconstruct B2003 and two specific groups of C2004, without inventing round labels."""
from .serie_b_2005_archive import original,parse_games,tally,parse_table,require
from itertools import combinations
from collections import Counter
import re
B_DIGEST='b37025e38df56e5c5b53dd898edafa5cd7f7b6871c18ac7630162aa7db3f74aa'
C_DIGEST='fff2a89c0f8e5a1e814ae113aca9521449120442fd99afc41cdf89175a239b76'
TEAMS=('Palmeiras','Botafogo','Remo','Sport Recife','Brasiliense','Marília','Náutico','Santa Cruz','Paulista','Londrina','América-RN','Avaí','Portuguesa','Ceará','Joinville','CRB','Mogi Mirim','São Raimundo-AM','Vila Nova','Anapolina','Caxias-RS','América-MG','Gama','União São João')
ALIASES={'Sport':'Sport Recife','São Raimundo':'São Raimundo-AM','Caxias':'Caxias-RS'}
DESCENTS=(('Gama','DF','gama_df',4),('União São João','SP','uniao_sao_joao_araras',14))
GROUPS={4:(('Gama','Palmas','Gurupi','CFZ de Brasília'),{},'SE Gama (Brasília, DF)'),
 14:(('União Agrícola Barbarense','Rio Branco-SP','América-SP','União São João'),{'União Barbarense':'União Agrícola Barbarense'},'União São João EC (Araras, SP)')}
MOVED={('Gama','Londrina'),('Botafogo','Caxias-RS'),('São Raimundo-AM','Marília'),('Paulista','América-RN'),('Santa Cruz','CRB'),('Sport Recife','Anapolina'),('Vila Nova','Brasiliense'),('Marília','Palmeiras'),('Gama','Botafogo')}
ADJUSTMENTS={'Náutico':-3,'Joinville':3,'Anapolina':-3,'América-RN':3}

def replay_origin(raw):
 s=original(raw,B_DIGEST).split('First Phase',1)[1].split('Second Phase',1)[0]
 h,b=s.split('Round 1',1);games={};rd=1
 for l in ('Round 1'+b).splitlines():
  l=l.strip();m=re.match(r'Round (\d+)',l)
  if m:rd=int(m[1]);continue
  if l=='Moved Matches':rd=0;continue
  m=re.fullmatch(r'([^\d\[]+?)\s+(\d+)\s*[-–\x96]\s*(\d+)\s+([^\d\[]+?)(?:\s*\[.*)?',l)
  if not m:continue
  a,p,q,c=m.groups();a=a.strip();c=c.strip();a=ALIASES.get(a,a);c=ALIASES.get(c,c)
  require((a,c) not in games,'Partida duplicada');games[a,c]=(rd,int(p),int(q))
 require(len(games)==276 and {frozenset(x) for x in games}=={frozenset(x) for x in combinations(TEAMS,2)},'Pares incompletos')
 require({x for x,v in games.items() if v[0]==0}==MOVED,'Partidas deslocadas divergentes')
 require(Counter(x[0] for x in games.values())=={r:{15:11,18:10,19:9,20:9}.get(r,12) for r in range(1,24)}|{0:9},'Blocos da fonte divergentes')
 require(games['Náutico','Joinville']==(1,4,3) and games['Anapolina','América-RN']==(21,2,1),'Placares disciplinares divergentes')
 original_stats=tally(TEAMS,games)
 stats={n:v[:] for n,v in original_stats.items()}
 for n,p in ADJUSTMENTS.items():stats[n][0]+=p
 order=sorted(stats,key=lambda n:(-stats[n][0],-stats[n][2],stats[n][6]-stats[n][5],-stats[n][5]))
 rows=parse_table(h)
 require(tuple(order)==TEAMS and len(rows)==24 and [(i,ALIASES.get(n,n),v) for i,n,v,_ in rows]==[(i,n,stats[n]) for i,n in enumerate(order,1)],'Tabela RSSSF divergente')
 require([n for _,n,_,note in rows if 'Relegated' in note]==list(TEAMS[-2:]),'Descensos divergentes')
 # Both point-transfer cases are context; neither changes the relegation cut.
 for alt in (original_stats,stats):
  require(sorted(alt,key=lambda n:(-alt[n][0],-alt[n][2],alt[n][6]-alt[n][5],-alt[n][5]))[-2:]==list(TEAMS[-2:]),'Corte depende de sanção não independente')
 return order,stats,original_stats

def replay_destination(raw):
 s=original(raw,C_DIGEST)
 a=s.split('2003 2nd level (Série B)',1)[1].split('Teams qualified',1)[0]
 require('Gama (DF)' in a and 'União São João (SP)' in a,'Origens nominais incompletas')
 first=s.split('First Phase',1)[1].split('Second Phase',1)[0];parts=re.split(r'(?m)^\s*Group (\d+)\s*$',first)
 groups={int(parts[i]):parts[i+1] for i in range(1,len(parts),2)};out={}
 for g,(teams,aliases,label) in GROUPS.items():
  header,b=groups[g].split('Round 1',1);body,table=b.split('Table',1)
  require(label in header,'Identidade de destino ausente')
  games=parse_games('Round 1'+body,teams,6,2,aliases);stats=tally(teams,games)
  rows=parse_table(table);require(len(rows)==4 and {n:v for _,n,v,_ in rows}==stats,'Campanhas de destino divergentes')
  out[g]=stats
 return out
