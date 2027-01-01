"""B2008: four factual sporting descents, without asserting complete official collection."""
from collections import Counter
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import html,json,re
from .decisions import Decision,materialize_approved
from .registry import Edition,Evidence
from .lower_descents_2016_2017_acceptance import require,exact_source
from .serie_c_descent_2009_acceptance import validate,archive,DIGEST as DEST_DIGEST
ROOT=Path(__file__).resolve().parents[1]
AID='rsssf-serie-b-2008-original'
URL='https://rsssfbrasil.com/tablesae/br2008l2.htm'
DIGEST='fee125ebbed4603dd639b86028937aa4656c0c8e106c900ae1afdd7fe304a9e5'
RECEIPT_DIGEST='9efa01958afca34827a94a930b95b9c83b0d37677192a5c260eabaa33f70a020'
TEAM_NAMES={20098:'Gama',20006:'Bahia',20037:'Ponte Preta',20019:'Criciúma',20383:'Marília',20031:'Ceará',20032:'CRB',20042:'ABC',20121:'Santo André',20015:'Paraná',20048:'Fortaleza',20446:'Brasiliense',20030:'América',20001:'Corinthians',20027:'Juventude',21747:'Barueri',20079:'Vila Nova',20007:'Bragantino',20058:'Avaí',20127:'São Caetano'}
CLUBS=((17,'Marília','SP','marilia_sp',20383,'D'),(18,'Criciúma','SC','criciuma',20019,'D'),(19,'Gama','DF','gama_df',20098,'C'),(20,'CRB','AL','crb',20032,'B'))
IDS=frozenset(c[3] for c in CLUBS)
def matches_from_archive(raw):
 require(sha256(raw).hexdigest()==DIGEST,'Hash RSSSF divergente')
 s=raw.decode('latin1');require('RSSSF Brazil' in s and 'You are free to copy' in s,'Atribuição/permissão ausente')
 t=html.unescape(re.sub('<[^>]+>',' ',s))
 games={};rd=1;aliases=0
 for l in t.split('Round 1',1)[1].splitlines():
  l=l.strip();m=re.match(r'Round (\d+)',l)
  if m:rd=int(m[1]);continue
  m=re.fullmatch(r'([^\d\[]+?)\s+(\d+)\s*[-–\x96]\s*(\d+)\s+([^\d\[]+?)(?:\s*\[.*)?',l)
  if m:
   a,p,q,b=m.groups();a=a.strip();b=b.strip();aliases+=(a=='Santo André-SP')+(b=='Santo André-SP')
   pair=tuple('Santo André' if n=='Santo André-SP' else n for n in (a,b))
   require(pair not in games,'Partida duplicada');games[pair]=(rd,int(p),int(q))
 require(aliases==1 and set(games)==set(permutations(TEAM_NAMES.values(),2)) and Counter(x[0] for x in games.values())=={n:10 for n in range(1,39)},'380 jogos ou identidades incompletos')
 return games
