"""C2011 descents: official REC, 80 source and 80 destination CBF fixtures."""
from hashlib import sha256
from pathlib import Path
from collections import Counter
from itertools import permutations
import html,json,re
from .decisions import Decision,materialize_approved
from .registry import Edition,Evidence
from .lower_descents_2016_2017_acceptance import require,exact_source
from .serie_c_descent_2012_acceptance import campaign, facts as c2012_facts
ROOT=Path(__file__).resolve().parents[1]
AID='cbf-descenso-c2011-recibo'
URL='https://futebolcearense.com.br/2010/downloads/arquivos/arquivo_1074.pdf'
DIGEST='de1f41d8c5e6de10f08420e8f60fa4173ad1bca521f1db1e549f944619f06072'
ARCHIVES={'rsssf-serie-c-2011-original':'0a237b31fe4c2361fdfcaec256ebe46d6d989e1e32a76d696bf6f9bada59938d','rsssf-serie-d-2012-original':'33c3728adb632e68f4daecd5114e1c3cdb382991074defb1aba31dedbc4da691'}
ORIGIN={
'A':{20017:'Paysandu',20258:'Rio Branco',20782:'Águia de Marabá',21725:'Luverdense',21745:'Araguaína'},
'B':{20030:'América',20032:'CRB',20048:'Fortaleza',20060:'Campinense',20412:'Guarany'},
'C':{20249:'Madureira',20266:'Ipatinga',20383:'Marília',20446:'Brasiliense',20804:'Macaé'},
'D':{20062:'Caxias',20076:'Joinville',20086:'Chapecoense',20090:'Brasil',20121:'Santo André'}}
DEST={
'A2':{20056:'Sampaio Corrêa',20064:'Mixto',20326:'Santos',21745:'Araguaína',21893:'Comercial'},
'A3':{20060:'Campinense',20252:'Baraúnas',20374:'Ypiranga',21768:'Horizonte',21797:'Petrolina'},
'A7':{20221:'Mogi Mirim',20383:'Marília',20816:'Cianorte',21843:'Cerâmica',21988:'Concórdia'},
'A8':{20027:'Juventude',20090:'Brasil',20385:'Mirassol',21794:'Metropolitano',21869:'Arapongas'}}
CLUBS=(('A',21745,'araguaina_to','TO','A2',20,40),('B',20060,'campinense_pb','PB','A3',17,7),('C',20383,'marilia_sp','SP','A7',18,31),('D',20090,'brasil_pelotas','RS','A8',19,25))
IDS=frozenset(x[2] for x in CLUBS)
def archive(name,raw):
 require(sha256(raw).hexdigest()==ARCHIVES[name],'Arquivo RSSSF divergente')
 s=raw.decode('latin1');require('RSSSF Brazil' in s and 'You are free to copy' in s,'Atribuição/permissão ausente')
 return html.unescape(re.sub('<[^>]+>',' ',s))
def independent(text,g,names):
 s=text.split('Group '+g,1)[1].split('Group ',1)[0].split('SECOND STAGE:',1)[0]
 rows={};matches={}
 for l in s.splitlines():
  l=l.strip()
  m=re.fullmatch(r'(\d+)\.([^\d]+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-\s*(\d+)\s+(\d+).*',l)
  if m:
   pos,label,j,w,e,d,gf,ga,p=m.groups();pos=int(pos);v=(label.strip(),list(map(int,(p,j,w,e,d,gf,ga))))
   require(pos not in rows or rows[pos]==v,'Tabela independente conflitante');rows[pos]=v
  m=re.fullmatch(r'([^\d]+?)\s+(\d+)-(\d+)\s+(.+?)',l)
  if m:
   h,x,y,a=m.groups();h=h.strip();a=a.strip()
   if h in names and a in names:
    require((h,a) not in matches,'Partida independente duplicada');matches[h,a]=int(x),int(y)
 require(len(matches)==20 and set(rows)==set(range(1,6)),'Grupo independente incompleto')
 return matches,rows
