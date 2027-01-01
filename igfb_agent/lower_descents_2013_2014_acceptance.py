"""Narrow documentary acceptance: B2013, B2014 and C2014 only."""
from hashlib import sha256
import html
import json
from pathlib import Path
import re

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .lower_descents_2016_2017_acceptance import require,exact_source

ROOT=Path(__file__).resolve().parents[1]
ARCHIVE={
 'b2013':('rsssf-serie-b-2013-original','https://rsssfbrasil.com/tablesae/br2013l2.htm','d1f409638199701b548d6db1652b6ac7f855535880b774683c698455075aeb3a'),
 'b2014':('serie-b-2014-fatos-confrontados','https://www.uol.com.br/esporte/futebol/campeonatos/serie-b/2014/jogos/','761067e8932cd24f990bdcae900142420dad7069791f98b47f95ae1d647154cb'),
 'c2014':('rsssf-serie-c-2014-original','https://rsssfbrasil.com/tablesae/br2014l3.htm','a007d514f4f0b761e4996b6643c4ffe786771651d1eed0a7c8b2df968644dab9'),
}
RECEIPTS={
 'descensos-2013-2014-cbf-recibo.json':'9e79bdd7a65eab6da857880d513ffb9ef4e2c6a555fd85a717db2f3c153ab75d',
 'classificacoes-cbf-2015-2017-recibo.json':'0d966c5ec69df5468cbb264e32892275a25907c8debd65fa2c7d5211b9137b17',
}
# key, group, position, exact organizer name, independent name, UF, id, destination label
CLUBS=(
 ('b2013',None,17,'Guaratinguetá - SP','Guaratinguetá','SP','guaratingueta','Guaratinguetá - SP'),
 ('b2013',None,18,'Paysandu - PA','Paysandu','PA','paysandu','Paysandu - PA'),
 ('b2013',None,19,'São Caetano - SP','São Caetano','SP','sao_caetano','São Caetano - SP'),
 ('b2013',None,20,'A.s.a. - AL','ASA','AL','asa','Asa - AL'),
 ('b2014',None,17,'América - RN','América-RN','RN','america_rn','América - RN'),
 ('b2014',None,18,'Icasa - CE','Icasa 2','CE','icasa','Icasa - CE'),
 ('b2014',None,19,'Vila Nova - GO','Vila Nova-GO','GO','vila_nova_go','Vila Nova - GO'),
 ('b2014',None,20,'Portuguesa - SP','Portuguesa','SP','portuguesa','Portuguesa - SP'),
 ('c2014','A',9,'Treze - PB','Treze','PB','treze_pb','Treze - PB'),
 ('c2014','A',10,'C.r.a.c. - GO *','CRAC','GO','crac','Crac - GO'),
 ('c2014','B',9,'São Caetano - SP','São Caetano','SP','sao_caetano','São Caetano - SP'),
 ('c2014','B',10,'Duque de Caxias - RJ','Duque de Caxias','RJ','duque_de_caxias','Duque de Caxias - RJ'),
)
IDS={k:frozenset(c[6] for c in CLUBS if c[0]==k) for k in ARCHIVE}
NEW=frozenset({'crac','duque_de_caxias'})
RULES={'b2013':(10,4,4),'b2014':(10,4,4),'c2014':(15,5,4)}
BOLA_LABELS={17:'AMÉRICA (RN)',18:'ICASA (CE)',19:'VILA NOVA (GO)',20:'PORTUGUESA (SP)'}

def read_archive(raw,key):
 require(sha256(raw).hexdigest()==ARCHIVE[key][2],'Hash de fonte independente divergente')
 if key=='b2014':return json.loads(raw)
 text=raw.decode('latin1')
 require('Author: RSSSF Brazil' in text and 'You are free to copy' in text,'Atribuição e permissão RSSSF ausentes')
 return html.unescape(re.sub('<[^>]+>',' ',text))
def independent_metrics(text,key,group,pos,label):
 if key=='b2014':
  require(text['scope']=='Normalized football facts, not a copy of the source documents' and all(exact_source(text[k]) for k in ('uol','bola')),'Recibo independente inválido')
  u=[r for r in text['uol']['rows'] if r['position']==pos and r['label']==label]
  b=[r for r in text['bola']['rows'] if r['position']==pos and r['label']==BOLA_LABELS[pos]]
  require(len(u)==len(b)==1 and u[0]['values']==b[0]['values'],'UOL e Bola na Área divergem')
  return u[0]['values']
 if group=='A':text=text.split('GRUPO A',1)[1].split('GRUPO B',1)[0]
 elif group=='B':text=text.split('GRUPO B',1)[1]
 matches=re.findall(rf'^\s*{pos}\.{re.escape(label)}\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-(\d+)\s+(\d+)\s+Relegated',text,re.M)
 distinct=set(tuple(map(int,m)) for m in matches);require(len(distinct)==1,'Linha RSSSF ausente ou conflitante')
 j,w,e,l,gf,ga,p=next(iter(distinct));return [p,j,w,e,l,gf,ga]

