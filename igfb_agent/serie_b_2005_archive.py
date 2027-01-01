"""Reconstruct B2005 and six specific C2006 destination groups from originals."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
from itertools import permutations,combinations
import html,re

B_DIGEST='f711c6eed4f252bcebbdf810d8696ee9daff44068c0cb876b53c59c6a43b1867'
C_DIGEST='32ac5a8b10a041d1e5505643add459af38c4e0931ae55defe8056582cfa8c99a'
TEAMS=('Santa Cruz','Marília','Guarani','Grêmio','Santo André','Portuguesa','Náutico','Avaí','Vila Nova','Ituano','Ceará','CRB','Gama','São Raimundo-AM','Paulista','Sport Recife','Vitória','Bahia','Anapolina','União Agrícola Barbarense','Criciúma','Caxias-RS')
ORIGIN_ALIASES={'Sport':'Sport Recife','São Raimundo':'São Raimundo-AM','União Barbarense':'União Agrícola Barbarense','Caxias':'Caxias-RS'}
DEST_GROUPS={
 7:('Bahia','Colo-Colo','Confiança-SE','CSA'),
 8:('Coruripe','Ipitanga','Olímpico Pirambu','Vitória-BA'),
 9:('Anapolina','Coxim','Jataiense','Luziânia'),
 13:('Cabofriense','Madureira','Rio Branco-SP','União Agrícola Barbarense'),
 15:('Caxias-RS','Joinville','Rio Branco-PR','Ulbra-RS'),
 16:('Brasil (Pelotas)','Criciúma','Marcílio Dias','Novo Hamburgo'),
}
DESCENTS=(('Vitória','BA','vitoria','Vitória-BA',8),('Bahia','BA','bahia','Bahia',7),('Anapolina','GO','anapolina_go_historico','Anapolina',9),('União Agrícola Barbarense','SP','uniao_barbarense','União Agrícola Barbarense',13),('Criciúma','SC','criciuma','Criciúma',16),('Caxias-RS','RS','caxias','Caxias-RS',15))

def require(condition,message):
 if not condition:raise ValueError(message)

def original(raw,digest):
 require(sha256(raw).hexdigest()==digest,'Original RSSSF alterado')
 s=raw.decode('latin1');require('You are free to copy' in s,'Licença RSSSF ausente')
 return html.unescape(re.sub('<[^>]+>',' ',s))

def parse_games(body,teams,rounds,per_round,aliases=None,single_round=False):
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
 required=(len(games)==len(list(combinations(teams,2))) and {frozenset(x) for x in games}=={frozenset(x) for x in combinations(teams,2)}) if single_round else set(games)==set(permutations(teams,2))
 require(required and Counter(x[0] for x in games.values())=={r:per_round for r in range(1,rounds+1)},'Pares ou rodadas incompletos')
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
 s=original(raw,B_DIGEST).split('First Phase',1)[1].split('Second Phase',1)[0]
 header,body=s.split('Round 1',1)
 games=parse_games('Round 1'+body,TEAMS,21,11,ORIGIN_ALIASES,True)
 stats=tally(TEAMS,games)
 order=sorted(stats,key=lambda n:(-stats[n][0],-stats[n][2],stats[n][6]-stats[n][5],-stats[n][5]))
 printed=parse_table(header.split('Table',1)[1]);require(len(printed)==22,'Tabela impressa incompleta')
 diffs=[(n,v,stats[n]) for _,n,v,_ in printed if stats[n]!=v]
 require(tuple(order)==TEAMS and not diffs and [n for pos,n,_,note in printed if 'Relegated' in note]==list(TEAMS[-6:]),'Corte ou campanhas impressas divergem')
 require(stats['Sport Recife'][:3]==[27,21,8] and stats['Vitória'][:3]==[27,21,7],'Desempate por vitórias do corte diverge')
 return order,stats,diffs

def replay_destination(raw):
 s=original(raw,C_DIGEST)
 source=s.split('Clubs relegated from the  2005 2nd level (Série B) :',1)[1].split('Teams qualified',1)[0]
 require(all(x in source for x in ('Anapolina (GO)','Bahia (BA)','Caxias (RS)','Criciúma (SC)','União Agrícola Barbarense (SP)','Vitória (BA)')),'Originários nominais incompletos')
 first=s.split('First Phase',1)[1].split('Second Phase',1)[0]
 parts=re.split(r'(?m)^\s*Group (\d+)\s*$',first)
 groups={int(parts[i]):parts[i+1] for i in range(1,len(parts),2)}
 out={}
 for g,teams in DEST_GROUPS.items():
  b=groups[g];p,rest=re.split(r'Round 1',b,maxsplit=1)
  body,table=re.split(r'Table',rest,maxsplit=1)
  aliases={7:{'Confiança':'Confiança-SE'},13:{'União Barbarense':'União Agrícola Barbarense'},15:{'Caxias':'Caxias-RS'},16:{'Brasil':'Brasil (Pelotas)'}}.get(g,{})
  games=parse_games('Round 1'+body,teams,6,2,aliases)
  stats=tally(teams,games);rows=parse_table(table)
  require(len(rows)==4 and {n for _,n,_,_ in rows}==set(teams),'Tabela destino incompleta')
  diffs=[(n,v,stats[n]) for _,n,v,_ in rows if stats[n]!=v]
  require(not diffs,'Campanhas de destino divergem')
  labels={7:'EC Bahia (Salvador, BA)',8:'EC Vitória (Salvador, BA)',9:'AA Anapolina (Anápolis, GO)',13:'União A Barbarense FC (Santa Bárbara dOeste, SP)',15:'SER Caxias S (Caxias do Sul, RS)',16:'Criciúma EC (Criciúma, SC)'}
  require(labels[g] in p,'Identidade territorial no grupo diverge')
  out[g]=stats
 return out
