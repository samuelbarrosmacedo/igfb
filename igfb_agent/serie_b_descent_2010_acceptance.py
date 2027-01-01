"""B2010 descents: official REC, final FGF table, RSSSF and effective C2011."""
from hashlib import sha256
from pathlib import Path
import html,json,re
from .decisions import Decision,materialize_approved
from .registry import Edition,Evidence
from .lower_descents_2016_2017_acceptance import require,exact_source
from .serie_c_descent_2011_acceptance import verify_groups,ORIGIN,archive
ROOT=Path(__file__).resolve().parents[1]
AID='rsssf-serie-b-2010-original'
URL='https://rsssfbrasil.com/tablesae/br2010l2.htm'
DIGEST='3cfc1e8a52cb43b4836e02901a1eb91244a74c57d848e51e86e47d98e3e5a13c'
RECEIPTS={'descenso-b2010-recibo.json':'d3ce8a41ba0fc073e5c38013cb42354c7b1e6eedb0152fb711ccb657e96460dc','cbf-descenso-c2011-recibo.bin':'de1f41d8c5e6de10f08420e8f60fa4173ad1bca521f1db1e549f944619f06072'}
CLUBS=((17,'Brasiliense','DF','brasiliense',20446,'C'),(18,'Santo André','SP','santo_andre',20121,'D'),(19,'Ipatinga','MG','ipatinga',20266,'C'),(20,'América (RN)','RN','america_rn',20030,'B'))
IDS=frozenset(x[3] for x in CLUBS)
def reconcile(rec,dest,cat,raw,origin_2011):
 require(sha256(raw).hexdigest()==DIGEST,'Hash RSSSF divergente')
 s=raw.decode('latin1');require('RSSSF Brazil' in s and 'You are free to copy' in s,'Atribuição/permissão ausente')
 t=html.unescape(re.sub('<[^>]+>',' ',s))
 require(set(rec['sources'])=={'fgf','rec_b2010','rec_c2011','bola_b2010'} and all(exact_source(x) for x in rec['sources'].values()),'Fontes incompletas')
 require(rec['sources']['rec_c2011']==dest['sources']['origin_rec'],'REC do destino divergente')
 require(rec['rule']=={'article':12,'physical_page':4,'descents':4,'origin_year':2010,'destination_year':2011,'visual_review':True},'Regra original divergente')
 rows=rec['official_federation_classification'];require(len(rows)==20 and [x['position'] for x in rows]==list(range(1,21)) and len({x['label'] for x in rows})==20,'Classificação FGF incompleta')
 require(sum(x['values'][5] for x in rows)==sum(x['values'][6] for x in rows)==1047,'Total gols divergente')
 raw_rows={}
 for m in re.finditer(r'^\s*(\d+)\.([^\d\n]+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-(\d+)\s+(\d+)',t,re.M):
  pos,label,j,w,e,l,gf,ga,p=m.groups();pos=int(pos);v=(label.strip(),list(map(int,(p,j,w,e,l,gf,ga))))
  require(pos not in raw_rows or raw_rows[pos]==v,'Tabela RSSSF conflitante');raw_rows[pos]=v
 require(len(raw_rows)==20,'Classificação RSSSF incompleta')
 for r in rows:
  p,j,w,e,l,gf,ga=r['values'];label=r['label'];pos=r['position']
  require(j==w+e+l==38 and p==3*w+e,'Campanha divergente')
  name={'América (MG)':'América-MG','América (RN)':'América-RN'}.get(label,label)
  require(raw_rows[pos]==(name,r['values']),'FGF e RSSSF divergem')
 keys=[(r['values'][0],r['values'][2],r['values'][5]-r['values'][6],r['values'][5]) for r in rows]
 require(keys==sorted(keys,reverse=True) and len(set(keys))==20,'Ordem REC divergente')
 require(rec['destination_rec']=={'article':2,'pages':[1,2],'visual_review':True,'origin':'Série B/2010','rows':[[2,'RN','América','América Futebol Clube'],[5,'DF','Brasiliense','Brasiliense Futebol Clube'],[12,'MG','Ipatinga','Ipatinga Futebol Clube'],[20,'SP','Santo André','Esporte Clube Santo André']]},'Origem nominal divergente')
 datext=archive('rsssf-serie-c-2011-original',origin_2011).split('FIRST STAGE:',1)[1].split('SECOND STAGE:',1)[0]
 d=verify_groups(dest['origin_matches'],datext,ORIGIN,True)
 require(len(rec['secondary'])==4,'Tabela secundária incompleta')
 for pos,name,uf,cid,club_id,g in CLUBS:
  require(cat.get(cid,{}).get('state')==uf,'Identidade/UF divergente')
  r=rows[pos-1];require(r['label']==name,'Corte FGF divergente')
  x=[x for x in rec['secondary'] if x['position']==pos and x['uf']==uf and x['label']==name.split(' (')[0]]
  require(len(x)==1 and x[0]['values']==r['values'],'Tabela secundária divergente')
  require(d[g][1][club_id][1]==8,'Presença efetiva no destino divergente')
 return tuple(x[3] for x in CLUBS)
def load_accepted_b_c_2010(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';r=[]
 for name,h in RECEIPTS.items():
  b=(docs/name).read_bytes();require(sha256(b).hexdigest()==h,'Recibo alterado: '+name);r.append(json.loads(b))
 c=json.loads((root/'config/observatory.json').read_text());ids=reconcile(*r,{x['id']:x for x in c['clubs']},(docs/f'{AID}.bin').read_bytes(),(docs/'rsssf-serie-c-2011-original.bin').read_bytes())
 eid='relegation_b_c:2010'
 decisions=[Decision(f'serie-b-descenso-2010-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1','2027-01-01T06:31:00Z','REC art.12, classificação final FGF, RSSSF/Bola, REC C2011 art.2 e oito partidas efetivas de cada clube; ranking fechado.') for cid in ids]
 return tuple(materialize_approved(decisions,[Edition(eid,'relegation_b_c',2010,'CBF','BR')],[Evidence(AID,URL,DIGEST,'historical_archive')],archive_root=docs))
