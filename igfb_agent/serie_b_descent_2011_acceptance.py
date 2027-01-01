"""B2011 descent: CBF REC, FGF final table, independent archive and C2012 destination."""
from hashlib import sha256
from pathlib import Path
import html,json,re
from .decisions import Decision,materialize_approved
from .registry import Edition,Evidence
from .lower_descents_2016_2017_acceptance import require,exact_source
from .serie_c_descent_2012_acceptance import facts as c2012_facts,campaign
ROOT=Path(__file__).resolve().parents[1]
AID='rsssf-serie-b-2011-original'
URL='https://rsssfbrasil.com/tablesae/br2011l2.htm'
DIGEST='d07a0359fb3a1d36f4db145a6e39e55009b7410419fe9f4edcc7e47e0cbbf81a'
RECEIPTS={'descenso-b2011-recibo.json':'5e582eb2bb1fab0fbea059feb3a8c593c889de83b8df7021b6e78de7753c2ada','cbf-descenso-c2012-recibo.bin':'51eb681efe9ca49e910da10fac3a9a021e33f149fef8d4f47de3bbeabab7cb48'}
CLUBS=((17,'Icasa','CE','icasa',20253,3),(18,'Vila Nova','GO','vila_nova_go',20079,5),(19,'Salgueiro','PE','salgueiro_pe',21788,11),(20,'Duque de Caxias','RJ','duque_de_caxias',21796,14))
IDS=frozenset(x[3] for x in CLUBS)
def reconcile(rec,dest,cat,raw):
 require(sha256(raw).hexdigest()==DIGEST,'Hash RSSSF divergente')
 s=raw.decode('latin1');require('RSSSF Brazil' in s and 'You are free to copy' in s,'Atribuição/permissão ausente')
 t=html.unescape(re.sub('<[^>]+>',' ',s))
 require(set(rec['sources'])=={'fgf','rec_b2011','rec_c2012','bola_b2011'} and all(exact_source(x) for x in rec['sources'].values()),'Fontes incompletas')
 require(rec['sources']['rec_c2012']==dest['sources']['origin_rec'],'REC do destino divergente')
 require(rec['rule']=={'article':10,'physical_page':4,'descents':4,'origin_year':2011,'destination_year':2012},'Regra original divergente')
 require(rec['sanction']=={'label':'Salgueiro','points':-3,'date':'2011-10-31','round':29,'authority':'STJD'},'Sanção divergente')
 rows=rec['official_federation_classification']
 require(len(rows)==20 and [x['position'] for x in rows]==list(range(1,21)) and len({x['label'] for x in rows})==20,'Classificação FGF incompleta')
 require(sum(x['values'][5] for x in rows)==sum(x['values'][6] for x in rows)==1012,'Total gols divergente')
 require([x['position'] for x in rows if x['relegated']]==[17,18,19,20],'Corte FGF divergente')
 table=t.split('Table:',1)[1].split('[6] Lost 3 points',1)[0]
 raw_rows={}
 for m in re.finditer(r'^\s*(\d+)\.([^\d\n]+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-(\d+)\s+(\d+)',table,re.M):
  pos,label,j,w,e,l,gf,ga,p=m.groups();pos=int(pos)
  require(pos not in raw_rows,'Linha RSSSF duplicada')
  raw_rows[pos]=(label.strip(),list(map(int,(p,j,w,e,l,gf,ga))))
 require(len(raw_rows)==20,'Classificação RSSSF incompleta')
 for r in rows:
  p,j,w,e,l,gf,ga=r['values'];label=r['label'];pos=r['position']
  require(j==w+e+l==38 and p==3*w+e-(3 if label=='Salgueiro' else 0),'Campanha/sanção divergente')
  require(raw_rows[pos]==('Sport' if label=='Sport Recife' else label,r['values']),'FGF e RSSSF divergem')
 keys=[(r['values'][0],r['values'][2],r['values'][5]-r['values'][6],r['values'][5]) for r in rows]
 require(keys==sorted(keys,reverse=True) and len(set(keys))==20,'Ordem REC divergente')
 annex=rec['destination_annex']
 require(len(annex)==4 and {(x['row'],x['uf'],x['label'],x['origin']) for x in annex}=={(n,uf,label,'Série B') for _,label,uf,_,_,n in CLUBS},'Anexo nominal divergente')
 secondary=rec['secondary_unadjusted'];require(len(secondary)==4,'Tabela secundária incompleta')
 actual,missing=c2012_facts(dest)
 for pos,label,uf,cid,club_id,n in CLUBS:
  require(cat.get(cid,{}).get('state')==uf,'Identidade/UF divergente')
  r=rows[pos-1];v=r['values'];require(r['label']==label,'Clube FGF divergente')
  b=[x for x in secondary if x['position']==pos and x['label']==label]
  require(len(b)==1 and b[0]['values']==[v[0]+(3 if label=='Salgueiro' else 0),*v[1:]],'Tabela secundária ou ajuste divergente')
  stats,opponents=campaign(actual+[missing],club_id)
  require(stats[1]==18 and len(set(opponents))==9 and all(opponents.count(o)==2 for o in set(opponents)),'Participação efetiva C2012 não comprovada')
  stats_cbf,_=campaign(actual,club_id);require(stats_cbf[1]==(17 if cid=='duque_de_caxias' else 18),'Cobertura CBF alterada sem evidência')
 return tuple(x[3] for x in CLUBS)
def load_accepted_b_c_2011(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';r=[]
 for name,h in RECEIPTS.items():
  b=(docs/name).read_bytes();require(sha256(b).hexdigest()==h,'Recibo alterado: '+name);r.append(json.loads(b))
 c=json.loads((root/'config/observatory.json').read_text());ids=reconcile(*r,{x['id']:x for x in c['clubs']},(docs/f'{AID}.bin').read_bytes())
 eid='relegation_b_c:2011'
 decisions=[Decision(f'serie-b-descenso-2011-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1','2027-01-01T06:10:00Z','REC art.10, classificação final FGF, RSSSF e Anexo A C2012; destino efetivo confirmado com ressalva de um jogo Duque-Caxias não disponível na CBF.') for cid in ids]
 return tuple(materialize_approved(decisions,[Edition(eid,'relegation_b_c',2011,'CBF','BR')],[Evidence(AID,URL,DIGEST,'historical_archive')],archive_root=docs))
