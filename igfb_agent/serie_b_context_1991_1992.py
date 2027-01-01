"""B1991/C1992: transição contextual, sem inferir descensos pela presença."""
import re,json
from hashlib import sha256
from pathlib import Path
from itertools import permutations
from .serie_b_2005_archive import parse_table,tally,original,require
ROOT=Path(__file__).resolve().parents[1]
HASHES={'b1991': '89cddbf9862db22db036c73cfb487b04ffa85cbdd0e6a67c8e748124adb4b87a', 'b1992': 'f13df70788adccad9ed9819cea798e9c4e08bd066d404e6bbcf90928b16aae03', 'c1992': '0d17581f9f1a431cbd693ade8dfe16a913943b9d2ab0cf7b90c4b75d7a7ce5a4'}
RECEIPT='docs/evidence/serie-b-contexto-1991-1992-recibo.json'
RECEIPT_SHA='6aeff9684b37f67e60d8a693b5015f4bcd86b926e1eac420f99eb60e3dd74137'
def replay(b91,b92,c92):
 s=original(b91,HASHES['b1991'])
 b_text=original(b92,HASHES['b1992'])
 c=original(c92,HASHES['c1992'])
 phase=s.split('First Phase',1)[1].split('Second Phase',1)[0]
 parts=re.split(r'(?m)^Group (\d+)\s*$',phase)
 aliases={'2':{'Ferroviário':'Ferroviário-CE'},'4':{'Fluminense':'Fluminense-BA'},'5':{'Atlético':'Atlético-GO'},'7':{'Juventus':'Juventus-SP','São José':'São José-SP'}}
 groups={};diff=[];total=0
 for i in range(1,len(parts),2):
  grp=parts[i];body,tab=parts[i+1].split('Table',1);rows=parse_table(tab);teams=[n for _,n,_,_ in rows];games={};a_map=aliases.get(grp,{})
  for l in body.splitlines():
   m=re.fullmatch(r'([^\d\[]+?)\s+(\d+)\s*[-–\x96]\s*(\d+)\s+([^\d\[]+?)(?:\s*\[.*)?',l.strip())
   if m:
    a,x,y,b=m.groups();a=a.strip();b=b.strip();a=a_map.get(a,a);b=a_map.get(b,b)
    require((a,b) not in games,'Par duplicado')
    games[a,b]=(0,int(x),int(y))
  require(len(teams)==8 and set(games)==set(permutations(teams,2)),'Pares incompletos')
  st=tally(teams,games)
  for v in st.values():v[0]-=v[2]
  diff.extend([grp,n,v,st[n]] for _,n,v,_ in rows if v!=st[n])
  groups[grp]={'campaigns':st,'qualified':[n for _,n,_,note in rows if note=='Qualified'],'explicit_relegation_labels':[n for _,n,_,note in rows if 'Relegated' in note]}
  total+=len(games)

 require(total==448 and len(groups)==8 and not diff and sum(len(x['qualified']) for x in groups.values())==16 and not any(x['explicit_relegation_labels'] for x in groups.values()),'Campanhas, grupos ou marcas divergentes')
 bn=' '.join(b_text.split());cn=' '.join(c.split())
 require('os dois rebaixados, 22 primeiros da Divisão Intermediaria de 1991 e oito clubes indicados pelas Federações sem representante' in bn,'Composição anunciada divergente')
 require('Nacional/AM e Sampaio Correa/MA desistiram pouco antes do inicio da competição' in bn,'Desistência não demonstrada')
 require('cada Federação indicaria uma equipe' in cn and 'desistindo da competição e passaram para a Série B' in cn,'Contexto de indicações divergente')
 require(groups['1']['qualified'][0]=='Sampaio Corrêa' and 'Sampaio Corrêa 1-1 Izabelense' in cn,'Exemplo de presença sem descenso divergente')
 return {'status':'documentation_only','source_sha256':HASHES,'first_phase_matches':total,'points_per_win':2,'groups':groups,'differences':diff,'canonical_results':[],'context':{'announced_b1992_places':{'from_a1991':2,'from_b1991':22,'federation_indications':8},'sampaio_corrêa':{'b1991_group':1,'b1991_position':1,'b1992_withdrawal_reported':True,'c1992_fixture':'Sampaio Corrêa 1-1 Izabelense'},'ordinary_descent_inferred':False}}

def build_context(root=ROOT):
 root=Path(root);e=root/'docs/evidence';raw=(root/RECEIPT).read_bytes()
 require(sha256(raw).hexdigest()==RECEIPT_SHA,'Recibo alterado')
 packet=json.loads(raw)
 result=replay(*((e/f).read_bytes() for f in ('rsssf-serie-b-1991-original.bin','rsssf-serie-b-1992-original.bin','rsssf-serie-c-1992-original.bin')))
 require(result=={k:v for k,v in packet.items() if k!='sources'},'Recibo documental divergente')
 return result
