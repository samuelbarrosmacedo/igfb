"""Internal factual semifinal eliminations, in a separate lane from final outcomes."""
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
from hashlib import sha256
from collections import Counter
import json
from .copa_do_brasil_semifinal_documentary import build_semifinal_review
from .copa_do_brasil_semifinal_archive import tie
from .lower_descents_2016_2017_acceptance import require,exact_source
from .decisions import Decision,materialize_approved
from .registry import Edition,Evidence
ROOT=Path(__file__).resolve().parents[1]
YEARS=tuple(range(1989,2026))
RECEIPT='copa-do-brasil-semifinais-1989-2025-recibo.json'
ZIP='rsssf-copa-do-brasil-semifinais-1989-2025.zip'
RECEIPT_HASH='04d23693d1108ed2f6e77dde74b075905dc9108ee7b1fa1991541357d4d9ee2e'
ARCHIVE_HASH='83e8a2d2faece74ce9f1063116aefba869e4cae860d179978c6741cc5f55cfec'
MAP={1990:('nautico_capibaribe_recife_1990','nautico'),1994:('linhares_esporte_clube_es_1994','linhares_esporte_clube_es'),2001:('ponte_preta_campinas_2001','ponte_preta'),2004:('quinze_novembro_campo_bom_2004','quinze_novembro_campo_bom'),2006:('ipatinga_mg_2006','ipatinga')}
NEW={
 'linhares_esporte_clube_es':('Linhares Esporte Clube','ES','Linhares','https://www.futebolcapixaba.com/arquivo/historia-6/'),
 'quinze_novembro_campo_bom':('Clube 15 de Novembro','RS','Campo Bom','https://www.campobom.rs.gov.br/turismo/')}
EXPECTED={1989: ('flamengo', 'goias'), 1990: ('criciuma', 'nautico'), 1991: ('coritiba', 'remo'), 1992: ('palmeiras', 'sport'), 1993: ('flamengo', 'vasco'), 1994: ('linhares_esporte_clube_es', 'vasco'), 1995: ('flamengo', 'vasco'), 1996: ('flamengo', 'gremio'), 1997: ('corinthians', 'palmeiras'), 1998: ('santos', 'vasco'), 1999: ('internacional', 'palmeiras'), 2000: ('atletico_mg', 'santos'), 2001: ('coritiba', 'ponte_preta'), 2002: ('atletico_mg', 'sao_paulo'), 2003: ('goias', 'sport'), 2004: ('quinze_novembro_campo_bom', 'vitoria'), 2005: ('ceara', 'cruzeiro'), 2006: ('fluminense', 'ipatinga'), 2007: ('botafogo', 'brasiliense'), 2008: ('botafogo', 'vasco'), 2009: ('coritiba', 'vasco'), 2010: ('atletico_go', 'gremio'), 2011: ('avai', 'ceara'), 2012: ('gremio', 'sao_paulo'), 2013: ('goias', 'gremio'), 2014: ('flamengo', 'santos'), 2015: ('fluminense', 'sao_paulo'), 2016: ('cruzeiro', 'internacional'), 2017: ('botafogo', 'gremio'), 2018: ('flamengo', 'palmeiras'), 2019: ('cruzeiro', 'gremio'), 2020: ('america_mg', 'sao_paulo'), 2021: ('flamengo', 'fortaleza'), 2022: ('fluminense', 'sao_paulo'), 2023: ('corinthians', 'gremio'), 2024: ('corinthians', 'vasco'), 2025: ('cruzeiro', 'fluminense')}
def evidence_id(year):return f'rsssf-copa-do-brasil-semifinais-{year}'
def recognized_semifinal(row):
 return row.competition=='copa_do_brasil' and row.outcome=='semifinal' and row.club in EXPECTED.get(row.year,()) and row.evidence_id==evidence_id(row.year)
