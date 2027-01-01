"""C2010 descents: two original RECs, effective CBF fixtures and independent records."""
from hashlib import sha256
from pathlib import Path
from collections import Counter
from itertools import permutations
import html,json,re
from .decisions import Decision,materialize_approved
from .registry import Edition,Evidence
from .lower_descents_2016_2017_acceptance import require,exact_source
from .serie_c_descent_2012_acceptance import campaign
ROOT=Path(__file__).resolve().parents[1]
AID='cbf-descenso-c2010-recibo'
URL='https://www.campeoesdofutebol.com.br/wp-content/uploads/2026/07/regulamento_seriec2010-1.pdf'
DIGEST='24be7b6b0b8897d917526e13db9be6703cb878ce92f30775ba0179c807dca7db'
ARCHIVES={'rsssf-serie-c-2010-original':'24d949635e70cf039e2c88401badc4bd6adfd383ae907bebe407b868a1e6b0f5','rsssf-serie-d-2011-original':'bef861315a5af878a8821ad0b548699fba54be6af6751a816e2cc1da4a6b1821'}
ORIGIN={
'A':{20017:'Paysandu',20048:'Fortaleza',20258:'Rio Branco',20782:'Águia',21732:'São Raimundo'},
'B':{20032:'CRB',20042:'ABC',20060:'Campinense',20125:'Alecrim',21788:'Salgueiro'},
'C':{20098:'Gama',20383:'Marília',20803:'Ituiutaba',20804:'Macaé',21725:'Luverdense'},
'D':{20019:'Criciúma',20027:'Juventude',20062:'Caxias',20086:'Chapecoense',20090:'Brasil'}}
DEST={
'A2':{20056:'Sampaio Corrêa',20810:'Trem',21732:'São Raimundo',21762:'Independente',21893:'Comercial'},
'A3':{20039:'Santa Cruz-PE',20125:'Alecrim',20255:'Porto',21787:'Santa Cruz-RN',21872:'Guarani'},
'A5':{20088:'Anapolina',20098:'Gama',20109:'Itumbiara',20219:'Tupi',20288:'Tocantinópolis'},
'A8':{20027:'Juventude',20233:'Brusque',20816:'Cianorte',21794:'Metropolitano',21882:'Cruzeiro'}}
CLUBS=(('A',21732,'sao_raimundo_pa','PA','A2',20,4),('B',20125,'alecrim','RN','A3',17,4),('C',20098,'gama_df','DF','A5',19,4),('D',20027,'juventude','RS','A8',18,1))
IDS=frozenset(x[2] for x in CLUBS)
def archive(n,raw):
 require(sha256(raw).hexdigest()==ARCHIVES[n],'Hash RSSSF divergente')
 s=raw.decode('latin1');require('RSSSF Brazil' in s and 'You are free to copy' in s,'Atribuição/permissão ausente')
 return html.unescape(re.sub('<[^>]+>',' ',s))
def independent(text,g,names):
 s=text.split('Group '+g,1)[1].split('Group ',1)[0]
 rows={};matches={};old=None
 for l in s.splitlines():
  l=l.strip()
  m=re.fullmatch(r'(\d+)\.([^\d]+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-\s*(\d+)\s+(\d+).*',l)
  if m:
   pos,label,j,w,e,d,gf,ga,p=m.groups();pos=int(pos);v=(label.strip(),list(map(int,(p,j,w,e,d,gf,ga))))
   require(pos not in rows or rows[pos]==v,'Tabela independente conflitante');rows[pos]=v
  m=re.fullmatch(r'([^\d]+?)\s+(\d+)-(\d+)\s+(.+?)',l)
  if m:
   h,x,y,a=m.groups();h=h.strip();a=a.split('[',1)[0].strip()
   if h in names and a in names:
    score=int(x),int(y);pair=h,a
    if g=='A5' and pair==('Anapolina','Tocantinópolis') and score==(4,1):
     require(old is None and '[8]' in l,'Jogo anulado RSSSF divergente');old=score;continue
    require(pair not in matches,'Partida independente duplicada');matches[pair]=score
 if g=='A5':require(old==(4,1) and matches.get(('Anapolina','Tocantinópolis'))==(6,1),'Repetição oficial RSSSF ausente')
 require(len(matches)==20 and set(rows)==set(range(1,6)),'Grupo independente incompleto')
 return matches,rows
