"""The documented 2013 C→D exception: exactly five clubs, not a general rule."""
from hashlib import sha256
import html,json,re
from pathlib import Path
from .decisions import Decision,materialize_approved
from .registry import Edition,Evidence
from .lower_descents_2016_2017_acceptance import require,exact_source

ROOT=Path(__file__).resolve().parents[1]
AID='cbf-descenso-c2013-recibo'
URL='https://www.srgoool.com.br/downloads.php?id_anexo=1100'
RSSSF_AID='rsssf-serie-c-2013-original'
DIGEST='f9876954e8306151f0909c6b3f56024b97b142e4de2f2d86123addc41c285e4c'
RECEIPTS={
 'cbf-descenso-c2013-recibo.bin':'047093b838440154634dea8d51738fd6bbc2fa9469d4db86d9683324d02ed71d',
 'descensos-2013-2014-cbf-recibo.json':'9e79bdd7a65eab6da857880d513ffb9ef4e2c6a555fd85a717db2f3c153ab75d',
}
# Group, position, organizer label, independent label, UF, catalogue key, D2014 label.
CLUBS=(
 ('A',9,'Brasiliense - DF','Brasiliense','DF','brasiliense','Brasiliense - DF'),
 ('A',10,'Baraúnas - RN','Baraúnas','RN','baraunas_rn','Baraúnas - RN'),
 ('A',11,'Rio Branco - AC','Rio Branco','AC','rio_branco_ac','Rio Branco - AC'),
 ('B',10,'Grêmio Barueri - SP','Grêmio Barueri','SP','gremio_barueri','Grêmio Barueri - SP'),
 ('B',4,'Ipatinga Futebol Clube - MG','Betim','MG','ipatinga','Betim - MG'),
)
IDS=frozenset(c[5] for c in CLUBS)
ANNEX={('AC','Rio Branco','Rio Branco Football Club'),('DF','Brasiliense','Brasiliense Futebol Clube'),('MG','Betim','Betim Esporte Clube'),('RN','Baraúnas','Ass. Cultural Esporte Clube Baraúnas'),('SP','Grêmio Barueri','Grêmio Barueri Futebol Ltda')}
NEW={'baraunas_rn','rio_branco_ac'}

def row_values(text,pos,label):
 rows=re.findall(rf'^\s*{pos}\.{re.escape(label)}\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-(\d+)\s+(\d+)\s+',text,re.M)
 uniq=set(tuple(map(int,r)) for r in rows);require(len(uniq)==1,'Linha RSSSF faltante ou conflitante')
 j,w,e,l,gf,ga,p=next(iter(uniq));return [p,j,w,e,l,gf,ga]