def reconcile(rec,doc,catalog,sources,archives):
 require(rec['scope']=='eliminated_semifinalists_with_validated_finals_only' and rec['no_extra_award_for_finalists'] is True and rec['ranking_authorized'] is False,'Escopo semifinal sem ranking obrigatório')
 require(rec['archive_sha256']==ARCHIVE_HASH and rec['penalties_orientation_exceptions']=={'1990_goias':'explicit_named_goias_3_1','2015_palmeiras':'rsssf_4_1_pk_in_winner_order_confirmed_by_cbf_club_documentary'},'Exceções de orientação ou arquivo divergentes')
 require([e['year'] for e in doc['editions']]==list(YEARS) and doc['ties_documented']==74 and doc['approved_results']==0 and doc['ranking_authorized'] is False,'Dossiê documental de origem incompleto')
 require([s['year'] for s in rec['sources']]==list(YEARS) and set(archives)==set(YEARS) and set(rec['isolated_links'])==set(map(str,MAP)),'Acervo ou vínculos locais incompletos')
 require(set(rec['semifinalists'])==set(map(str,YEARS)),'Manifesto semifinal incompleto')
 decisions=[]
 for e,src in zip(doc['editions'],rec['sources']):
  y=e['year'];raw=archives[y];url=f'https://www.rsssfbrasil.com/tablesae/cbr{y}.htm'
  require(src['file']==f'rsssf-cbr{y}.html' and src['url']==url and src['sha256']==sha256(raw).hexdigest() and src['original'] is True and src['explicit_copy_with_attribution'] is True and b'You are free to copy' in raw,'Original RSSSF alterado ou atribuição ausente')
  if e.get('independent_sha256'):require(e['independent_sha256']==src['sha256'],'Hash independente histórico diverge')
  actual_ids=[]
  for t in e['ties']:
   w,d=t['winner'],t['eliminated'];legs,p=tie(raw,y,w,d)
   require(legs==[t['first_leg'],t['return_leg']] and p==t['penalties'],'Placar independente diverge')
   cid=d
   if y in MAP and d==MAP[y][0]:
    link=rec['isolated_links'][str(y)];identity=e['isolated_identity'];cid=MAP[y][1]
    require((link['documentary_id'],link['canonical_id'],link['year'],link['scope'])==(d,cid,y,'event_only_no_global_alias'),'Vínculo local indevido')
    require((link['name'],link['state'],link['city'],link['documentary_source_url'])==(identity['name'],identity['uf'],identity['locality'],identity['source_url']),'Identidade documental divergente')
    cat=catalog.get(cid,{})
    require((cat.get('state'),cat.get('city'))==(link['state'],link['city']),'Cidade/UF canônica divergente')
    if cid in NEW:
     name,uf,city,iurl=NEW[cid];sid='identidade-copa-semi-'+cid
     require(cid!=d and cat.get('official_name')==name and sid in cat.get('identity_source_ids',[]) and sources.get(sid)==iurl and exact_source(link['identity_source']) and link['identity_source']['url']==iurl,'Novo cadastro histórico sem fonte ou confundido')
    elif cid in ('nautico','ponte_preta'):
     require(cat.get('official_name')==link['name'],'Identidade antiga não coincide')
    else:
     require(cid=='ipatinga' and link['name']=='Ipatinga Futebol Clube' and 'cbf-ipatinga-2008-consulta' in cat.get('identity_source_ids',[]) and identity['scope']=='participant_2006_only_not_saf_equivalence','Equivalência Ipatinga/SAF não demonstrada')
   require(cid in catalog and cid!=w and w in catalog,'Identidade de semifinalista ou finalista ausente')
   actual_ids.append(cid)
   decisions.append(Decision(f'copa-do-brasil-semifinal-{y}-{cid}-documental-v1',f'copa_do_brasil:{y}',cid,'semifinal',evidence_id(y),'igfb:validacao-documental-v1','2027-01-01T07:09:00Z','Eliminação na semifinal (ida, volta e desempate) conciliada com RSSSF e dossiê institucional; finalistas já registrados, sem nova pontuação pública.'))
  require(tuple(sorted(actual_ids))==EXPECTED[y] and rec['semifinalists'][str(y)]==actual_ids and len(set(actual_ids))==2 and not set(actual_ids)&{x['winner'] for x in e['ties']},'Par de eliminações não concilia com finalistas')
 require(len(decisions)==74 and len({(x.edition_id,x.club) for x in decisions})==74,'Semifinais duplicadas ou incompletas')
 return decisions
def load_accepted_copa_semifinals(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';b=(docs/RECEIPT).read_bytes();z=(docs/ZIP).read_bytes()
 require(sha256(b).hexdigest()==RECEIPT_HASH and sha256(z).hexdigest()==ARCHIVE_HASH,'Recibo ou ZIP alterado')
 rec=json.loads(b);c=json.loads((root/'config/observatory.json').read_text());catalog={x['id']:x for x in c['clubs']};sources={x['id']:x['url'] for x in c['sources']}
 with ZipFile(docs/ZIP) as f, TemporaryDirectory(prefix='igfb-copa-semis-') as tmp:
  require(f.namelist()==[f'rsssf-cbr{y}.html' for y in YEARS],'Membros ZIP divergentes')
  archives={y:f.read(f'rsssf-cbr{y}.html') for y in YEARS}
  ds=reconcile(rec,build_semifinal_review(root),catalog,sources,archives)
  es=[Edition(f'copa_do_brasil:{y}','copa_do_brasil',y,'CBF') for y in YEARS]
  ev=[Evidence(evidence_id(s['year']),s['url'],s['sha256'],'historical_archive') for s in rec['sources']]
  for y,b in archives.items():(Path(tmp)/f'{evidence_id(y)}.bin').write_bytes(b)
  return tuple(materialize_approved(ds,es,ev,archive_root=Path(tmp)))
