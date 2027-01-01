"""Reconstituição documental da Divisão Especial 1988 e destino 1989, sem canonicalizar quedas anuladas."""
import json,re
from collections import Counter
from hashlib import sha256
from itertools import permutations
from pathlib import Path
from .serie_b_2005_archive import original,require
from .serie_b_context_1989_1990 import B_DIGEST as DEST_DIGEST

ROOT=Path(__file__).resolve().parents[1]
AID='rsssf-serie-b-1988-original'
B_DIGEST='a91baa9277c5684531b916fd24c8160fd5f6100f8adb03b4f2e2ac504ec59547'
RECEIPT='contexto-b1988-1989-recibo.json'
RECEIPT_DIGEST='98cb5e6dcf0a25ac6786918698164653ae822e80b24accbc209bd9e739f71e3c'
SOURCES={
 'origin':{'url':'https://www.rsssfbrasil.com/tablesae/br1988l2.htm','scope':'RSSSF Brasil, Ricardo Pontes, Santiago Reis da Cruz e Marcelo Leme de Arruda; original licenciado com atribuição.'},
 'destination':{'url':'https://www.rsssfbrasil.com/tablesae/br1989l2.htm','scope':'RSSSF Brasil; original versionado, presença efetiva na Divisão Especial 1989.'},
 'extinction':{'url':'https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22258.pdf#page=11','scope':'O Liberal, 29/03/1989: extinção da divisão de acesso, ampliação projetada da Especial; Central em vez de Pelotas na lista nominal.'},
 'central_conflict':{'url':'https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22191.pdf#page=43','scope':'Balanço contemporâneo: Rio Branco, Uberlândia, Treze e Central; divergência de quarto clube em relação às tabelas RSSSF.'},
 'preliminary_retention':{'url':'https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22287.pdf#page=12','scope':'O Liberal, 27/04/1989: Pelotas entre os confirmados como retidos. Não confundir lista prevista e participação efetiva.'},
 'expanded_96':{'url':'https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22379.pdf#page=63','scope':'Jornal da Loto, 28/07/1989, p. 3: expansão a 96 clubes e cinco nomes provenientes da Especial 1988.'},
 'rio_branco_identity':{'url':'https://futebolcapixaba.com/time/rio-branco-atletico-clube/','scope':'FES: clube fundado em Vitória e estádio Kleber Andrade em Cariacica inaugurado em 1983. Não criar clube distinto por município do roster.'},
 'complementary':{'url':'https://www.bolanaarea.com/serie_b_1988.htm','scope':'Compilação com regra de último por grupo e Pelotas na lista, sem presumir independência da RSSSF.'},
}
NAMES=['Náutico','Nautico','Ceará','Central','Catuense','Treze','Fluminense','Juventus','Valeriodoce','América','Ponte Preta','Americano','Rio Branco','Operário','Operario','Uberlândia','Grêmio Maringá','Internacional','Atlético','Botafogo','Caxias','Joinville','Pelotas','Avaí','Londrina','Juventude']
ALIASES={'Nautico':'Náutico','Fluminense':'Fluminense-BA','América':'América-MG','Rio Branco':'Rio Branco-ES','Operário':'Operário-MS','Operario':'Operário-MS','Internacional':'Internacional-SP','Atlético':'Atlético-GO','Botafogo':'Botafogo-SP'}
NOMINAL={'Treze':('C','E','Treze Futebol Clube (Campina Grande-PB)'), 'Rio Branco-ES':('D','H','Rio Branco Atlético Clube (Cariacica-ES)'), 'Uberlândia':('E','I','Uberlândia Esporte Clube (Uberlândia-MG)'), 'Pelotas':('F','Q','Esporte Clube Pelotas (Pelotas-RS)'), 'Central':('C','F','Central Sport Club (Caruaru-PE)')}

