"""Four C2012 descents proved by REC and 179 effective CBF matches.

The stale Rio Branco fixture and the unavailable Duque-Caxias CBF response
are kept as separate evidence statuses. Only the latter score comes from
two independent match archives; it does not involve a relegated club.
"""
from hashlib import sha256
import html,json,re
from collections import Counter,defaultdict
from itertools import permutations
from pathlib import Path
from .decisions import Decision,materialize_approved
from .registry import Edition,Evidence
from .lower_descents_2016_2017_acceptance import require,exact_source
ROOT=Path(__file__).resolve().parents[1]
AID='cbf-descenso-c2012-recibo'
URL='https://conteudo.cbf.com.br/cdn/201304/72333092.pdf'
DIGEST='51eb681efe9ca49e910da10fac3a9a021e33f149fef8d4f47de3bbeabab7cb48'
ARCHIVES={
 'rsssf-serie-c-2012-original':'3b376f48a0ad3061c24d98a7cddd2d437eab17aa9228bfb94d4e81cf5950ae61',
 'rsssf-serie-d-2013-original':'67ad53ce2c58169fc839640e2210514f5c08d9bfee1016d3c3ea2cffe519431e',
}
MAPPING={20017:'Paysandu',20039:'Santa Cruz',20048:'Fortaleza',20071:'Treze',20253:'Icasa',20412:'Guarany',20782:'Águia',20800:'Cuiabá',21725:'Luverdense',21788:'Salgueiro',
 20062:'Caxias',20079:'Vila Nova',20086:'Chapecoense',20121:'Santo André',20219:'Tupi',20249:'Madureira',20446:'Brasiliense',20804:'Macaé',21796:'Duque de Caxias',21853:'Oeste'}
GROUP_IDS={'A':frozenset(list(MAPPING)[:10]),'B':frozenset(list(MAPPING)[10:])}
GROUP_NAMES={'A':['Fortaleza','Águia de Marabá','Guarany','Paysandu','Icasa','Salgueiro','Cuiabá','Santa Cruz','Luverdense','Treze'],
 'B':['Brasiliense','Madureira','Vila Nova','Caxias','Tupi','Chapecoense','Duque de Caxias','Oeste','Macaé','Santo André']}
# group, position, registry id, canon, UF, D2013 group, label, Bola result label
CLUBS=(
 ('A',9,21788,'salgueiro_pe','PE','A2','Salgueiro-PE','2º Salgueiro (PE)'),
 ('A',10,20412,'guarany_sobral','CE','A3','Guarany-CE','3º Guarany de Sobral (CE)'),
 ('B',9,20121,'santo_andre','SP','A7','Santo André-SP','2º Santo André (SP)'),
 ('B',10,20219,'tupi_mg','MG','A6','Tupi-MG','1º Tupi (MG)'),
)
IDS=frozenset(x[3] for x in CLUBS)
ANNEX={(8,7,'CE','Guarany','Guarany Sporting Club'),(8,14,'MG','Tupi','Tupi Football Club'),(8,21,'PE','Salgueiro','Salgueiro Atlético Clube'),(9,37,'SP','Santo André','Esporte Clube Santo André')}
SOURCES={'origin_rec','destination_rec','federation_rec_link','bola_c2012_b','bola_d2013_a','bola_d2013_b','guarany_identity','substitution_match'}

def read_archive(name,raw):
 require(sha256(raw).hexdigest()==ARCHIVES[name],'Hash RSSSF divergente')
 s=raw.decode('latin1')
 require('RSSSF Brazil' in s and 'You are free to copy' in s,'Atribuição/permissão de cópia ausente')
 return html.unescape(re.sub('<[^>]+>',' ',s))
def independent_group(text,g):
 a=text.split('FIRST STAGE:',1)[1].split('QUARTERFINALS',1)[0]
 groups=a.split('Group A',1)[1].split('Group B',1);part=groups[0 if g=='A' else 1]
 matches={};standings={}
 for line in part.splitlines():
  line=line.strip()
  if not line:continue
  m=re.fullmatch(r'(\d+)\.([^\d]+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-(\d+)\s+(\d+)(?:\s+\w+)?',line)
  if m:
   pos,label,j,w,e,l,gf,ga,p=m.groups();pos=int(pos);v=[int(p),int(j),int(w),int(e),int(l),int(gf),int(ga)];label=label.strip()
   require(pos not in standings or standings[pos]==(label,v),'Tabela RSSSF conflitante');standings[pos]=(label,v);continue
  m=re.fullmatch(r'([^\d]+?)\s+(\d+)-(\d+)\s+(.+?)',line)
  if m:
   h,x,y,v=m.groups();h=h.strip();v=v.split('[',1)[0].strip()
   if h in MAPPING.values() and v in MAPPING.values():
    require((h,v) not in matches,'Partida RSSSF duplicada');matches[(h,v)]=(int(x),int(y))
 require(len(matches)==90 and len(standings)==10,'Recorte RSSSF incompleto')
 return matches,standings