def verify_record(x,offset):
 n=x['number'];mid=offset+n
 require(x['match_id']==mid and x['url'].endswith('/partida/'+str(mid)) and exact_source(x) and 1<=x['round']<=10 and all(type(t[0])==int and type(t[2])==int and t[2]>=0 for t in (x['mandante'],x['visitante'])),'Registro CBF incompatível')
def destination_effective(rec):
 r=rec['destination_collected_records'];n={x['number']:x for x in r}
 expected=set(range(21,61))|set(range(81,101))|set(range(140,161))
 require(len(r)==81 and set(n)==expected,'Coleta de destino incompleta')
 for x in r:verify_record(x,771895)
 require(n[99]['mandante']==[20088,'Anapolina',4] and n[99]['visitante']==[20288,'Tocantinopolis',1] and n[99]['date']=='18/09/2011','Registro anulado não preservado')
 require(n[100]['mandante'][0]==20356 and n[100]['visitante'][0]==20065,'Jogo fora dos grupos não isolado')
 require(n[160]['mandante']==[20219,'Tupi',1] and n[160]['visitante']==[20109,'Itumbiara',0] and n[140]['mandante'][0]==20816 and n[140]['visitante'][0]==21882,'Correção numeração por grupo divergente')
 ex=rec['destination_replacement'];verify_record(ex,771895)
 require(ex['number']==177 and ex['match_id']==772072 and ex['date']=='17/10/2011' and ex['round']==10 and ex['mandante']==[20088,'Anapolina',6] and ex['visitante']==[20288,'Tocantinopolis',1],'Repetição STJD divergente')
 require(rec['destination_group_corrections']=={'excluded_a6_number':100,'number_160_group':'A5','number_140_group':'A8','annulled_number':99,'replacement_number':177,'replacement_official_stage_label':'Quartas de Final','effective_round':10,'effective_group':'A5','stjd_oficio':'803/2011','replacement_reason':'STJD cancellation and replay, confirmed by CBF match record and independent archives'},'Exceções de destino divergentes')
 return [dict(x,group='A5') if x['number']==160 else x for x in r if x['number'] not in (99,100)]+[ex]