def expected_receipt(raw,raw_dest):
 s=original(raw,B_DIGEST)
 part=s.split('First Phase',1)[1].split('Final Match',1)[0]
 parts=re.split(r'(?m)^\s*Group ([C-L])\s*$',part)
 rx='|'.join(re.escape(n).replace(r'\ ',r'\s+') for n in sorted(NAMES,key=len,reverse=True))
 pattern=rf'(?<!\w)({rx})\s+(\d+)\s*-\s*(\d+)\s+({rx})(?!\w)(?:\s*\[pen\s+(\d+)\s*-\s*(\d+)\])?'
 groups={}
 for i in range(1,len(parts),2):
  grp=parts[i];body=parts[i+1]
  if grp=='L':body,final=body.split('Final Phase',1)
  groups[grp]=body.split('Table',1)
 groups['Final']=final.split('Table',1)
 result={}
 for grp,(body,table) in groups.items():
  games=[]
  for m in re.finditer(pattern,body):
   a,x,y,b,p,q=m.groups();a=' '.join(a.split());b=' '.join(b.split())
   a=ALIASES.get(a,a);b=ALIASES.get(b,b);games.append([a,int(x),int(y),b,int(p) if p else None,int(q) if q else None])
  rows=[]
  for m in re.finditer(r'(?m)^\s*(\d+)\s*-\s*([^\d\n]+?)\s+(\d+)\s+(\d+)\s+(\d+)\s*/\s*(\d+)\s+(\d+)\s+(\d+)\s*-\s*(\d+)\s+(\d+)\s*(Promoted, Qualified|Qualified|Relegated)?',table):
   pos,n,j,w,pw,pl,l,gf,ga,pts,note=m.groups();rows.append([int(pos),n.strip(),[int(x) for x in (pts,j,w,pw,pl,l,gf,ga)],note or ''])
  teams={n for _,n,_,_ in rows};stats={n:[0]*8 for n in teams}
  require(len(teams)==len(rows)==(6 if grp in 'CDEF' else 3 if grp=='I' else 4),'Roster B1988 divergente')
  for a,x,y,b,p,q in games:
   require(a in teams and b in teams and a!=b and (x==y)==(p is not None) and (p is None or p!=q),'Partida ou pênaltis inválidos')
   for t,gf,ga,pf,pa in ((a,x,y,p,q),(b,y,x,q,p)):
    z=stats[t];z[0]+=3 if gf>ga else 2 if gf==ga and pf>pa else 1 if gf==ga else 0;z[1]+=1;z[2]+=int(gf>ga);z[3]+=int(pf>pa) if gf==ga else 0;z[4]+=int(pf<pa) if gf==ga else 0;z[5]+=int(gf<ga);z[6]+=gf;z[7]+=ga
  pairs=Counter((x[0],x[3]) for x in games)
  missing=sorted([list(x) for x in set(permutations(teams,2))-set(pairs)])
  repeated=sorted([[*x,n] for x,n in pairs.items() if n>1])
  require(len(games)==len(teams)*(len(teams)-1),'Contagem B1988 divergente')
  diff=[[n,v,stats[n]] for _,n,v,_ in rows if v!=stats[n]]
  require((missing,repeated,diff)==([['Avaí','Juventude']],[['Juventude','Avaí',2]],[['Pelotas',[10,10,2,1,2,5,8,12],[10,10,2,1,2,5,7,11]]]) if grp=='F' else not missing and not repeated and not diff,'Divergência B1988 não prevista')
  result[grp]={'games':games,'campaigns':stats,'printed':rows,'missing_pairs':missing,'repeated_pairs':repeated,'differences':diff}
 require(list(result)==list('CDEFGHIJKL')+['Final'],'Grupos B1988 incompletos')
 require(sum(len(x['games']) for x in result.values())==198,'Total B1988 divergente')
 require({n for grp in 'CDEF' for _,n,_,note in result[grp]['printed'] if note=='Relegated'}==set(NOMINAL)-{'Central'},'Quedas nominais divergentes')
 require('Ceará abandoned the competition' in s,'Contexto abandono ausente')
 require('Ponte Preta' in s.split('NOTE:',1)[1].split('Final Match',1)[0] and 'CBF decided to award the promotion to Náutico' in s.replace('\r','').replace('\n',' '),'Contexto promoção divergente')
 dest=original(raw_dest,DEST_DIGEST)
 parts=re.split(r'(?m)^\s*Group ([A-Z])\s*$',dest.split('First Phase',1)[1].split('Second Phase',1)[0])
 dest_groups={parts[i]:parts[i+1].split('Participants',1)[1].split('[',1)[0] for i in range(1,len(parts),2)}
 retained=[]
 for tag,(og,dg,name) in NOMINAL.items():
  require(sum(name in v for v in dest_groups.values())==1 and name in dest_groups[dg],'Retenção B1989 divergente')
  retained.append({'origin_name':tag,'origin_group':og,'destination_group':dg,'destination_name':name,'nominal_archive':tag!='Central','nominal_press':tag!='Pelotas'})
 return {'status':'documentary_context','source_sha256':{'b1988':B_DIGEST,'b1989':DEST_DIGEST},'groups':result,'retained':retained,'effective_descents':0,'canonical_results':[],'sources':SOURCES}

def build_context(root=ROOT):
 e=Path(root)/'docs/evidence';raw=(e/RECEIPT).read_bytes()
 require(sha256(raw).hexdigest()==RECEIPT_DIGEST,'Recibo B1988 alterado')
 r=expected_receipt((e/f'{AID}.bin').read_bytes(),(e/'rsssf-serie-b-1989-original.bin').read_bytes())
 require(json.loads(raw)==r,'Recibo B1988 divergente')
 return r