def facts(rec):
 require(set(rec['sources'])==SOURCES and all(exact_source(x) for x in rec['sources'].values()),'Fontes originais incompletas')
 r=rec['origin_rule']
 require(r=={'article':16,'count':4,'per_group':2,'tiebreak_article':12,'tiebreak':['wins','goal_difference','goals_for'],'stale_body_clubs':21,'annex_a_clubs':20,'annex_b_groups':GROUP_NAMES},'Regulamento/Anexo B divergente')
 d=rec['destination_annex']
 require(d['date']=='2013-04-02' and d['pages']==[8,9] and d['visual_review'] is True and d['note_origin']=='Série C = clubes rebaixados no Campeonato Brasileiro 2012','Anexo A de destino divergente')
 require(len(d['rows'])==4 and all(x['origin']=='Série C' for x in d['rows']) and {(x['page'],x['row'],x['uf'],x['label'],x['name']) for x in d['rows']}==ANNEX,'Lista nominal de descensos divergente')
 originals=rec['original_match_records']
 require(len(originals)==179 and {x['number'] for x in originals}==set(range(1,180)),'Cobertura CBF alterada')
 for x in originals:
  n=x['number'];mid=768974+n
  require(x['match_id']==mid and x['url'].endswith('/partida/'+str(mid)) and exact_source(x) and x['group']==('A' if n<=90 else 'B') and 1<=x['round']<=18 and all(type(t[0])==int and type(t[2])==int and t[2]>=0 for t in (x['mandante'],x['visitante'])),'Registro original CBF inválido')
 placeholder=[x for x in originals if x['number']==5]
 require(len(placeholder)==1 and placeholder[0]['match_id']==768979 and placeholder[0]['date']=='26/09/2012' and placeholder[0]['mandante']==[20258,'Rio Branco',0] and placeholder[0]['visitante']==[21788,'Salgueiro',0],'Placeholder histórico não preservado')
 ex=rec['replacement']
 require(ex['number']==181 and ex['match_id']==776903 and ex['replaces_placeholder_match_id']==768979 and ex['round']==1 and ex['group']=='A' and ex['date']=='04/07/2012' and ex['mandante']==[21788,'Salgueiro',2] and ex['visitante']==[20071,'Treze',0] and ex['sha256']==rec['sources']['substitution_match']['sha256'] and ex['url']==rec['sources']['substitution_match']['url'],'Jogo real substituto não comprovado')
 missing=rec['missing_cbf']
 require(missing=={'match_id_attempted':769154,'number':180,'round':18,'group':'B','http_status':500,'mandante':[21796,'Duque de Caxias',2],'visitante':[20062,'Caxias',1],'corroboration':'RSSSF + Bola na Área; not CBF result'},'Lacuna de origem alterada')
 actual=[x for x in originals if x['number']!=5]+[ex]
 require(len(actual)==179 and len({x['match_id'] for x in actual})==179,'Contagem de jogos efetivos CBF incorreta')
 return actual,missing
def campaign(records,team):
 p=j=w=e=l=gf=ga=0;opponents=[]
 for x in records:
  h,v=x['mandante'],x['visitante']
  if h[0]==team:t,o=h,v
  elif v[0]==team:t,o=v,h
  else:continue
  j+=1;gf+=t[2];ga+=o[2];w+=t[2]>o[2];e+=t[2]==o[2];l+=t[2]<o[2];opponents.append(o[0])
 return [3*w+e,j,w,e,l,gf,ga],opponents
def destination_metrics(text,group,team):
 part=text.split('Group '+group,1)[1];m=re.search(r'Group A\d',part)
 if m:part=part[:m.start()]
 rows=[]
 for line in part.splitlines():
  m=re.match(r'\s*(\d{2}/\w{3}/13)\s+\d{2}:\d{2}\s+(.*?)\s+(\d+)-(\d+)\s+(.*?)(?:\s{2,}|$)',line)
  if m:
   date,h,x,y,v=m.groups()
   if team in (h,v):rows.append((date,h,int(x),int(y),v))
 require(len(rows)==8 and len({(r[1],r[4]) for r in rows})==8,'Oito participações de destino exigidas')
 stats=[0]*7;opponents=[]
 for _,h,x,y,v in rows:
  gf,ga,opp=(x,y,v) if h==team else (y,x,h)
  stats[0]+=3 if gf>ga else 1 if gf==ga else 0;stats[1]+=1;stats[2]+=gf>ga;stats[3]+=gf==ga;stats[4]+=gf<ga;stats[5]+=gf;stats[6]+=ga;opponents.append(opp)
 require(len(set(opponents))==4 and all(opponents.count(o)==2 for o in set(opponents)),'Quatro adversários de destino exigidos')
 return stats
