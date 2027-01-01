"""Reconstruct B2002 sporting descents, preserving Malutrom's separate withdrawal."""
from .serie_b_2005_archive import original,parse_games,tally,parse_table,require
from itertools import combinations
from collections import Counter
import re
B_DIGEST='a2b8beb76fe39e83dc91a8f5ba1ccbdbc9cfa0f9905a0999bfe862ca0761c215'
C_DIGEST='f39adf317014ac87556344e359c4e46f0089c6daa19cf448b68d38af1d3733db'
TEAMS=('Criciúma','Sport Recife','Fortaleza','Santa Cruz','Avaí','América-MG','Jundiaí','Remo','CRB','América-RN','Mogi Mirim','Joinville','Ceará','Caxias','Vila Nova','União São João','Anapolina','Londrina','São Raimundo-AM','Náutico','Americano','Botafogo-SP','Sampaio Corrêa','Guarany-CE','XV de Novembro (Pirac.)','Bragantino')
ALIASES={'Sport':'Sport Recife','São Raimundo':'São Raimundo-AM','Guarany':'Guarany-CE','Botafogo':'Botafogo-SP','XV de Novembro':'XV de Novembro (Pirac.)'}
DESCENTS=(('Americano','RJ','americano_campos',20),('Botafogo-SP','SP','botafogo_sp',23),('Sampaio Corrêa','MA','sampaio_correa_ma',4),('Guarany-CE','CE','guarany_sobral',6),('XV de Novembro (Pirac.)','SP','xv_piracicaba',25),('Bragantino','SP','bragantino',17))
GROUPS={
4:(('Imperatriz','Sampaio Corrêa','Santa Inês'),{},'Sampaio Corrêa FC (São Luís, MA)'),
6:(('Itapipoca','Guarany-CE','Ferroviário-CE'),{'Guarany':'Guarany-CE','Ferroviário':'Ferroviário-CE'},'Guarany SC (Sobral, CE)'),
17:(('Bragantino','Rio Branco-MG','Uberaba'),{},'CA Bragantino (Bragança Paulista, SP)'),
20:(('Americano','Macaé','Portuguesa-RJ','Rio Branco-RJ'),{},'Americano FC (Campos, RJ)'),
23:(('Botafogo-SP','Comercial-SP','Sertãozinho'),{'Botafogo':'Botafogo-SP'},'Botafogo FC (Ribeirão Preto, SP)'),
25:(('Internacional (Limeira)','Ituano','XV de Novembro (Pirac.)'),{'XV de Novembro':'XV de Novembro (Pirac.)','Internacional':'Internacional (Limeira)'},'EC XV de Novembro (Piracicaba, SP)')}
MOVED={('América-RN','Londrina'),('Guarany-CE','Avaí'),('Mogi Mirim','Fortaleza')}
BLOCKS={24:20,22:4,23:6,1:12,2:12,10:12,17:12,20:12,21:11,0:3}

def replay_origin(raw):
 full=original(raw,B_DIGEST)
 require('withdrew - Guarany SC (Sobral-CE) were called as replacements' in full,'Contexto de substituição ausente')
 s=full.split('First Phase',1)[1].split('Quarterfinals',1)[0]
 h,b=s.split('Round 1',1);games={};rd=1
 for l in ('Round 1'+b).splitlines():
  l=l.strip();m=re.match(r'Round (\d+)',l)
  if m:rd=int(m[1]);continue
  if l=='Moved Matches':rd=0;continue
  m=re.fullmatch(r'([^\d\[]+?)\s+(\d+)\s*[-–\x96]\s*(\d+)\s+([^\d\[]+?)(?:\s*\[.*)?',l)
  if not m:continue
  a,p,q,c=m.groups();a=a.strip();c=c.strip();a=ALIASES.get(a,a);c=ALIASES.get(c,c)
  require((a,c) not in games,'Partida duplicada');games[a,c]=(rd,int(p),int(q))
 require(len(games)==325 and {frozenset(x) for x in games}=={frozenset(x) for x in combinations(TEAMS,2)},'Pares incompletos')
 require({x for x,v in games.items() if v[0]==0}==MOVED,'Deslocados divergentes')
 require(Counter(x[0] for x in games.values())=={r:BLOCKS.get(r,13) for r in range(27)},'Blocos da fonte divergentes')
 stats=tally(TEAMS,games);rows=parse_table(h);second=parse_table(b)
 order=sorted(stats,key=lambda n:(-stats[n][0],-stats[n][2],stats[n][6]-stats[n][5],-stats[n][5]))
 require(tuple(order)==TEAMS and len(rows)==26 and len(second)==26 and all([(i,n,stats[n]) for i,n,_,_ in r]==[(i,n,v) for i,n,v,_ in r] for r in (rows,second)),'Campanhas divergentes')
 require([n for _,n,_,note in rows if 'Relegated' in note]==list(TEAMS[-6:]),'Corte divergente')
 require(stats['Náutico'][:3]==stats['Americano'][:3]==[32,25,9] and stats['Náutico'][5]-stats['Náutico'][6]==3 and stats['Americano'][5]-stats['Americano'][6]==-2,'Desempate divergente')
 return order,stats

def replay_destination(raw):
 s=original(raw,C_DIGEST);require('6 relegated clubs' in s.split('First Phase',1)[0],'Origens incompletas')
 first=s.split('First Phase',1)[1].split('Second Phase',1)[0];parts=re.split(r'(?m)^\s*Group (\d+)\s*$',first)
 groups={int(parts[i]):parts[i+1] for i in range(1,len(parts),2)};out={};discrepancies=[]
 for g,(teams,aliases,label) in GROUPS.items():
  header,b=groups[g].split('Round 1',1);body,table=b.split('Table',1)
  require(label in header,'Identidade de destino ausente')
  if g==17:require('Guaxupé' in header and 'withdrew' in header,'Desistência contextual não identificada')
  games=parse_games('Round 1'+body,teams,6,1 if len(teams)==3 else 2,aliases);stats=tally(teams,games)
  rows=parse_table(table);require(len(rows)==len(teams),'Tabela de destino incompleta')
  normalized=[(i,'XV de Novembro (Pirac.)' if g==25 and n=='XV de Novembro (Piracic.)' else n,v,note) for i,n,v,note in rows]
  require(set(teams)=={n for _,n,_,_ in normalized},'Nomes de destino divergentes')
  discrepancies.extend((g,n,v,stats[n]) for _,n,v,_ in normalized if v!=stats[n])
  accepted=[n for _,n,_,note in normalized if '(-)' in note];require(accepted==[n for n,_,_,gn in DESCENTS if gn==g],'Origem nominal divergente')
  out[g]=stats
 require(discrepancies==[(17,'Uberaba',[4,4,1,1,2,3,5],[4,4,1,1,2,2,4])],'Divergências impressas inesperadas')
 return out,discrepancies
