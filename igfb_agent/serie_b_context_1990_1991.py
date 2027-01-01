"""B1990→1991: distinguish nominal relegation from actual continuity."""
import json,re
from hashlib import sha256
from itertools import permutations
from pathlib import Path
from .serie_b_2005_archive import original,parse_table,tally,require
from .serie_b_context_1991_1992 import build_context as build_1991
ROOT=Path(__file__).resolve().parents[1]
DIGEST='fe0fafa89d213d75e5e47ed677d92e9713b3de8a41afe5210a06e6a268e84f04'
RECEIPT='docs/evidence/serie-b-contexto-1990-1991-recibo.json'
RECEIPT_SHA='d5afe554307ac2a4d37d5c7c3792f760d608c9d52fc84a110855d6a121fbf417'
def replay(raw,r91):
 s=original(raw,DIGEST)
 phase=s.split('First Phase',1)[1].split('Relegation Table',1)[0]
 parts=re.split(r'(?m)^Group ([A-D])\s*$',phase)
 groups={};diff=[];ignored=[];total=0
 for i in range(1,len(parts),2):
  grp=parts[i];body,tab=parts[i+1].split('Table',1);rows=parse_table(tab);teams=[n for _,n,_,_ in rows];games={}
  for l in body.splitlines():
   m=re.fullmatch(r'([^\d\[]+?)\s+(\d+)\s*[-–\x96]\s*(\d+)\s+([^\d\[]+?)(?:\s*\[.*)?',l.strip())
   if not m:continue
   a,x,y,b=m.groups();a=a.strip();b=b.strip()
   if (grp,a,x,y,b)==('C','Guarani','6','1','Moto Clube'):
    ignored.append([grp,a,int(x),int(y),b]);continue
   if grp=='D':
    a='Sport Recife' if a=='Sport' else a;b='Sport Recife' if b=='Sport' else b
   require((a,b) not in games,'Par duplicado')
   games[a,b]=(0,int(x),int(y))
  require(set(games)==set(permutations(teams,2)) and len(teams)==6,'Pares incompletos')
  st=tally(teams,games)
  for v in st.values():v[0]-=v[2]
  diff.extend([grp,n,v,st[n]] for _,n,v,_ in rows if v!=st[n]);total+=len(games);groups[grp]=st
 require(total==120 and len(groups)==4 and not diff and ignored==[['C','Guarani',6,1,'Moto Clube']],'Campanhas ou exceção divergentes')
 rows=parse_table(s.split('Relegation Table',1)[1].split('Second Phase',1)[0])
 rows=[[pos,n,v,note] for pos,n,v,note in rows]
 all90={n:v for g in groups.values() for n,v in g.items()}
 table_diff=[[n,v,all90[n]] for _,n,v,_ in rows if all90[n]!=v]
 require(len(all90)==24 and len(rows)==8 and table_diff==[['Treze',[6,10,1,4,5,4,12],[5,10,1,3,6,4,14]]],'Divergência da tabela de descenso não prevista')
 marked=[n for _,n,_,note in rows if note=='Relegated']
 require(marked==['Anapolina','Coritiba','Americano','Treze'],'Marcas nominais divergentes')
 require(r91['first_phase_matches']==448 and len(r91['groups'])==8,'Reconciliação de destino ausente')
 retained={}
 for n in marked:
  hits=[(g,v['campaigns'][n]) for g,v in r91['groups'].items() if n in v['campaigns']]
  require(len(hits)==1,'Permanência na Série B não demonstrada inequivocamente')
  retained[n]=list(hits[0])
 return {'status':'documentation_only','source_sha256':{'b1990':DIGEST,'b1991':r91['source_sha256']['b1991']},'first_phase_matches':total,'points_per_win':2,'ignored_offgroup_record':ignored,'groups':groups,'differences':diff,'relegation_table':rows,'relegation_table_differences':table_diff,'nominally_marked':marked,'retained_b1991':retained,'effective_b_c_for_marked':0,'canonical_results':[]}

def build_context(root=ROOT):
 root=Path(root);e=root/'docs/evidence';raw=(root/RECEIPT).read_bytes()
 require(sha256(raw).hexdigest()==RECEIPT_SHA,'Recibo alterado')
 packet=json.loads(raw)
 result=replay((e/'rsssf-serie-b-1990-original.bin').read_bytes(),build_1991(root))
 require(result=={k:v for k,v in packet.items() if k!='sources'},'Recibo documental divergente')
 return result