def verify_groups(records,text,groups,origin):
 require(len(records)==80,'Cobertura CBF incompleta')
 if origin:
  require({x['number'] for x in records}==set(range(1,81)),'Números de origem divergentes')
  for x in records:
   verify_record(x,768769);require(x['group']==chr(65+(x['number']-1)//20),'Grupo de origem divergente')
 results={}
 for g,mapping in groups.items():
  rr=[x for x in records if x['group']==g];ind,standings=independent(text,g,mapping.values())
  require(len(rr)==20 and {(x['mandante'][0],x['visitante'][0]) for x in rr}==set(permutations(mapping,2)) and Counter(x['round'] for x in rr)=={r:2 for r in range(1,11)},'Turno/returno CBF incompleto')
  actual={(mapping[x['mandante'][0]],mapping[x['visitante'][0]]):(x['mandante'][2],x['visitante'][2]) for x in rr};require(actual==ind,'Placares CBF/RSSSF divergem')
  stats={i:campaign(rr,i)[0] for i in mapping}
  ordered=sorted(mapping,key=lambda i:(-stats[i][0],-stats[i][2],stats[i][6]-stats[i][5],-stats[i][5]))
  keys=[(stats[i][0],stats[i][2],stats[i][5]-stats[i][6],stats[i][5]) for i in ordered]
  expected={i:stats[i].copy() for i in ordered}
  if origin and g=='B':
   require(stats[20032][5]==8,'Discrepância CRB não reproduzida');expected[20032][5]=9
  require(len(set(keys))==5 and all(standings[p]==(mapping[i],expected[i]) for p,i in enumerate(ordered,1)),'Classificação reproduzida divergente')
  results[g]=(ordered,stats)
 return results
def reconcile(rec,cat,sources,origin_raw,dest_raw):
 o=archive('rsssf-serie-c-2010-original',origin_raw).split('FIRST STAGE:',1)[1].split('QUARTERFINALS:',1)[0]
 d=archive('rsssf-serie-d-2011-original',dest_raw).split('FIRST STAGE:',1)[1].split('SECOND STAGE:',1)[0]
 require(set(rec['sources'])=={'origin_rec','destination_rec','bola_origin','bola_d_a','bola_d_b','alecrim_identity','sao_raimundo_identity','boa_history','cbf_statement_via_ge'} and all(exact_source(x) for x in rec['sources'].values()),'Fonte primária ausente')
 require(rec['origin_rule']=={'article':16,'page':7,'revision':1,'date':'2010-05-21','groups':'ABCD','per_group':1,'tiebreak_article':13,'tiebreak_page':6,'criteria':['wins','goal_difference','goals_for'],'visual_review':True},'REC divergente')
 require(rec['destination_annex']=={'pages':[12,13,14],'visual_review':True,'origin':'Série C/2010','rows':[[12,10,'DF','Sociedade Esportiva do Gama'],[13,20,'PA','São Raimundo Esporte Clube'],[13,30,'RN','Alecrim Futebol Clube'],[14,34,'RS','Esporte Clube Juventude']]},'Anexo nominal divergente')
 require(rec['origin_table_discrepancy']=={'group':'B','club_id':20032,'cbf_goals_for':8,'rsssf_printed_goals_for':9,'bola_goals_for':8,'all_match_scores_agree':True,'affects_descent':False},'Discrepância CRB omitida')
 require(rec['scoped_name']=={'id':20803,'source_current_label':'Boa','historical_label':'Ituiutaba','competition':'C2010','no_global_alias':True},'Identidade histórica Ituiutaba/Boa divergente')
 require(set(rec['identity'])=={'alecrim','sao_raimundo_pa'},'Identidades incompletas')
 for cid,it in rec['identity'].items():
  c=cat.get(cid,{});sid='identidade-descenso-c2010-'+cid;key='alecrim_identity' if cid=='alecrim' else 'sao_raimundo_identity'
  require((c.get('official_name'),c.get('state'),c.get('city'))==(it['name'],it['state'],it['city']) and sid in c.get('identity_source_ids',[]) and sources.get(sid)==rec['sources'][key]['url'],'Identidade oficial divergente')
 require(rec['identity']['alecrim']['cbf_id']==20125 and rec['identity']['sao_raimundo_pa']['cbf_id']==21732,'IDs históricos divergentes')
 origins=verify_groups(rec['origin_matches'],o,ORIGIN,True);dst=verify_groups(destination_effective(rec),d,DEST,False)
 require(set(rec['secondary_origin'])==IDS==set(rec['secondary_destination']),'Confronto secundário incompleto')
 for g,i,cid,uf,dg,op,dp in CLUBS:
  require(cat.get(cid,{}).get('state')==uf and origins[g][0][-1]==i,'Corte ou UF divergente')
  require(rec['secondary_origin'][cid]==[op,*origins[g][1][i]],'Sete métricas de origem divergentes')
  require(rec['secondary_destination'][cid]==[dp,*dst[dg][1][i]],'Sete métricas de destino divergentes')
 require(rec['supplemental_secondary']=={'CRB':[11,*origins['B'][1][20032]],'Anapolina':[2,*dst['A5'][1][20088]],'Tocantinópolis':[5,*dst['A5'][1][20288]]},'Confronto secundário das divergências incompleto')
 return tuple(x[2] for x in CLUBS)
def load_accepted_c_d_2010(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';b=(docs/f'{AID}.bin').read_bytes();require(sha256(b).hexdigest()==DIGEST,'Recibo alterado')
 c=json.loads((root/'config/observatory.json').read_text());ids=reconcile(json.loads(b),{x['id']:x for x in c['clubs']},{x['id']:x['url'] for x in c['sources']},*((docs/f'{n}.bin').read_bytes() for n in ARCHIVES))
 eid='relegation_c_d:2010';decisions=[Decision(f'serie-c-descenso-2010-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1','2027-01-01T06:37:00Z','REC art.16 e Anexo A D2011, 160 jogos efetivos CBF, repetição STJD e identidades verificadas; ranking fechado.') for cid in ids]
 return tuple(materialize_approved(decisions,[Edition(eid,'relegation_c_d',2010,'CBF','BR')],[Evidence(AID,URL,DIGEST,'historical_archive')],archive_root=docs))
