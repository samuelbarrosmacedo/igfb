"""Reconstruct B2006 and four specific C2007 destination groups from originals."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
from itertools import permutations
import html,re

B_DIGEST='6e429840912478e677a072eecf64deb0aa673ed72549e5ae0a24394b0fbd614b'
C_DIGEST='b8707818a71a1e926bf1ce7c6494f080787338ff95f53084f3d2c259ded056a9'
TEAMS=('Atlético-MG','Sport Recife','Náutico','América-RN','Paulista','Coritiba','Santo André','Brasiliense','Marília','Ituano','Gama','Remo','Avaí','Portuguesa','Ceará','CRB','Paysandu','Guarani','São Raimundo-AM','Vila Nova')
ORIGIN_ALIASES={'Atlético':'Atlético-MG','Sport':'Sport Recife','América':'América-RN','São Raimundo':'São Raimundo-AM'}
DEST_GROUPS={
 2:('Nacional-AM','Amapá','São Raimundo-AM','Tuna Luso'),
 3:('Ananindeua','Araguaína','Imperatriz','Paysandu'),
 10:('Vila Nova-GO','Jaciara','Itumbiara','Esportivo Guará'),
 11:('América-RJ','Jaguaré','Guarani','Tupi'),
}
DESCENTS=(('Paysandu','PA','paysandu','Paysandu',3),('Guarani','SP','guarani','Guarani',11),('São Raimundo-AM','AM','sao_raimundo_am','São Raimundo-AM',2),('Vila Nova','GO','vila_nova_go','Vila Nova-GO',10))

def require(condition,message):
 if not condition:raise ValueError(message)

def original(raw,digest):
 require(sha256(raw).hexdigest()==digest,'Original RSSSF alterado')
 s=raw.decode('latin1');require('You are free to copy' in s,'Licença RSSSF ausente')
 return html.unescape(re.sub('<[^>]+>',' ',s))

def parse_games(body,teams,rounds,per_round,aliases=None):
 aliases=aliases or {}
 games={};rd=1
 for l in body.splitlines():
  l=l.strip();m=re.match(r'Round (\d+)',l)
  if m:rd=int(m[1]);continue
  m=re.fullmatch(r'([^\d\[]+?)\s+(\d+)\s*[-–\x96]\s*(\d+)\s+([^\d\[]+?)(?:\s*\[.*)?',l)
  if not m:continue
  a,p,q,b=m.groups();a=a.strip();b=b.strip()
  # Venue annotation is local, not part of a club label.
  b=re.sub(r'\s*\(played in [^)]+\)$','',b)
  a=aliases.get(a,a);b=aliases.get(b,b)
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
  m=re.match(r'^\s*(\d+)\.\s*(.+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*-\s*(\d+)\s+(-?\d+)(\s+.*)?$',ln)
  if m:
   pos,n,j,v,e,d,gf,ga,p,notes=m.groups()
   result.append((int(pos),n,[int(x) for x in (p,j,v,e,d,gf,ga)],(notes or '').strip()))
 return result

def replay_origin(raw):
 s=original(raw,B_DIGEST);header,body=s.split('Round 1',1)
 require('FIFA penalised Guarani with a 3 points deduction' in header,'Sanção FIFA omitida')
 games=parse_games('Round 1'+body,TEAMS,38,10,ORIGIN_ALIASES)
 require(games['Ituano','Vila Nova']==(22,1,0) and "Ricardo Lopes 14'; Germano 76'" in body,'Discrepância do jogo da rodada 22 não localizada')
 uncorrected=tally(TEAMS,games)
 require(uncorrected['Ituano']==[52,38,13,13,12,49,47] and uncorrected['Vila Nova']==[41,38,11,8,19,44,68],'Valores antes da correção divergentes')
 games['Ituano','Vila Nova']=(22,1,1)
 stats=tally(TEAMS,games)
 require(stats['Guarani'][0]==47,'Pontos em campo do Guarani divergentes')
 stats['Guarani'][0]-=3
 order=sorted(stats,key=lambda n:(-stats[n][0],-stats[n][2],stats[n][6]-stats[n][5],-stats[n][5]))
 require(tuple(order)==TEAMS,'Ordem final divergente')
 table=parse_table(header.split('Table',1)[1]);require(len(table)==20,'Tabela impressa incompleta')
 for pos,n,v,notes in table:
  require(order[pos-1]==n and stats[n]==v,'Campanha não concilia com tabela')
  require(('Relegated' in notes)==(pos>=17),'Rótulo de descenso diverge')
 require(stats['CRB'][:3]==[44,38,12] and stats['Paysandu'][:3]==[44,38,12]
         and stats['Guarani'][:3]==[44,38,11] and (stats['CRB'][5]-stats['CRB'][6])==-6
         and (stats['Paysandu'][5]-stats['Paysandu'][6])==-19,'Corte por vitórias e saldo divergente')
 return order,stats

def replay_destination(raw):
 s=original(raw,C_DIGEST)
 source=s.split('Clubs relegated from the  2006 2nd level (Série B) :',1)[1].split('Teams qualified',1)[0]
 require(tuple(x.strip() for x in source.splitlines() if x.strip())==('Paysandu-PA','Guarani-SP','São Raimundo-AM','Vila Nova-GO'),'Origem nominal C2007 divergente')
 first=s.split('First Phase',1)[1].split('Second Phase',1)[0]
 parts=re.split(r'(?m)^Group (\d+)\s*$',first)
 groups={int(parts[i]):parts[i+1] for i in range(1,len(parts),2)}
 out={}
 expected_labels={2:'São Raimundo EC (Manaus-AM)',3:'Paysandu SC (Belém-PA)',10:'Vila Nova FC (Goiânia-GO)',11:'Guarani FC (Campinas-SP)'}
 for g,teams in DEST_GROUPS.items():
  b=groups[g];p,rest=b.split('Round 1',1)
  require(expected_labels[g] in p,'Identidade territorial no destino diverge')
  body,table=rest.split('Table',1)
  games=parse_games('Round 1'+body,teams,6,2,{'Vila Nova':'Vila Nova-GO'} if g==10 else {})
  stats=tally(teams,games)
  rows=parse_table(table)
  require(len(rows)==4 and {r[1] for r in rows}==set(teams),'Tabela de grupo incompleta')
  if g==3:
   require('Araguaína lost 12 points' in table and stats['Araguaína'][0]==11,'Penalidade impressa Araguaína não encontrada')
   # Preserve the printed deduction for group-table reconciliation only;
   # it was contested/reversed/suspended, and is not an accepted result.
   stats['Araguaína'][0]-=12
  diffs=[(n,v,stats[n]) for _,n,v,_ in rows if stats[n]!=v]
  require(diffs==([('Ananindeua',[9,6,2,3,1,6,5],[9,6,2,3,1,6,6])] if g==3 else []),'Divergência não conciliada no grupo de destino')
  out[g]=stats
 return out
