"""Reconstruct B2007 and four specific C2008 destination groups from originals."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
from itertools import permutations
import html,re

B_DIGEST='37b79279927d327864559c18c257d1d8b752d86242bb4e7fb3e06c945051ab62'
C_DIGEST='df39fe91b31b562a27349955ee4a04fe1ab0ad2c76a334165cc4ec0db1bb6aed'
TEAMS=('Coritiba','Ipatinga','Portuguesa','Vitória','Fortaleza','Marília','Criciúma','CRB','Brasiliense','São Caetano','Ponte Preta','Gama','Barueri','Santo André','Avaí','Ceará','Paulista','Santa Cruz','Remo','Ituano')
DEST_GROUPS={
 2:('Cristal','Remo','Holanda','Progresso'),
 5:('Campinense','Potiguar','Central','Santa Cruz-PE'),
 11:('América','Paulista','Duque de Caxias','Serra'),
 14:('Guarani','Linense','Ituano','Madureira'),
}
# B name, UF, catalogue ID, C name, group
DESCENTS=(('Paulista','SP','paulista_jundiai','Paulista',11),('Santa Cruz','PE','santa_cruz','Santa Cruz-PE',5),('Remo','PA','remo','Remo',2),('Ituano','SP','ituano','Ituano',14))

def require(condition,message):
 if not condition:raise ValueError(message)

def original(raw,digest):
 require(sha256(raw).hexdigest()==digest,'Original RSSSF alterado')
 s=raw.decode('latin1');require('You are free to copy' in s,'Licença RSSSF ausente')
 return html.unescape(re.sub('<[^>]+>',' ',s))

def parse_games(body,teams,rounds,per_round):
 games={};rd=1
 for l in body.splitlines():
  l=l.strip();m=re.match(r'Round (\d+)',l)
  if m:rd=int(m[1]);continue
  m=re.fullmatch(r'([^\d\[]+?)\s+(\d+)\s*[-–\x96]\s*(\d+)\s+([^\d\[]+?)(?:\s*\[.*)?',l)
  if not m:continue
  a,p,q,b=m.groups();a=a.strip();b=b.strip()
  # Venue annotation is local, not part of a club label.
  b=re.sub(r'\s*\(played in [^)]+\)$','',b)
  require((a,b) not in games,'Partida duplicada')
  games[a,b]=(rd,int(p),int(q))
 require(set(games)==set(permutations(teams,2)) and Counter(x[0] for x in games.values())=={r:per_round for r in range(1,rounds+1)},'Pares ou rodadas incompletos')
 return games

def tally(teams,games):
 stats={n:[0]*7 for n in teams}
 for (a,b),(_,p,q) in games.items():
  for n,h,v in ((a,p,q),(b,q,p)):
   x=stats[n];x[0]+=3*(h>v)+(h==v);x[1]+=1;x[2]+=h>v;x[3]+=h==v;x[4]+=h<v;x[5]+=h;x[6]+=v
 return stats

def parse_table(table):
 result=[]
 for ln in table.splitlines():
  m=re.match(r'^\s*(\d+)\.\s*(.+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*-\s*(\d+)\s+(\d+)(\s+.*)?$',ln)
  if m:
   pos,n,j,v,e,d,gf,ga,p,notes=m.groups()
   result.append((int(pos),n,[int(x) for x in (p,j,v,e,d,gf,ga)],(notes or '').strip()))
 return result

def replay_origin(raw):
 s=original(raw,B_DIGEST);header,body=s.split('Round 1',1)
 require('[-6]*' in header and 'Lost 6 points for fielding an ineligible player' in header,'Sanção de Marília não documentada')
 games=parse_games('Round 1'+body,TEAMS,38,10)
 stats=tally(TEAMS,games)
 require(stats['Marília'][0]==59,'Pontos em campo do Marília divergentes')
 stats['Marília'][0]-=6
 order=sorted(stats,key=lambda n:(-stats[n][0],-stats[n][2],stats[n][6]-stats[n][5],-stats[n][5]))
 require(tuple(order)==TEAMS,'Ordem do arquivo divergente')
 table=parse_table(header.split('Table',1)[1]);require(len(table)==20,'Tabela impressa incompleta')
 diffs=[]
 for pos,n,v,notes in table:
  require(order[pos-1]==n,'Identidade na tabela diverge')
  if stats[n]!=v:diffs.append((n,v,stats[n]))
  require(('Relegated' in notes)==(pos>=17),'Rótulo de descenso diverge')
 require(diffs==[('Ituano',[33,38,8,9,20,41,74],[33,38,8,9,21,41,74])],'Discrepância impressa não conciliada')
 require(stats['Ceará'][0]==50 and stats['Paulista'][0]==45,'Corte esportivo divergente')
 return order,stats,diffs

def replay_destination(raw):
 s=original(raw,C_DIGEST)
 source=s.split('Clubs relegated from the  Série B 2007 :',1)[1].split('Teams qualified',1)[0]
 require(tuple(x.strip() for x in source.splitlines() if x.strip())==('Paulista-SP','Santa Cruz-PE','Remo-PA','Ituano-SP'),'Origem nominal C2008 divergente')
 first=s.split('FIRST STAGE:',1)[1].split('SECOND STAGE:',1)[0]
 parts=re.split(r'(?m)^Group (\d+)\s*$',first)
 groups={int(parts[i]):parts[i+1] for i in range(1,len(parts),2)}
 out={}
 expected_labels={2:'C do Remo (Belém-PA)',5:'Santa Cruz FC (Recife-PE)',11:'Paulista FC (Jundiaí-SP)',14:'Ituano Sociedade de F Ltda. (Itu-SP)'}
 for g,teams in DEST_GROUPS.items():
  b=groups[g];p,rest=b.split('Round 1',1)
  require(expected_labels[g] in p,'Identidade territorial no destino diverge')
  body,table=rest.split('Table:',1)
  games=parse_games('Round 1'+body,teams,6,2);stats=tally(teams,games)
  rows=parse_table(table)
  require(len(rows)==4 and {r[1] for r in rows}==set(teams),'Tabela de grupo incompleta')
  require(all(stats[n]==v for _,n,v,_ in rows),'Campanhas do destino divergem')
  out[g]=stats
 return out