def verify_groups(records,text,groups,origin):
 expect={n for g in groups for n in range((ord(g)-65)*20+1,(ord(g)-65)*20+21)} if origin else {n for g in groups for n in range((int(g[1:])-1)*20+1,(int(g[1:])-1)*20+21)}
 require(len(records)==80 and {x['number'] for x in records}==expect,'Cobertura CBF incompleta')
 for x in records:
  n=x['number'];mid=(768863 if origin else 772087)+n;g=chr(65+(n-1)//20) if origin else 'A'+str(1+(n-1)//20)
  require(x['match_id']==mid and x['group']==g and x['url'].endswith('/partida/'+str(mid)) and exact_source(x) and 1<=x['round']<=10 and all(type(t[0])==int and type(t[2])==int and t[2]>=0 for t in (x['mandante'],x['visitante'])),'Registro CBF incompatível')
 results={}
 for g,mapping in groups.items():
  rr=[x for x in records if x['group']==g];ind,standings=independent(text,g,mapping.values())
  require(len(rr)==20 and {(x['mandante'][0],x['visitante'][0]) for x in rr}==set(permutations(mapping,2)) and Counter(x['round'] for x in rr)=={r:2 for r in range(1,11)},'Turno/returno CBF incompleto')
  actual={(mapping[x['mandante'][0]],mapping[x['visitante'][0]]):(x['mandante'][2],x['visitante'][2]) for x in rr};require(actual==ind,'Placares CBF/RSSSF divergem')
  stats={i:campaign(rr,i)[0] for i in mapping}
  if origin:
   if g=='D':stats[20090][0]-=6
   ordered=sorted(mapping,key=lambda i:(-stats[i][0],-stats[i][2],stats[i][6]-stats[i][5],-stats[i][5]))
   keys=[(stats[i][0],stats[i][2],stats[i][5]-stats[i][6],stats[i][5]) for i in ordered]
   expected={i:stats[i].copy() for i in ordered}
   if g=='D':
    require(stats[20086][6]==7 and stats[20076][5]==17,'Discrepância D não reproduzida')
    expected[20086][6]=6;expected[20076][5]=16
   require(len(set(keys))==5 and all(standings[p]==(mapping[i],expected[i]) for p,i in enumerate(ordered,1)),'Classificação de origem divergente')
   results[g]=(ordered,stats)
  else:
   # Santos-AP received a separate three-point penalty, not a C2011 descent.
   if g=='A2':stats[20326][0]-=3
   for i in mapping:
    matches=[v for v in standings.values() if v[0]==mapping[i]]
    require(len(matches)==1 and matches[0][1]==stats[i],'Campanha de destino divergente')
   results[g]=stats
 return results
def reconcile(rec,cat,sources,origin_raw,dest_raw,c2012):
 origin=archive('rsssf-serie-c-2011-original',origin_raw).split('FIRST STAGE:',1)[1].split('SECOND STAGE:',1)[0]
 dest=archive('rsssf-serie-d-2012-original',dest_raw).split('SECOND STAGE:',1)[0]
 require(set(rec['sources'])=={'origin_rec','destination_rec','cbf_sanction_statement','cbf_rio_branco_statement','bola_origin','bola_destination','araguaina_identity','marilia_identity'} and all(exact_source(x) for x in rec['sources'].values()),'Fonte primária ausente')
 require(rec['origin_rule']=={'article':16,'page':7,'groups':'ABCD','per_group':1,'tiebreak_article':12,'tiebreak_page':6,'criteria':['wins','goal_difference','goals_for'],'visual_review':True},'REC divergente')
 require(rec['official_disciplinary']=={'authority':'STJD','cbf_statement_date':'2012-06-15','club_id':20090,'points':-6,'reversed_interim_inclusion':True} and 'Brasil had 6 points deducted' in origin,'Sanção administrativa divergente')
 x=rec['rio_branco_context'];require(x=={'cbf_statement_date':'2012-06-28','club_id':20258,'maintained_c2012_at_statement':True,'effective_matches_c2012':0,'later_treze_observed':True,'no_d2012_participation':True,'not_counted_as_sporting_descent':True},'Contexto Rio Branco divergente')
 effective,_=c2012_facts(c2012)
 require(all(20258 not in (z['mandante'][0],z['visitante'][0]) for z in effective) and not re.search(r'^\s*Rio Branco\s',dest,re.M),'Rio Branco não deve ser confundido com descenso efetivo')
 require(c2012['replacement']['mandante'][0]==21788 and c2012['replacement']['visitante'][0]==20071 and c2012['missing_cbf']['mandante'][0]==21796,'Exceção C2012 não preservada')
 ann=rec['destination_annex'];require(ann['date']=='2012-06-01' and ann['revision']==5 and ann['pages']==[11,12] and ann['visual_review'] is True and ann['origin']=='Série C/2011' and ann['url']==rec['sources']['destination_rec']['url'] and ann['rows']==[[19,'PB','Campinense','Campinense Clube'],[31,'RS','Brasil','Grêmio Esportivo Brasil'],[37,'SP','Marília','Marília Atlético Clube'],[40,'TO','Araguaína','Araguaína Futebol e Regatas']],'Anexo nominal original divergente')
 for cid,it in rec['identity'].items():
  c=cat.get(cid,{});sid='identidade-descenso-c2011-'+cid
  require((c.get('official_name'),c.get('state'),c.get('city'))==(it['name'],it['state'],it['city']) and sid in c.get('identity_source_ids',[]) and sources.get(sid)==rec['sources'][cid.split('_')[0]+'_identity']['url'],'Identidade oficial divergente')
 require({x['cbf_id'] for x in rec['identity'].values()}=={21745,20383} and set(rec['identity'])=={'araguaina_to','marilia_sp'},'IDs históricos divergentes')
 require(rec['origin_table_discrepancy']=={'group': 'D', 'chapecoense_cbf_ga': 7, 'chapecoense_rsssf_table_ga': 6, 'joinville_cbf_gf': 17, 'joinville_rsssf_table_gf': 16, 'cbf_and_rsssf_all_scores_agree': True, 'affects_descent': False},'Discrepância documentada omitida')
 o=verify_groups(rec['origin_matches'],origin,ORIGIN,True);d=verify_groups(rec['destination_matches'],dest,DEST,False)
 require(set(rec['secondary_origin'])==IDS==set(rec['secondary_destination']),'Confronto secundário incompleto')
 for g,i,cid,uf,dg,op,dp in CLUBS:
  require(cat.get(cid,{}).get('state')==uf and o[g][0][-1]==i,'Corte ou UF divergente')
  require(rec['secondary_origin'][cid]==[op,*o[g][1][i]],'Sete campos de origem divergentes')
  v=d[dg][i]
  if cid=='campinense_pb':
   # Bola total de 12 partidas; compare os quatro jogos posteriores da RSSSF.
   tail=archive('rsssf-serie-d-2012-original',dest_raw).split('SECOND STAGE:',1)[1].split('SEMIFINALS:',1)[0]
   scores=[]
   for l in tail.splitlines():
    m=re.fullmatch(r'([^\d]+?)\s+(\d+)-(\d+)\s+(.+?)',l.strip())
    if m and 'Campinense' in (m[1].strip(),m[4].strip()):
     gf,ga=(int(m[2]),int(m[3])) if m[1].strip()=='Campinense' else (int(m[3]),int(m[2]));scores.append((gf,ga))
   require(len(scores)==4,'Fases posteriores Campinense incompletas')
   n=[3*sum(x>y for x,y in scores)+sum(x==y for x,y in scores),4,sum(x>y for x,y in scores),sum(x==y for x,y in scores),sum(x<y for x,y in scores),sum(x for x,y in scores),sum(y for x,y in scores)]
   v=[a+b for a,b in zip(v,n)]
  require(rec['secondary_destination'][cid]==[dp,*v],'Sete campos de destino divergentes')
 return tuple(x[2] for x in CLUBS)
def load_accepted_c_d_2011(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';b=(docs/f'{AID}.bin').read_bytes();require(sha256(b).hexdigest()==DIGEST,'Recibo alterado')
 cb=(docs/'cbf-descenso-c2012-recibo.bin').read_bytes();require(sha256(cb).hexdigest()=='51eb681efe9ca49e910da10fac3a9a021e33f149fef8d4f47de3bbeabab7cb48','Recibo C2012 alterado')
 c=json.loads((root/'config/observatory.json').read_text());ids=reconcile(json.loads(b),{x['id']:x for x in c['clubs']},{x['id']:x['url'] for x in c['sources']},*((docs/f'{n}.bin').read_bytes() for n in ARCHIVES),json.loads(cb))
 eid='relegation_c_d:2011';decisions=[Decision(f'serie-c-descenso-2011-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1','2027-01-01T06:17:00Z','REC CBF art.16, 80 jogos originários e 80 de quatro grupos de destino, sanção e comunicados CBF publicados na FERJ; ranking fechado.') for cid in ids]
 return tuple(materialize_approved(decisions,[Edition(eid,'relegation_c_d',2011,'CBF','BR')],[Evidence(AID,URL,DIGEST,'historical_archive')],archive_root=docs))
