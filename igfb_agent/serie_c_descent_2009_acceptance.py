"""C2009: factual descent at inception of Série D; original REC of origin unavailable."""
import json,html,re
from pathlib import Path
from hashlib import sha256
from collections import Counter
from itertools import permutations
from .decisions import Decision,materialize_approved
from .registry import Edition,Evidence
from .lower_descents_2016_2017_acceptance import require,exact_source
from .serie_c_descent_2012_acceptance import campaign
ROOT=Path(__file__).resolve().parents[1]
AID='cbf-descenso-c2009-recibo'
URL='https://www.campeoesdofutebol.com.br/wp-content/uploads/2026/06/regulamento_seried2010.pdf'
DIGEST='3ba9c1dc8649bae6f3b2e67297af1a51acab80a54fc2b4e12c236355d3671ae8'
ARCHIVES={'rsssf-serie-c-2009-original':'832a6580d8270509b38a644dfd718bd15442154f10c7f5b91f70d97c1a9550f2','rsssf-serie-d-2010-original':'4bfa4dbcebcf81752c83e86db78072010e0c910963f618dfa6976f8e401f6d76'}
O={'A':{20017:'Paysandu',20056:'Sampaio Corrêa',20782:'Águia de Marabá',20258:'Rio Branco',21725:'Luverdense'},'B':{20067:'Confiança',20253:'Icasa',21788:'Salgueiro',20032:'CRB',20108:'ASA'},'C':{20047:'América',20098:'Gama',20803:'Ituiutaba',21791:'Guaratinguetá',20064:'Mixto'},'D':{20383:'Marília',20090:'Brasil',20062:'Caxias',20019:'Criciúma',20207:'Marcílio Dias'}}
D={'A2':{21857:'Nauás',21736:'VEC',20064:'Mixto',21733:'Vila Aurora'},'A3':{21844:'JV Lideral',20044:'Flamengo',20412:'Guarany',20056:'Sampaio Corrêa'},'A4':{20039:'Santa Cruz',20045:'CSA',20067:'Confiança',21836:'Potiguar'},'A10':{20780:'Iraty',20325:'Pelotas',20207:'Marcílio Dias',21794:'Metropolitano'}}
CLUBS=(('A',20056,'sampaio_correa_ma','MA','A3',17,2),('B',20067,'confianca','SE','A4',19,3),('C',20064,'mixto','MT','A2',18,1),('D',20207,'marcilio_dias_sc','SC','A10',20,4))
IDS=frozenset(x[2] for x in CLUBS)
def archive(k,raw):
 require(sha256(raw).hexdigest()==ARCHIVES[k],'Hash RSSSF divergente')
 s=raw.decode('latin1');require('RSSSF Brazil' in s and 'You are free to copy' in s,'Atribuição/permissão ausente')
 return html.unescape(re.sub('<[^>]+>',' ',s)).split('FIRST STAGE:',1)[1].split('SECOND STAGE:',1)[0]
def independent(s,g,names,origin):
 sub=re.split(r'Group '+re.escape(g)+r'\s*\r?\n',s,maxsplit=1)[1].split('Group ',1)[0]
 matches={};table={};wo=False;rounds={};rd=None
 for l in sub.splitlines():
  l=l.strip()
  qrd=re.match(r'Round (\d+)',l)
  if qrd:rd=int(qrd[1])
  m=re.fullmatch(r'([^\d]+?)\s+(\d+|WO)\s*[-–\x96]\s*(\d+)\s+([^\d\[]+?)(?:\s*\[.*)?',l)
  if m:
   a,p,q,b=m.groups();a=a.strip();b=b.strip()
   if a in names and b in names:
    require((a,b) not in matches,'Duplicata RSSSF')
    if p=='WO':
     require(not origin and g=='A2' and (a,b)==('VEC','Nauás') and '[awd 3-0]' in l and q=='0','W.O. não conciliado');wo=True
    matches[a,b]=(int(p) if p!='WO' else 3,int(q));rounds[a,b]=rd
  if origin:
   m=re.fullmatch(r'(\d+)\.([^\d]+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+[-\d]+\s+[\d,]+',l)
   if m:
    pos,name,p,j,w,e,d,gf,ga=m.groups();name=name.strip().split('/')[0];require(int(pos) not in table,'Tabela origem duplicada');table[int(pos)]=(name,list(map(int,(p,j,w,e,d,gf,ga))))
  else:
   m=re.fullmatch(r'(\d+)\.([^\d]+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-\s*(\d+)\s+(\d+).*',l)
   if m:
    pos,name,j,w,e,d,gf,ga,p=m.groups();require(int(pos) not in table,'Tabela destino duplicada');table[int(pos)]=(name.strip(),list(map(int,(p,j,w,e,d,gf,ga))))
 require(len(matches)==len(names)*(len(names)-1) and set(table)==set(range(1,len(names)+1)),'Grupo RSSSF incompleto')
 require(wo==(not origin and g=='A2'),'W.O. ausente')
 return matches,table,rounds
