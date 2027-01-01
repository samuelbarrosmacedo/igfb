"""B2009 factual descent via nominal destination REC; original B2009 REC not recovered."""
from collections import Counter
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import html,json,re
from .decisions import Decision,materialize_approved
from .registry import Edition,Evidence
from .lower_descents_2016_2017_acceptance import require,exact_source
from .serie_c_descent_2010_acceptance import verify_groups,ORIGIN,archive,DIGEST as DEST_DIGEST
from .serie_c_descent_2012_acceptance import campaign
ROOT=Path(__file__).resolve().parents[1]
AID='rsssf-serie-b-2009-original'
URL='https://rsssfbrasil.com/tablesae/br2009l2.htm'
DIGEST='23ce59324cb31ae70c3884893739091fa5a62155ed72893472b9de2d293e9f48'
RECEIPT_DIGEST='f6c5395178207edae9d994bbbb1720b63c422367ecdc58b606f76aab0bcfc6a4'
CLUBS=((17,'Juventude','RS','juventude',20027,'D'),(18,'Fortaleza','CE','fortaleza',20048,'A'),(19,'Campinense','PB','campinense_pb',20060,'B'),(20,'ABC','RN','abc_rn',20042,'B'))
IDS=frozenset(c[3] for c in CLUBS)
TEAM_NAMES={20024:'Guarani',20027:'Juventude',20009:'Portuguesa',20060:'Campinense',20015:'Paraná',20048:'Fortaleza',20042:'ABC',20007:'Bragantino',20266:'Ipatinga',20012:'Vasco da Gama',21796:'Duque de Caxias',20037:'Ponte Preta',20127:'São Caetano',20040:'Figueirense',20446:'Brasiliense',20079:'Vila Nova',20093:'Atlético',20006:'Bahia',20031:'Ceará',20030:'América'}
def reconstruct(raw):
 require(sha256(raw).hexdigest()==DIGEST,'Hash RSSSF divergente')
 s=raw.decode('latin1');require('RSSSF Brazil' in s and 'You are free to copy' in s,'Atribuição/permissão ausente')
 t=html.unescape(re.sub('<[^>]+>',' ',s));games={};last={};roundn=None
 for l in t.split('Round 1',1)[1].splitlines():
  if roundn is None:roundn=1
  m=re.fullmatch(r'Round (\d+)(?: \[.*?\])?\s*',l)
  if m:roundn=int(m[1]);continue
  m=re.fullmatch(r'([^\d]+?)\s+(\d+)\s*[-–\x96]\s*(\d+)\s+([^\d]+?)\s*',l)
  if m:
   a,p,q,b=m.groups();pair=(a.strip(),b.strip());score=(int(p),int(q));require(pair not in games,'Partida duplicada')
   games[pair]=(roundn,*score)
   if roundn==38:last[pair]=score
 require(set(games)==set(permutations(TEAM_NAMES.values(),2)) and Counter(x[0] for x in games.values())=={n:10 for n in range(1,39)},'380 jogos ou equipes incompletos')
 stats={n:[0]*7 for n in TEAM_NAMES.values()}
 for (a,b),(_,p,q) in games.items():
  for n,h,v in ((a,p,q),(b,q,p)):
   x=stats[n];x[0]+=3*(h>v)+(h==v);x[1]+=1;x[2]+=h>v;x[3]+=h==v;x[4]+=h<v;x[5]+=h;x[6]+=v
 order=sorted(stats,key=lambda n:(-stats[n][0],-stats[n][2],stats[n][6]-stats[n][5],-stats[n][5]))
 require(len({(v[0],v[2],v[5]-v[6],v[5]) for v in stats.values()})==20,'Desempate inconclusivo')
 require(stats['Juventude']==[44,38,12,8,18,46,50] and stats['Duque de Caxias'][6]==55,'Discrepâncias RSSSF não reproduzidas')
 return order,stats,last