def reconcile(receipt,previous,catalogue,source_ids,raw_archives):
 official=receipt['official'];rules=receipt['rules'];require(set(official)==set(rules)==set(RULES),'Lotes de origem incompletos')
 require(all(exact_source(official[k]) and len(official[k]['rows'])==20 and (r['article'],r['page'],r['count'])==RULES[k] and r['origin_year']==int(k[1:]) and r['destination_year']==int(k[1:])+1 and exact_source(r) for k,r in rules.items()),'Regra de descenso divergente')
 sanction=receipt['crac_sanction'];require(sanction['points']==-3 and sanction['process']=='055/14' and sanction['initial']=='2014-06-03' and sanction['plenary']=='2014-07-17' and exact_source(sanction),'Sanção CRAC ausente')
 interim=receipt['icasa_interim_exclusion'];require(interim['decision_date']=='2014-12-18' and interim['final']=='prescription; 43 points and placement retained' and len(interim['sources'])==2 and len({s['url'] for s in interim['sources']})==2 and all(exact_source(s) for s in interim['sources']),'Decisão final Icasa ausente')
 identities=receipt['identities'];require(set(identities)==NEW,'Identidades incompletas')
 for cid,ident in identities.items():
  c=catalogue.get(cid,{});sid='federacao-descenso-2013-2014-'+cid
  require((c.get('official_name'),c.get('city'),c.get('state'))==(ident['name'],ident['city'],ident['uf']) and exact_source(ident) and sid in c.get('identity_source_ids',[]) and source_ids.get(sid)==ident['url'],'Identidade federativa divergente')
 require(exact_source(identities['duque_de_caxias']['city_source']),'Município do Duque sem fonte')
 require(previous['origin_tables_verified']==6 and len(previous['standings']['c2015'])==20,'Recibo destino C2015 divergente')
 d=receipt['d2015'];require(exact_source(d) and set(d['games'])==IDS['c2014'],'Destino D2015 incompleto')
 texts={k:read_archive(raw_archives[k],k) for k in ARCHIVE}
 result={k:[] for k in ARCHIVE}
 for key,group,pos,label,independent,uf,cid,target in CLUBS:
  require(catalogue.get(cid,{}).get('state')==uf,'Clube canônico ausente ou UF divergente')
  row=[r for r in official[key]['rows'] if r['group']==group and r['position']==pos]
  require(len(row)==1 and row[0]['club_uf']==label,'Linha originária CBF divergente')
  vals=row[0]['values'];ind=independent_metrics(texts[key],key,group,pos,independent)
  penalty=3 if cid=='crac' else 0
  require(vals==[ind[0]-penalty,*ind[1:]],'Sete métricas independentes divergem')
  p,j,w,e,l,gf,ga=vals;require(j==w+e+l==(38 if key.startswith('b') else 18) and p==3*w+e-penalty,'Campanha da origem inválida')
  if key.startswith('b'):
   dest=official['c2014']['rows'] if key=='b2013' else previous['standings']['c2015']
   target_rows=[r for r in dest if r['club_uf']==target]
   require(len(target_rows)==1 and target_rows[0]['values'][1]==18,'Participação Série C destino ausente')
  else:
   games=d['games'][cid]
   require(len(games)==8 and len({m['number'] for m in games})==8 and len({m['round'] for m in games})==8 and all(1<=m['round']<=10 for m in games) and len({m['group'] for m in games})==1 and all(target in (m['home'],m['away']) and len(m['score'])==2 and all(type(s)==int and s>=0 for s in m['score']) for m in games),'Partidas D2015 divergentes')
   opponents=[m['away'] if m['home']==target else m['home'] for m in games]
   require(len(set(opponents))==4 and all(opponents.count(o)==2 for o in set(opponents)),'Destinos D2015 sem quatro adversários em ida e volta')
  result[key].append(cid)
 require(all(len(v)==4 and set(v)==IDS[k] for k,v in result.items()) and len(set(result['b2014']+result['c2014']))==8,'Lote de quatro incompleto ou duplicado')
 return result

def load_accepted_lower_2013_2014(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';rec=[]
 for name,digest in RECEIPTS.items():
  b=(docs/name).read_bytes();require(sha256(b).hexdigest()==digest,'Recibo alterado: '+name);rec.append(json.loads(b))
 cat=json.loads((root/'config/observatory.json').read_text())
 raw={k:(docs/(v[0]+'.bin')).read_bytes() for k,v in ARCHIVE.items()}
 rows=reconcile(*rec,{c['id']:c for c in cat['clubs']},{s['id']:s['url'] for s in cat['sources']},raw)
 editions=[];evidence=[];decisions=[]
 for k,ids in rows.items():
  year=int(k[1:]);competition='relegation_b_c' if k[0]=='b' else 'relegation_c_d';eid=f'{competition}:{year}'
  editions.append(Edition(eid,competition,year,'CBF','BR'));aid,url,h=ARCHIVE[k]
  evidence.append(Evidence(aid,url,h,'secondary' if k=='b2014' else 'historical_archive'))
  for cid in ids:
   rationale='REC, origem CBF arquivada, fonte independente e participação na divisão de destino confrontadas.'
   if cid=='crac':rationale+=' Sanção oficial de três pontos confirmada; 13 em campo e 10 oficiais.'
   if k=='b2014' and cid=='icasa':rationale+=' Exclusão provisória prescrita; classificação final e participação C2015 verificadas.'
   decisions.append(Decision(f'serie-{k[0]}-descenso-{year}-{cid}-v1',eid,cid,'relegated',aid,'igfb:validacao-documental-v1','2027-01-01T05:36:00Z',rationale))
 return tuple(materialize_approved(decisions,editions,evidence,archive_root=docs))

def load_accepted_b_c_2013_2014(root=ROOT):
 return tuple(r for r in load_accepted_lower_2013_2014(root) if r.competition=='relegation_b_c')
def load_accepted_c_d_2014(root=ROOT):
 return tuple(r for r in load_accepted_lower_2013_2014(root) if r.competition=='relegation_c_d')