def validate(records,origin,s):
 groups=O if origin else D;expected=set(range(1,81)) if origin else {n for i in (2,3,4,10) for n in range((i-1)*12+1,i*12+1)}
 require(len(records)==len(expected) and {x['number'] for x in records}==expected,'Cobertura CBF incompleta')
 rr=[]
 for x in records:
  n=x['number'];mid=(768675 if origin else 771731)+n; group=chr(65+(n-1)//20) if origin else 'A'+str((n-1)//12+1)
  require(x['stage']=='1a Fase' and x['match_id']==mid and x['group']==group and 1<=x['round']<=(10 if origin else 6) and x['url'].endswith('/partida/'+str(mid)) and exact_source(x) and all(type(y[2])==int and y[2]>=0 for y in (x['mandante'],x['visitante'])),'Ficha oficial CBF inválida')
  if origin and n in (6,79):require(x['round']==6,'Rótulo da rodada CBF não preservado')
  rr.append(dict(x,group=({60:'D',79:'C'}.get(n,group) if origin else group),round=({6:3,79:9}.get(n,x['round']) if origin else x['round'])))
 res={}
 for ix,(g,mapping) in enumerate(groups.items(),1):
  matches,t,rounds=independent(s,str(ix) if origin else g,mapping.values(),origin);r=[x for x in rr if x['group']==g]
  require({(x['mandante'][0],x['visitante'][0]) for x in r}==set(permutations(mapping,2)) and len(r)==len(matches) and Counter(x['round'] for x in r)=={n:2 for n in range(1,(11 if origin else 7))},'Turno/returno incompleto')
  actual={(mapping[x['mandante'][0]],mapping[x['visitante'][0]]):(x['mandante'][2],x['visitante'][2]) for x in r}
  require(actual==matches,'Placares CBF/RSSSF divergentes')
  require({(mapping[x['mandante'][0]],mapping[x['visitante'][0]]):x['round'] for x in r}==rounds,'Rodadas conciliadas divergem')
  stats={i:campaign(r,i)[0] for i in mapping};ordered=sorted(mapping,key=lambda i:(-stats[i][0],-stats[i][2],stats[i][6]-stats[i][5],-stats[i][5]))
  for j,i in enumerate(ordered,1):
   v=stats[i].copy()
   if not origin and g=='A3' and i==20044:require(v[0]==3,'Flamengo 3 pontos não reproduzidos');v[0]=2
   require(t[j]==(mapping[i],v),'Tabela de grupo divergente')
  res[g]=(ordered,stats)
 return res
def reconcile(rec,cat,sources,raw_o,raw_d):
 require(rec['scope']=='documented_fact_not_origin_regulation' and rec['origin_rec_recovered'] is False,'Não alegar REC de origem recuperado')
 require(set(rec['sources'])=={'destination_rec','fgf_participants','origin_rule_press','origin_format_press','bola_origin','bola_d_a','bola_d_b','mixto_identity','marcilio_identity'} and all(exact_source(x) for x in rec['sources'].values()),'Fontes incompletas')
 require(rec['destination_rule']=={'article':2,'page':2,'criterion_article':3,'criterion_page':3,'criterion_clause':'c','origin':'Série C 2009','visual_review':True,'rows':[[13,'MA','Sampaio Corrêa Futebol Clube'],[17,'MT','Mixto Esporte Clube'],[35,'SC','Clube Náutico Marcílio Dias'],[36,'SE','Associação Desportiva Confiança']]},'REC de destino divergente')
 require(rec['origin_rule_press']=={'article_reported':20,'groups':'ABCD','per_group':1,'primary_text_recovered':False,'tiebreak':['wins','goal_difference','goals_for']},'Regra de origem não comprovada nominalmente')
 require(rec['origin_group_corrections']=={'60':'D','79':'C'},'Correção de grupo ausente')
 require(rec['origin_round_corrections']=={'6':{'cbf':6,'rsssf':3,'group':'A'},'79':{'cbf':6,'rsssf':9,'group':'C'}},'Correções de rodada omitidas')
 require(rec['destination_exceptions']=={'a2_wo':{'number':23,'cbf_score':[3,0],'rsssf_label':'WO-0 awarded 3-0'},'flamengo_a3':{'cbf_reconstructed_points':3,'rsssf_printed_points':2,'bola_points':3,'affects_candidate':False}},'Exceções omitidas')
 require(rec['scoped_name']=={'id':20803,'historical_label':'Ituiutaba','source_current_label':'Boa','no_global_alias':True},'Nome histórico divergente')
 require(set(rec['identity'])=={'mixto','marcilio_dias_sc'},'Identidades novas ausentes')
 for cid,it in rec['identity'].items():
  c=cat.get(cid,{});sid='identidade-descenso-c2009-'+cid;key='mixto_identity' if cid=='mixto' else 'marcilio_identity'
  require((c.get('official_name'),c.get('state'),c.get('city'))==(it['name'],it['state'],it['city']) and sid in c.get('identity_source_ids',[]) and sources.get(sid)==rec['sources'][key]['url'],'Identidade oficial divergente')
 require(rec['identity']['mixto']['cbf_id']==20064 and rec['identity']['marcilio_dias_sc']['cbf_id']==20207,'Identidade CBF divergente')
 origins=validate(rec['origin_matches'],True,archive('rsssf-serie-c-2009-original',raw_o));dst=validate(rec['destination_matches'],False,archive('rsssf-serie-d-2010-original',raw_d))
 require(set(rec['secondary_origin'])==IDS==set(rec['secondary_destination']),'Confronto secundário incompleto')
 for g,i,cid,uf,dg,op,dp in CLUBS:
  require(cat.get(cid,{}).get('state')==uf and origins[g][0][-1]==i,'Corte ou UF divergente')
  require(rec['secondary_origin'][cid]==[op,*origins[g][1][i]] and rec['secondary_destination'][cid]==[dp,*dst[dg][1][i]] and dst[dg][0][dp-1]==i,'Sete métricas de origem/destino divergentes')
 return tuple(x[2] for x in CLUBS)
def load_accepted_c_d_2009(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';b=(docs/f'{AID}.bin').read_bytes();require(sha256(b).hexdigest()==DIGEST,'Recibo alterado')
 c=json.loads((root/'config/observatory.json').read_text());ids=reconcile(json.loads(b),{x['id']:x for x in c['clubs']},{x['id']:x['url'] for x in c['sources']},*((docs/f'{x}.bin').read_bytes() for x in ARCHIVES))
 eid='relegation_c_d:2009';ds=[Decision(f'serie-c-descenso-2009-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1','2027-01-01T06:51:00Z','REC nominal D2010 art.2/3; 80 jogos C2009 e 48 D2010, RSSSF/Bola; REC de origem não recuperado.') for cid in ids]
 return tuple(materialize_approved(ds,[Edition(eid,'relegation_c_d',2009,'CBF','BR')],[Evidence(AID,URL,DIGEST,'historical_archive')],archive_root=docs))
