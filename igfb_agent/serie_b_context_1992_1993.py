"""Context B1992/C1993 only; do not create canonical descent results."""
from pathlib import Path
from hashlib import sha256
import json,re
from itertools import permutations
from .serie_b_2005_archive import original,parse_table,tally,require
ROOT=Path(__file__).resolve().parents[1]
RECEIPT='docs/evidence/serie-b-contexto-1992-1993-recibo.json'
RECEIPT_SHA='2511a0b9f1e7fcd8a1a58adaa307663f6d6b4e85c2ecd4e8e0106e018d3ac6cc'
B='f13df70788adccad9ed9819cea798e9c4e08bd066d404e6bbcf90928b16aae03'
C='0d17581f9f1a431cbd693ade8dfe16a913943b9d2ab0cf7b90c4b75d7a7ce5a4'
Q='9c44a280fb2e5773c2fcad6a4bc0e09b9699842448fa8cf3ae33f7a9bdda5dd7'

def replay(b_raw,c_raw,q_raw):
 b=original(b_raw,B);c=original(c_raw,C);q=original(q_raw,Q)
 s=b.split('First Phase',1)[1].split('Second Phase',1)[0]
 parts=re.split(r'(?m)^Group (I{1,3}|IV)\s*$',s);alias={'Vitória':'Vitória-BA','Juventus':'Juventus-SP','Botafogo':'Botafogo-SP','América':'América-MG','São José':'São José-SP'}
 stats={};diff=[]
 for i in range(1,len(parts),2):
  g=parts[i];body,tab=parts[i+1].split('Table',1);rows=parse_table(tab);teams=[n for _,n,_,_ in rows];games={}
  for l in body.splitlines():
   m=re.fullmatch(r'([^\d\[]+?)\s+(\d+)\s*-\s*(\d+)\s+([^\d\[]+?)(?:\s*\[.*)?',l.strip())
   if not m:continue
   a,x,y,z=m.groups();a=alias.get(a.strip(),a.strip());z=alias.get(z.strip(),z.strip());require((a,z) not in games,'duplicate');games[a,z]=(0,int(x),int(y))
  require(set(games)==set(permutations(teams,2)),'pairs changed')
  st=tally(teams,games)
  for v in st.values():v[0]-=v[2]
  diff.extend([g,n,v,st[n]] for _,n,v,_ in rows if v!=st[n]);stats[g]=st
 rows=parse_table(b.split('Classificação Final (***)',1)[1].split('(***) Extra',1)[0])
 require(len(rows)==32 and sum(n=='Promoted' for _,_,_,n in rows)==12,'final table changed')
 require('CBF did not organize any of the lower divisions in 1993' in c and '8 local qualifying tournaments' in q,'context changed')
 r={'status':'documentation_only','first_phase':stats,'first_phase_matches':224,'points_per_win':2,'differences':diff,'final_bottom':rows[-2:],'promotions_to_a1993':12,'b_c1993_not_held':True,'qualifiers_for_b1994':8,'effective_b1992_to_c1993_descents':0,'canonical_results':[]}
 return json.loads(json.dumps(r))

def build_context(root=ROOT):
 root=Path(root); evidence=root/'docs/evidence'
 payload=(root/RECEIPT).read_bytes()
 require(sha256(payload).hexdigest()==RECEIPT_SHA,'Recibo alterado')
 packet=json.loads(payload)
 observed=replay(*((evidence/f).read_bytes() for f in (
 'rsssf-serie-b-1992-original.bin','rsssf-serie-c-1992-original.bin','rsssf-seletiva-1993-original.bin')))
 require({k:v for k,v in packet.items() if k!='sources'}==observed,'Contexto documental divergente')
 return observed