def reconcile(rec,catalogue,source_ids,origin_raw,dest_raw):
 t=read_archive('rsssf-serie-c-2012-original',origin_raw);dt=read_archive('rsssf-serie-d-2013-original',dest_raw)
 actual,missing=facts(rec)
 identity=rec['new_identity'];cid='guarany_sobral';c=catalogue.get(cid,{});sid='identidade-descenso-c2012-guarany_sobral'
 require(identity=={'id':cid,'name':'Guarany Sporting Club','state':'CE','city':'Sobral','cbf_id':20412} and (c.get('official_name'),c.get('state'),c.get('city'))==(identity['name'],identity['state'],identity['city']) and sid in c.get('identity_source_ids',[]) and source_ids.get(sid)==rec['sources']['guarany_identity']['url'],'Identidade Guarany divergente')
 all_matches=actual+[missing];rankings={}
 for g in ('A','B'):
  source,standings=independent_group(t,g);rows=[x for x in all_matches if x['group']==g]
  ids=GROUP_IDS[g];require(len(rows)==90 and {(x['mandante'][0],x['visitante'][0]) for x in rows}==set(permutations(ids,2)) and Counter(x['round'] for x in rows)=={i:5 for i in range(1,19)},'Turno/returno de origem incompleto')
  cm={(MAPPING[x['mandante'][0]],MAPPING[x['visitante'][0]]):(x['mandante'][2],x['visitante'][2]) for x in rows}
  require(cm==source,'Partidas ou placares independentes divergem')
  scores={team:campaign(rows,team)[0] for team in ids}
  ordered=sorted(ids,key=lambda i:(-scores[i][0],-scores[i][2],scores[i][6]-scores[i][5],-scores[i][5]))
  # All top-level ties are resolved by the first three REC criteria here.
  keys=[(scores[i][0],scores[i][2],scores[i][5]-scores[i][6],scores[i][5]) for i in ordered]
  require(len(set(keys))==10,'Desempate adicional não documentado')
  require(all(standings[pos]==(MAPPING[i],scores[i]) for pos,i in enumerate(ordered,1)),'Classificação independente divergente')
  rankings[g]=(ordered,scores)
 require(set(rec['destination_secondary'])==IDS,'Destino independente incompleto')
 for g,pos,cbf,cid,uf,dg,label,bola_label in CLUBS:
  require(catalogue.get(cid,{}).get('state')==uf,'Clube/UF divergente')
  order,scores=rankings[g];require(order[pos-1]==cbf,'Corte de descenso divergente')
  orig,opp=campaign(actual,cbf);require(orig==scores[cbf] and orig[1]==18 and len(set(opp))==9 and all(opp.count(o)==2 for o in set(opp)),'Campanha candidata não integralmente CBF')
  secondary=rec['destination_secondary'][cid]
  require(secondary['source']==('bola_d2013_a' if dg in ('A2','A3') else 'bola_d2013_b') and secondary['row'][0]==bola_label,'Fonte independente de destino divergente')
  expected=destination_metrics(dt,dg,label)
  require(secondary['values']==expected and list(map(int,secondary['row'][1:8]))==expected,'Campanha de destino divergente')
 return tuple(x[3] for x in CLUBS)
def load_accepted_c_d_2012(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';raw=(docs/f'{AID}.bin').read_bytes();require(sha256(raw).hexdigest()==DIGEST,'Recibo C2012 alterado')
 cat=json.loads((root/'config/observatory.json').read_text());r=json.loads(raw)
 ids=reconcile(r,{x['id']:x for x in cat['clubs']},{s['id']:s['url'] for s in cat['sources']},*( (docs/f'{a}.bin').read_bytes() for a in ARCHIVES))
 eid='relegation_c_d:2012';dec=[Decision(f'serie-c-descenso-2012-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1','2027-01-01T06:03:00Z','REC C2012 art.12/16, Anexo A D2013 nominal, campanha candidata inteiramente CBF e destino confrontado; falta de uma partida CBF alheia explicitamente preservada.') for cid in ids]
 return tuple(materialize_approved(dec,[Edition(eid,'relegation_c_d',2012,'CBF','BR')],[Evidence(AID,URL,DIGEST,'official')],archive_root=docs))
