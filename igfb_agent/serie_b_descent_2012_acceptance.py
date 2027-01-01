"""Documentary acceptance: four B2012 descents with inline CBF REC."""
from hashlib import sha256
import html,json,re
from pathlib import Path
from .decisions import Decision,materialize_approved
from .registry import Edition,Evidence
from .lower_descents_2016_2017_acceptance import require,exact_source
ROOT=Path(__file__).resolve().parents[1]
AID='rsssf-serie-b-2012-original'
URL='https://rsssfbrasil.com/tablesae/br2012l2.htm'
DIGEST='e22e88fda0d393859f39df5f6ef658517c5f443807decd671ef8812286d689e6'
RECEIPTS={'descenso-b2012-recibo.json':'782105fe91d3c97a105f50a581a9f958d239b5e04c45dff0ebaa816fa940c765','cbf-descenso-c2013-recibo.bin':'047093b838440154634dea8d51738fd6bbc2fa9469d4db86d9683324d02ed71d'}
CLUBS=(
 (17,'C.r.b. - AL','CRB','AL','crb','Crb - AL','A',20),
 (18,'Guarani - SP','Guarani','SP','guarani','Guarani - SP','B',18),
 (19,'Betim - MG','Ipatinga','MG','ipatinga','Ipatinga Futebol Clube - MG','B',18),
 (20,'Grêmio Barueri - SP','Grêmio Barueri','SP','gremio_barueri','Grêmio Barueri - SP','B',18),
)
IDS=frozenset(x[4] for x in CLUBS)
ANNEX={('Betim','MG','Betim Esporte Clube'),('CRB','AL','Clube de Regatas Brasil'),('Grêmio Barueri','SP','Grêmio Barueri Futebol LTDA'),('Guarani','SP','Guarani Futebol Clube')}
def reconcile(rec,dest,cat,sources,raw):
 require(sha256(raw).hexdigest()==DIGEST,'Hash RSSSF divergente')
 s=raw.decode('latin1');require('Author: RSSSF Brazil' in s and 'You are free to copy' in s,'Atribuição/permissão ausente')
 t=html.unescape(re.sub('<[^>]+>',' ',s))
 require(set(rec['sources'])=={'origin','rec_b2012','rec_c2013','ipatinga','crb'} and all(exact_source(x) for x in rec['sources'].values()),'Fontes oficiais ausentes')
 require(rec['rule']=={'article':10,'inline':True,'descents':4,'origin_year':2012,'destination_year':2013},'REC de origem divergente')
 a=rec['destination_annex'];require(a['pdf_page']==8 and len(a['clubs'])==4 and all(x['origin']=='Série B' for x in a['clubs']) and {(x['label'],x['uf'],x['name']) for x in a['clubs']}==ANNEX,'Anexo de destino divergente')
 ip=rec['ipatinga_scope'];require(ip=={'origin_label':'Betim - MG','cbf_registry_id':20266,'cbf_match':766113,'number':282,'home':'Grêmio Barueri','away':'Ipatinga','score':[2,0]} and re.search(r'Grêmio Barueri\s+2-0\s+Ipatinga',t) and dest['administrative']['cbf_registry_id']==20266,'Identidade histórica Ipatinga divergente')
 c=cat.get('crb',{});i=rec['crb_identity'];sid='identidade-descenso-b2012-crb'
 require((c.get('official_name'),c.get('state'),c.get('city'))==(i['name'],i['state'],i['city']) and sid in c.get('identity_source_ids',[]) and sources.get(sid)==rec['sources']['crb']['url'],'Identidade CRB divergente')
 origin=rec['origin'];require(len(origin)==20 and [r['position'] for r in origin]==list(range(1,21)) and len({r['label'] for r in origin})==20,'Classificação incompleta')
 require(sum(r['values'][5] for r in origin)==sum(r['values'][6] for r in origin),'Gols totais divergentes')
 for r in origin:
  p,j,w,e,l,gf,ga=r['values'];require(j==w+e+l==38 and p==3*w+e,'Campanha inválida')
 for pos,label,ind,uf,cid,target,group,games in CLUBS:
  require(cat.get(cid,{}).get('state')==uf,'Clube/UF divergente')
  r=origin[pos-1];require(r['label']==label,'Linha CBF divergente')
  rr=re.findall(rf'^\s*{pos}\.{re.escape(ind)}\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-(\d+)\s+(\d+)\s+Relegated',t,re.M)
  v=set(tuple(map(int,x)) for x in rr);require(len(v)==1,'Linha RSSSF ausente ou conflitante');j,w,e,l,gf,ga,p=next(iter(v));require(r['values']==[p,j,w,e,l,gf,ga],'Sete métricas divergentes')
  destrows=[x for x in dest['origin'] if x['group']==group and x['label']==target]
  require(len(destrows)==1 and destrows[0]['values'][1]==games,'Presença C2013 divergente')
 return tuple(x[4] for x in CLUBS)
def load_accepted_b_c_2012(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';r=[]
 for name,h in RECEIPTS.items():
  b=(docs/name).read_bytes();require(sha256(b).hexdigest()==h,'Recibo alterado: '+name);r.append(json.loads(b))
 c=json.loads((root/'config/observatory.json').read_text());ids=reconcile(*r,{x['id']:x for x in c['clubs']},{s['id']:s['url'] for s in c['sources']},(docs/f'{AID}.bin').read_bytes())
 eid='relegation_b_c:2012'
 decisions=[Decision(f'serie-b-descenso-2012-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1','2027-01-01T05:48:00Z','REC original art.10, classificação originária, RSSSF e Anexo A C2013 confrontados; destino efetivo confirmado.'+(' Betim/Ipatinga somente ID histórico CBF 20266.' if cid=='ipatinga' else '')) for cid in ids]
 return tuple(materialize_approved(decisions,[Edition(eid,'relegation_b_c',2012,'CBF','BR')],[Evidence(AID,URL,DIGEST,'historical_archive')],archive_root=docs))
