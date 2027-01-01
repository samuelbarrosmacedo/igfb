"""Contexto B1999 e módulos 2000; sem equivalência ordinária ou resultado canônico."""
import re,html,json,hashlib
from pathlib import Path
from itertools import combinations
from zipfile import ZipFile
from .serie_b_2005_archive import parse_table,tally,require
from .serie_a_historical_placement_1997_1999 import ARCHIVE,ROOT
B='2a15f7232eb68fb6f68a6f4f0433c8c7b09eba3aa6249a08f1651fc7b41f8d8d'
J='787d3c867dd0f4901523c93558f32994fcdf049300796cf62d0824167088fa5b'
def decode(raw,expected):
    require(hashlib.sha256(raw).hexdigest()==expected,'Original RSSSF alterado')
    s=html.unescape(re.sub('<[^>]+>',' ',raw.decode('latin1')))
    require(re.search(r'You are free to\s+copy',s),'Licença RSSSF ausente')
    return s
def replay(b,j):
    s=decode(b,B);t=decode(j,J)
    phase=s.split('First Phase',1)[1].split('Second Phase',1)[0]
    header,body=phase.split('Round 1',1)
    rows=parse_table(header);teams=[r[1] for r in rows];g={};seen=set();alias_count=0
    for l in ('Round 1'+body).splitlines():
        m=re.fullmatch(r'([^\d\[]+?)\s+(\d+)\s*[-–\x96]\s*(\d+)\s+([^\d\[]+?)(?:\s*\[.*)?',l.strip())
        if m:
            a,x,y,b=m.groups();a=a.strip();b=b.strip()
            if 'Paysandú' in (a,b):alias_count+=1
            a='Paysandu' if a=='Paysandú' else a;b='Paysandu' if b=='Paysandú' else b
            pair=frozenset((a,b));require(pair not in seen,'Par duplicado');seen.add(pair)
            g[a,b]=(0,int(x),int(y))
    require(len(g)==231 and seen=={frozenset(pair) for pair in combinations(teams,2)},'Pares incompletos')
    st=tally(teams,g);diff=[(n,v,st[n]) for _,n,v,_ in rows if st[n]!=v]
    marked=[r for r in rows if r[3]=='Relegated']
    require(len(marked)==6 and len(rows)==22 and not diff and alias_count==2,'Campanhas ou marca de descenso divergentes')
    y=t.split('Yellow Module',1)[1].split('Green Module',1)[0]
    green=t.split('Green Module',1)[1].split('White Module',1)[0]
    rec={}
    for _,name,v,_ in marked:
        mod='Green' if name=='Tuna Luso' else 'Yellow';s=green if mod=='Green' else y
        witnesses=[l.strip() for l in s.splitlines() if re.match(r'^\s*'+re.escape(name)+r'\s+\d+-\d+\s+',l)]
        require(witnesses,'Partida de módulo não comprovada');rec[name]={'module_2000':mod,'witness':witnesses[0],'origin_campaign':v}
    return {'status':'documentation_only','source_sha256':{'b1999':B,'joao_havelange_2000':J},'first_phase_matches':len(g),'campaign_differences':diff,'alias_count':alias_count,'marked':rec,'ordinary_b_c_equivalence_inferred':False,'canonical_results':[]}

RECEIPT='docs/evidence/serie-b-contexto-1999-2000-recibo.json'
RECEIPT_SHA='56de3611c84cb2d8e710a2c6a3e7ed8c19e5f3bb818da017b82a1865cd587a54'
def build_context(root=ROOT):
    root=Path(root)
    payload=(root/RECEIPT).read_bytes()
    require(hashlib.sha256(payload).hexdigest()==RECEIPT_SHA,'Recibo alterado')
    packet=json.loads(payload)
    with ZipFile(root/ARCHIVE) as z:
        j=z.read('br2000.bin')
    result=replay((root/'docs/evidence/rsssf-serie-b-1999-original.bin').read_bytes(),j)
    require(result=={k:v for k,v in packet.items() if k!='sources'},'Recibo documental divergente')
    return result
