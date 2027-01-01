"""Replay the first phase of B1995 and distinguish actual descent from retention."""
import re
from .serie_b_1997_archive import replay_group, B96_DIGEST
from .serie_b_2005_archive import original,parse_table,require
B_DIGEST='456d44aa787af9fffe1f52981dba3f0abcd00dce5bed2b711cb327a66b40546b'
C_DIGEST='1f13ffaf1e9ee3a197e946aabbbb95c3e09c558ae3d1b37d190b0eaf85132309'
ALIASES={'América':'América-RN','Democrata':'Democrata (G.Val.)','Atlético':'Atlético-PR'}
def replay_origin(raw):
 s=original(raw,B_DIGEST).split('First Phase',1)[1].split('Second Phase',1)[0]
 p=re.split(r'(?m)^Group ([A-D])\s*$',s)
 groups={p[i]:p[i+1] for i in range(1,len(p),2)}
 require(set(groups)==set('ABCD'),'Groups changed')
 out={};marks=[]
 for g,seg in groups.items():
  teams=tuple(n for _,n,_,_ in parse_table(seg.split('Table',1)[1]))
  require(len(teams)==6,'Group size changed')
  rows,stats=replay_group(seg,teams,ALIASES)
  out[g]=stats
  marks.extend(n for _,n,_,note in rows if note=='Relegated')
 require(marks==['Democrata (G.Val.)','Ponte Preta'],'Original marked clubs changed')
 require(out['B']['Democrata (G.Val.)']==[5,10,1,2,7,7,17] and out['D']['Ponte Preta']==[5,10,1,2,7,6,15],'Cut changed')
 return out
def replay_context(craw,b96):
 c=original(craw,C_DIGEST);b=original(b96,B96_DIGEST)
 require(not re.search(r'Democrata|Ponte Preta',c,re.I),'C1996 absence changed')
 teams=b.split('Participating Teams:',1)[1].split('Note:',1)[0]
 require('Ponte Preta' in teams and 'Democrata' not in teams,'B1996 retention changed')
 require('Their replacements were Ponte Preta' in b and 'Barra do Garças were excluded' in b,'Replacement context changed')
 return {'absent_c1996':['Democrata (G.Val.)','Ponte Preta'],'ponte_retained_b1996':True,'democrata_absent_b1996':True,'withdrawals':['América-SP','Ferroviária','Novorizontino','Bangu'],'administrative_exclusion':'Barra do Garças','replacements':['Ponte Preta','Atlético-GO','Gama','ABC','Joinville'],'readmission':'América-MG','effective_sporting_descents':1,'absence_reason_not_asserted':True}