def reconcile(rec,dest,cat,raw,dest_raw):
 require(rec['scope']=='documented_fact_not_origin_regulation' and rec['origin_rec_recovered'] is False,'Não alegar REC original de 2009')
 require(rec['destination_rule']=={'article':2,'pages':[1,2],'criterion_article':3,'criterion_clause':'b','origin':'Série B 2009','visual_review':True,'rows':[[1,'RN','ABC Futebol Clube'],[5,'PB','Campinense Clube'],[10,'CE','Fortaleza Esporte Clube'],[13,'RS','Esporte Clube Juventude']]},'REC de destino nominal divergente')
 require(set(rec['sources'])=={'destination_rec','bola','juventude_audit'} and all(exact_source(x) for x in rec['sources'].values()) and rec['sources']['destination_rec']==dest['sources']['origin_rec'],'Fontes divergentes')
 require(rec['institutional']=={'fnf_round37':{'url':'https://fnf.org.br/detalhes-da-trigesima-setima-rodada-da-serie-b','confirmed':['abc_rn','campinense_pb','fortaleza'],'indexed':True,'direct_status':404},'fnf_juventude':{'url':'https://fnf.org.br/selecao-brasileira-tem-convocacao-com-passagem-pelo-futebol-potiguar','confirmed':['juventude'],'indexed':True,'direct_status':404},'juventude_audit':{'page':2,'accounting_year':2017,'visual_review':True,'descended_2009':'C','descended_2010':'D'}},'Corroboração institucional incompleta')
 require(rec['archive_discrepancies']=={'juventude_printed_position':16,'juventude_printed_points':47,'correct_position':17,'correct_points':44,'reconstructed':True,'duque_printed_goals_against':53,'correct_goals_against':55,'verified_bola':True},'Erros de transcrição omitidos')
 order,stats,last=reconstruct(raw)
 rr=rec['origin_final_round'];require(len(rr)==10 and {x['number'] for x in rr}==set(range(371,381)),'Última rodada oficial incompleta')
 f={}
 for x in rr:
  require(x['match_id']==764691+x['number'] and x['round']==38 and x['stage']=='Fase Única' and exact_source(x) and x['url'].endswith('/partida/'+str(x['match_id'])),'Ficha CBF incompatível')
  h,a=x['mandante'],x['visitante'];pair=TEAM_NAMES[h[0]],TEAM_NAMES[a[0]];require(pair not in f,'Ficha duplicada');f[pair]=(h[2],a[2])
 require(f==last,'Última rodada oficial não concilia')
 t=archive('rsssf-serie-c-2010-original',dest_raw).split('FIRST STAGE:',1)[1].split('QUARTERFINALS:',1)[0]
 d=verify_groups(dest['origin_matches'],t,ORIGIN,True)
 require(set(rec['secondary'])==IDS|{'america_rn'},'Corte secundário incompleto')
 require(rec['secondary']['america_rn']==[16,*stats[order[15]]] and order[15]=='América','Corte América-RN divergente')
 for pos,name,uf,cid,cbfid,g in CLUBS:
  require(order[pos-1]==name and cat[cid]['state']==uf and rec['secondary'][cid]==[pos,*stats[name]] and d[g][1][cbfid][1]==8,'Classificação, identidade ou presença efetiva em C2010 divergente')
 return tuple(c[3] for c in CLUBS)
def load_accepted_b_c_2009(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';b=(docs/'descenso-b2009-recibo.json').read_bytes();dest=(docs/'cbf-descenso-c2010-recibo.bin').read_bytes()
 require(sha256(b).hexdigest()==RECEIPT_DIGEST and sha256(dest).hexdigest()==DEST_DIGEST,'Recibo alterado')
 c=json.loads((root/'config/observatory.json').read_text());ids=reconcile(json.loads(b),json.loads(dest),{x['id']:x for x in c['clubs']},(docs/f'{AID}.bin').read_bytes(),(docs/'rsssf-serie-c-2010-original.bin').read_bytes())
 eid='relegation_b_c:2009';ds=[Decision(f'serie-b-descenso-2009-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1','2027-01-01T06:50:00Z','REC C2010 nominal art.2/3, 380 placares RSSSF, rodada 38 CBF, FNF e auditoria Juventude; REC de origem não recuperado.') for cid in ids]
 return tuple(materialize_approved(ds,[Edition(eid,'relegation_b_c',2009,'CBF','BR')],[Evidence(AID,URL,DIGEST,'historical_archive')],archive_root=docs))
