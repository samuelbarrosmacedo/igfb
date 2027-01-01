"""Replay only the six B2004 descents and their C2005 first-round groups."""
from .serie_b_2005_archive import original,parse_games,tally,parse_table,require
import re
B_DIGEST='e57fdf4b588286b4e9428e3daf8a8dafa3191d96e7d565697c94472cb0c0e2e7'
C_DIGEST='144ccbf4134f82372353d07ffc8d3b7234077b5c4a81b5bb82c6ad11f453fd2e'
TEAMS=('Brasiliense','Náutico','Bahia','Ituano','Fortaleza','Marília','Avaí','Santa Cruz','Paulista','Caxias-RS','Portuguesa','Ceará','Anapolina','Santo André','CRB','São Raimundo-AM','Sport Recife','Vila Nova','América-RN','Remo','América-MG','Joinville','Mogi Mirim','Londrina')
ORIGIN_ALIASES={'Sport':'Sport Recife','São Raimundo':'São Raimundo-AM','Caxias':'Caxias-RS'}
DESCENTS=(('América-RN','RN','america_rn',6),('Remo','PA','remo',3),('América-MG','MG','america_mg',14),('Joinville','SC','joinville',15),('Mogi Mirim','SP','mogi_mirim',10),('Londrina','PR','londrina',11))
GROUPS={
 3:(('Abaeté','Remo','São Raimundo-RR','São José-AP'),{'São José':'São José-AP'},'Clube do Remo (Belém-PA)'),
 6:(('América-RN','Coruripe','Nacional-PB (Patos)','Vitória-PE'),{'Vitória':'Vitória-PE','Nacional-PB':'Nacional-PB (Patos)'},'América FC (Natal-RN)'),
 10:(('Atlético Sorocaba','Madureira','Mogi Mirim','Portuguesa-SP (Santos)'),{'Portuguesa':'Portuguesa-SP (Santos)'},'Mogi Mirim EC (Mogi Mirim-SP)'),
 11:(('CENE','Cianorte','Londrina','Operário-MS'),{'Operário':'Operário-MS'},'Londrina EC (Londrina-PR)'),
 14:(('América-MG','Cabofriense','Villa Nova','Volta Redonda'),{},'América FC (Belo Horizonte-MG)'),
 15:(('ADAP','Iraty','Joinville','Novo Hamburgo'),{},'Joinville EC (Joinville-SC)'),
}

def replay_origin(raw):
 s=original(raw,B_DIGEST).split('First Phase',1)[1].split('Second Phase',1)[0]
 h,b=s.split('Round 1',1)
 games=parse_games('Round 1'+b,TEAMS,23,12,ORIGIN_ALIASES,True)
 stats=tally(TEAMS,games)
 require(stats['Santo André'][0]==41 and 'Santo André lost 12 points' in h,'Sanção não demonstrada')
 stats['Santo André'][0]-=12
 order=sorted(stats,key=lambda n:(-stats[n][0],-stats[n][2],stats[n][6]-stats[n][5],-stats[n][5]))
 rows=parse_table(h)
 require(len(rows)==24 and [(i,ORIGIN_ALIASES.get(n,n),v) for i,n,v,_ in rows]==[(i,n,stats[n]) for i,n in enumerate(order,1)],'Campanhas originais divergentes')
 require(tuple(order)==TEAMS and [n for _,n,_,note in rows if 'Relegated' in note]==list(TEAMS[-6:]),'Seis descensos não conciliados')
 require(stats['Vila Nova'][0]==27 and stats['América-RN'][0]==26,'Corte divergente')
 return order,stats

def replay_destination(raw):
 s=original(raw,C_DIGEST)
 names=s.split('2004 2nd level (Série B)',1)[1].split('Teams qualified',1)[0]
 require(all(n in names for n,*_ in DESCENTS),'Lista de origem incompleta')
 first=s.split('First Phase',1)[1].split('Second Phase',1)[0]
 parts=re.split(r'(?m)^\s*Group (\d+)\s*$',first)
 groups={int(parts[i]):parts[i+1] for i in range(1,len(parts),2)}
 out={}
 # Scope: exactly these six groups and only their first stage.
 for g,(teams,aliases,label) in GROUPS.items():
  header,b=groups[g].split('Round 1',1);body,table=b.split('Table',1)
  require(label in header,'Identidade territorial de destino divergente')
  body=re.sub(r'(?m)\s+att:\s*[\d.]+\s*$', '',body)
  games=parse_games('Round 1'+body,teams,6,2,aliases)
  stats=tally(teams,games)
  if g==6:
   require(stats['Nacional-PB (Patos)'][0]==12 and 'Nacional lost 6 points' in table,'Sanção auxiliar de Patos não conciliada')
   stats['Nacional-PB (Patos)'][0]-=6
  rows=parse_table(table)
  require(len(rows)==4 and {n:v for _,n,v,_ in rows}==stats,'Campanhas de destino divergentes')
  out[g]=stats
 return out