def reconcile(rec,next_year,catalogue,source_ids,raw):
 require(sha256(raw).hexdigest()==DIGEST,'Hash RSSSF divergente')
 s=raw.decode('latin1');require('Author: RSSSF Brazil' in s and 'You are free to copy' in s and 'Former Ipatinga FC' in s,'Atribuição ou nome histórico ausente')
 t=html.unescape(re.sub('<[^>]+>',' ',s));a=t.split('GRUPO A',1)[1].split('Group B',1)[0];b=t.split('Group B',1)[1].split('QUARTERFINALS',1)[0]
 require('five clubs will be relegated' in t,'Formato excepcional ausente no arquivo')
 sources=rec['sources'];require(set(sources)=={'origin','destination','rec_c2013','rec_d2014','rec_d2014_rev','tjce','ge','cbf_2013','cbf_2014','rio_branco_ac','baraunas_rn'} and all(exact_source(x) for x in sources.values()),'Fontes originais incompletas')
 require(rec['original_rule']=={'article':15,'pdf_page':5,'ordinary_descents':4},'Regra de origem divergente')
 ex=rec['exception'];require((ex['article'],ex['paragraph'],ex['pdf_page'],ex['origin_clubs'],ex['effective_descents'],ex['destination_clubs'],ex['annex_pages'],ex['extra_club'])==(2,1,1,21,5,41,[10,11],'Rio Branco - AC'),'Exceção de cinco descensos não comprovada')
 require(len(ex['annex'])==5 and all(x['origin']=='Série C' for x in ex['annex']) and {(x['uf'],x['label'],x['name']) for x in ex['annex']}==ANNEX,'Anexo A divergente')
 admin=rec['administrative'];require(admin=={'judicial_case':'0623894-26.2014.8.06.0000','relegated':'ipatinga','retained':'crac','not_promoted':'Tiradentes','origin_label':'Ipatinga Futebol Clube - MG','destination_label':'Betim - MG','cbf_registry_id':20266,'source_match_ids':[801769,803317],'destination_match':127},'Exceção administrativa/identidade histórica divergente')
 require(set(rec['identities'])==NEW,'Duas identidades exigidas')
 for cid,ident in rec['identities'].items():
  c=catalogue.get(cid,{});sid='identidade-descenso-c2013-'+cid
  require((c.get('official_name'),c.get('state'),c.get('city'))==(ident['name'],ident['state'],ident['city']) and sid in c.get('identity_source_ids',[]) and source_ids.get(sid)==sources[cid]['url'],'Identidade canônica divergente')
 origin=rec['origin'];require(len(origin)==21 and len({r['label'] for r in origin})==21,'21 clubes requeridos')
 for g,n in [('A',11),('B',10)]:
  rr=[r for r in origin if r['group']==g];require([r['position'] for r in rr]==list(range(1,n+1)) and sum(r['values'][5] for r in rr)==sum(r['values'][6] for r in rr),'Grupos incompletos')
  for r in rr:
   p,j,w,e,l,gf,ga=r['values'];require(j==2*(n-1)==w+e+l and p==3*w+e,'Campanha inválida')
 d=rec['destination'];require(set(d)==IDS|{'crac'} and d['crac']==[],'CRAC indevidamente no destino')
 crac=[r for r in origin if (r['group'],r['position'],r['label'])==('B',9,'C.r.a.c. - GO')]
 require(len(crac)==1 and crac[0]['values']==row_values(b,9,'CRAC'),'CRAC em campo divergente')
 ret=[r for r in next_year['official']['c2014']['rows'] if r['club_uf']=='C.r.a.c. - GO *']
 require(len(ret)==1 and ret[0]['values'][1]==18,'Retenção de CRAC não comprovada')
 # Archive lists CRAC as a field descent and Betim as qualified. Preserve that
 # record rather than treating sporting table labels as the administrative outcome.
 require(re.search(r'^\s*9\.CRAC[^\n]+Relegated',b,re.M) and re.search(r'^\s*4\.Betim[^\n]+Qualified',b,re.M),'Cláusula de conflito desportivo ausente')
 for group,position,label,independent,uf,cid,target in CLUBS:
  require(catalogue.get(cid,{}).get('state')==uf,'Clube/UF divergente')
  rs=[r for r in origin if r['group']==group and r['position']==position]
  require(len(rs)==1 and rs[0]['label']==label and rs[0]['values']==row_values(a if group=='A' else b,position,independent),'Linha originária e arquivo independente divergem')
  games=d[cid];n=10 if cid=='rio_branco_ac' else 8
  require(len(games)==len({m['number'] for m in games})==len({m['round'] for m in games})==n and all(1<=m['round']<=10 for m in games) and len({m['group'] for m in games})==1 and all(target in (m['home'],m['away']) and len(m['score'])==2 and all(type(v)==int and v>=0 for v in m['score']) for m in games),'Presença de destino divergente')
  opponents=[m['away'] if m['home']==target else m['home'] for m in games]
  require(len(set(opponents))==n//2 and all(opponents.count(o)==2 for o in set(opponents)),'Adversários de destino divergentes')
 require(any(m['number']==127 and m['score']==[4,2] and m['home']=='Globo - RN' and m['away']=='Betim - MG' for m in d['ipatinga']),'Vínculo do jogo identificado pela CBF ausente')
 return tuple(c[5] for c in CLUBS)

def load_accepted_c_d_2013(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';r=[]
 for name,digest in RECEIPTS.items():
  raw=(docs/name).read_bytes();require(sha256(raw).hexdigest()==digest,'Recibo alterado: '+name);r.append(json.loads(raw))
 cat=json.loads((root/'config/observatory.json').read_text())
 ids=reconcile(*r,{c['id']:c for c in cat['clubs']},{s['id']:s['url'] for s in cat['sources']},(docs/f'{RSSSF_AID}.bin').read_bytes())
 eid='relegation_c_d:2013'
 decisions=[Decision(f'serie-c-descenso-2013-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1','2027-01-01T05:42:00Z',
    'REC D2014 art. 2 §1 e Anexo A confirmam cinco descensos; origem e destino confrontados.'+(' Substituição administrativa de vaga, Ipatinga/Betim restrito ao registro CBF 20266; CRAC retido.' if cid=='ipatinga' else '')) for cid in ids]
 return tuple(materialize_approved(decisions,[Edition(eid,'relegation_c_d',2013,'CBF','BR')],[Evidence(AID,URL,RECEIPTS[f'{AID}.bin'],'official')],archive_root=docs))
