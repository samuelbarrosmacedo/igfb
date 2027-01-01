"""B2001: two regional groups and two actual relegation playoffs."""
from .serie_b_2005_archive import original,parse_games,tally,parse_table,require
from itertools import permutations
import re
B_DIGEST='550543db23776de92f74235893a5b5b87269d77518cf9bcfc3b576ff6aa66e58'
C_DIGEST='9dd785928ac1705ce4afbd91447d465b14f03a887d92ea56a6ddc958fbb0318a'
GROUPS=(
 ('Paysandu','Ceará','Náutico','CRB','Fortaleza','São Raimundo','América-RN','Anapolina','Remo','Sampaio Corrêa','Sergipe','Tuna Luso','ABC','Nacional-AM'),
 ('Caxias','Figueirense','Avaí','União São João','Joinville','Vila Nova','Americano','Londrina','Bragantino','XV de Novembro (Pirac.)','Malutrom','Criciúma','Desportiva','Serra'))
ALIASES={'América':'América-RN','Nacional':'Nacional-AM','XV de Novembro':'XV de Novembro (Pirac.)'}
DESCENTS=(('ABC','RN','abc_rn','direct',5),('Nacional-AM','AM','nacional_am','direct',1),('Desportiva','ES','desportiva_es','direct',8),('Serra','ES','serra_es','direct',None),('Tuna Luso','PA','tuna_luso','playoff',2),('Sergipe','SE','sergipe','playoff',6))
DEST={
1:(('Nacional-AM','Atlético Roraima','Rio Negro-AM','Ji-Paraná','Andirá'),{'Nacional':'Nacional-AM','Rio Negro':'Rio Negro-AM'},10,'Nacional FC (Manaus, AM)'),
2:(('Tuna Luso','Tocantinópolis','Ypiranga-AP','Águia de Marabá'),{'Ypiranga':'Ypiranga-AP'},6,'Tuna Luso B (Belém, PA)'),
5:(('Treze','ABC','Atlético Cajazeirense','Botafogo-PB'),{'Botafogo':'Botafogo-PB','Atl.Cajazeirense':'Atlético Cajazeirense'},6,'ABC FC (Natal, RN)'),
6:(('Confiança-SE','CSA','Corinthians Alagoano','Sergipe'),{'Confiança':'Confiança-SE','Corinthians':'Corinthians Alagoano'},6,'CS Sergipe (Aracaju, SE)'),
8:(('Ipatinga','Tupi','Rio Branco-ES'),{},6,'Desportiva C S/A (Cariacica, ES) - withdrew')}

def replay_origin(raw):
 s=original(raw,B_DIGEST);part=s.split('North-Northeastern Group',1)[1].split('Relegation Playoffs',1)[0];out={}
 for i,(teams,seg) in enumerate(zip(GROUPS,part.split('South-Southeastern Group')),1):
  head,rest=seg.split('[Aug',1);body,tail=rest.split('Table',1);g={}
  for l in ('[Aug'+body).splitlines():
   m=re.fullmatch(r'([^\d\[]+?)\s+(\d+)\s*[-–\x96]\s*(\d+)\s+([^\d\[]+?)(?:\s*\[.*)?',l.strip())
   if not m:continue
   a,p,q,b=m.groups();a=a.strip();b=b.strip();a=ALIASES.get(a,a);b=ALIASES.get(b,b)
   require((a,b) not in g,'Partida duplicada');g[a,b]=(0,int(p),int(q))
  require(len(g)==182 and set(g)==set(permutations(teams,2)),'Pares de grupo incompletos')
  st=tally(teams,g)
  if i==2:
   require(st['XV de Novembro (Pirac.)'][0]==38 and 'Lost 5 points' in seg,'Sanção XV não conciliada')
   st['XV de Novembro (Pirac.)'][0]-=5
  order=sorted(st,key=lambda n:(-st[n][0],-st[n][2],st[n][6]-st[n][5],-st[n][5]))
  rows=parse_table(head);second=parse_table(tail)
  require(tuple(order)==teams and rows==second and [(i,n,st[n]) for i,n,_,_ in rows]==[(i,n,v) for i,n,v,_ in rows],'Tabela não conciliada')
  require([n for _,n,_,note in rows if note=='Relegated']==list(teams[-2:]) and [n for _,n,_,note in rows if note=='Relegation playoff']==list(teams[-4:-2]),'Cortes regionais divergentes')
  out[i]=st
 playoff=s.split('Relegation Playoffs',1)[1].split('Quarterfinals',1)[0]
 require(re.search(r'Tuna Luso\s+1-0\s+0-2\s+Malutrom',playoff) and re.search(r'Criciúma\s+3-1\s+0-0\s+Sergipe',playoff) and 'Tuna Luso and Sergipe are relegated' in playoff,'Repescagem divergente')
 return out,{'Tuna Luso':{'opponent':'Malutrom','legs':[[1,0],[0,2]],'aggregate':[1,2]},'Sergipe':{'opponent':'Criciúma','legs':[[1,3],[0,0]],'aggregate':[1,3]}}

def replay_destination(raw):
 s=original(raw,C_DIGEST);first=s.split('First Phase',1)[1].split('Second Phase',1)[0]
 require('Serra' not in first,'Serra aparece no destino, revisar ausência')
 parts=re.split(r'(?m)^\s*Group (\d+)\s*$',first);groups={int(parts[i]):parts[i+1] for i in range(1,len(parts),2)};out={};diff=[]
 for g,(teams,aliases,rounds,label) in DEST.items():
  header,b=groups[g].split('Round 1',1);body,table=b.split('Table',1)
  require(label in header,'Identidade de destino ausente')
  if g==5:require('Central SC (Caruaru, PE) - withdrew' in header,'Substituição contextual ausente')
  games=parse_games('Round 1'+body,teams,rounds,1 if len(teams)==3 else 2,aliases);stats=tally(teams,games)
  rows=parse_table(table);require({n for _,n,_,_ in rows}==set(teams) and len(rows)==len(teams),'Tabela destino incompleta')
  diff.extend((g,n,v,stats[n]) for _,n,v,_ in rows if v!=stats[n]);out[g]=stats
 require(diff==[(2,'Tuna Luso',[11,6,3,2,1,8,5],[11,6,3,2,1,9,6]),(2,'Águia de Marabá',[4,6,1,1,4,6,9],[4,6,1,1,4,7,10])],'Divergências impressas inesperadas')
 return out,diff