def reconstruct(raw,rec):
 games=matches_from_archive(raw);rr=rec['origin_cbf_partial'];expected=set(range(1,320))|set(range(371,381))
 require(len(rr)==329 and {x['number'] for x in rr}==expected and rec['origin_missing_numbers']==list(range(320,371)),'Cobertura parcial não preservada')
 discrepancies=[]
 for x in rr:
  n=x['number'];mid=764311+n
  require(x['match_id']==mid and x['round']==1+(n-1)//10 and x['stage']=='Fase Única' and exact_source(x) and x['url'].endswith('/partida/'+str(mid)),'Ficha CBF inválida')
  h,a=x['mandante'],x['visitante'];p=TEAM_NAMES[h[0]],TEAM_NAMES[a[0]];score=(x['round'],h[2],a[2])
  if games[p]!=score:discrepancies.append((n,p,games[p],score))
 require(discrepancies==[(256,('Fortaleza','Criciúma'),(26,1,0),(26,2,1))],'Divergência oficial não conciliada')
 games['Fortaleza','Criciúma']=(26,2,1)
 stats={n:[0]*7 for n in TEAM_NAMES.values()}
 for (a,b),(_,p,q) in games.items():
  for n,h,v in ((a,p,q),(b,q,p)):
   x=stats[n];x[0]+=3*(h>v)+(h==v);x[1]+=1;x[2]+=h>v;x[3]+=h==v;x[4]+=h<v;x[5]+=h;x[6]+=v
 order=sorted(stats,key=lambda n:(-stats[n][0],-stats[n][2],stats[n][6]-stats[n][5],-stats[n][5]))
 require(len({(v[0],v[2],v[5]-v[6],v[5]) for v in stats.values()})==20,'Ordem inconclusiva')
 return order,stats
def reconcile(rec,dest,cat,raw,dest_raw):
 require(rec['scope']=='factual_transition_not_original_regulation_or_complete_official_table' and not rec['origin_rec_original_recovered'] and not rec['destination_rec_original_recovered'],'Não alegar REC original')
 require(rec['origin_acquisition_stopped']=='403 access limitation; no retry or claim of completed collection','Limite de acesso omitido')
 require(set(rec['sources'])=={'rule_transcription','bola','fgf_destination'} and all(exact_source(x) for x in rec['sources'].values()) and rec['sources']['fgf_destination']==dest['sources']['fgf_participants'],'Fonte institucional divergente')
 require(rec['rule_transcription']=={'dated':'2008-03-10','relegation_article':12,'tiebreak_article':11,'four_bottom':True,'tiebreak_first':'wins','not_original_pdf':True},'Recorte da regra transcrita ausente')
 require(rec['destination_institutional']=={'publisher':'FGF','date':'2008-12-05','participating_names':['Marília','Criciúma','Gama','CRB'],'preliminary_format_not_used':True},'Presença institucional divergente')
 co=rec['corroboration'];require(set(co)=={'contemporary_press','independent_press','crb','gama','marilia','criciuma'} and all(x['url'].startswith('https://') and x['consultation']=='web_index' for x in co.values()),'Corroboração ausente')
 require(set(co['contemporary_press']['clubs'])==IDS and set(co['independent_press']['clubs'])==IDS and co['independent_press']['not_counted_independent_if_syndicated'] is True and co['crb']['confirmed_year']==2008 and co['gama']['b_through']==2008 and co['gama']['c_from']==2009 and co['marilia']['b_through']==2008 and co['criciuma']['campaign_2008']==[41,38,11,8,19,40,54],'Elemento factual de descenso não confirmado')
 require(rec['scoped_alias']=={'raw_archive':'Santo André-SP','normalized':'Santo André','no_global_alias':True},'Alias escopado omitido')
 require(rec['discrepancy_resolution']=={'game_256':{'rsssf':[1,0],'cbf':[2,1],'home':'Fortaleza','away':'Criciúma','round':26,'source':'CBF official match and Bola standings; no changes to W/D/L or points'},'rsssf_table_printed_issues':{'Bragantino_points':57,'Bola_printed_points':58,'Juventude_printed':[55,38,16,8,14,49,46],'Juventude_reconstructed':[56,38,16,8,14,51,48],'America_reconstructed_goals':[46,51],'America_bola_goals':[47,52],'not_in_descent_cut_or_points':True}},'Discrepância não preservada')
 order,stats=reconstruct(raw,rec);s=rec['secondary_table'];require([x['position'] for x in s]==list(range(1,21)) and [x['label'] for x in s]==order,'Ordem do arquivo secundário diverge')
 for r in s:
  name=r['label'];v=stats[name].copy()
  if name=='Bragantino':require(v[0]==57,'Pontos Bragantino não reproduzidos');v[0]=58
  if name=='América':require(v[-2:]==[46,51],'Gols América não reproduzidos');v[-2:]=[47,52]
  require(v==r['values'],'Tabela secundária e reconstrução divergem')
 require(order[-6:]==['América','Fortaleza','Marília','Criciúma','Gama','CRB'] and stats['Fortaleza'][:3]==[45,38,12] and stats['Marília'][:3]==[45,38,11],'Corte esportivo divergente')
 d=validate(dest['origin_matches'],True,archive('rsssf-serie-c-2009-original',dest_raw))
 for pos,name,uf,cid,cbfid,g in CLUBS:
  require(order[pos-1]==name and cat[cid]['state']==uf and s[pos-1]['uf']==uf and s[pos-1]['values']==stats[name] and d[g][1][cbfid][1]==8,'Corte, UF ou presença efetiva no destino divergente')
 return tuple(x[3] for x in CLUBS)
def load_accepted_b_c_2008(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';b=(docs/'descenso-b2008-recibo.bin').read_bytes();dest=(docs/'cbf-descenso-c2009-recibo.bin').read_bytes();require(sha256(b).hexdigest()==RECEIPT_DIGEST and sha256(dest).hexdigest()==DEST_DIGEST,'Recibo alterado')
 c=json.loads((root/'config/observatory.json').read_text());ids=reconcile(json.loads(b),json.loads(dest),{x['id']:x for x in c['clubs']},(docs/f'{AID}.bin').read_bytes(),(docs/'rsssf-serie-c-2009-original.bin').read_bytes())
 eid='relegation_b_c:2008';ds=[Decision(f'serie-b-descenso-2008-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1','2027-01-01T07:05:00Z','Quatro descensos corroborados por 329 partidas oficiais/380 RSSSF, rodada 38, FGF e presença efetiva C2009, regra transcrita e imprensa; originais REC e tabela oficial integral ausentes.') for cid in ids]
 return tuple(materialize_approved(ds,[Edition(eid,'relegation_b_c',2008,'CBF','BR')],[Evidence(AID,URL,DIGEST,'historical_archive')],archive_root=docs))
