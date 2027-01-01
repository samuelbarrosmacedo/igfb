"""Six B1998 descents, with actual C1999 participation, independent of 2000 modules."""
from pathlib import Path
from hashlib import sha256
import json
from .decisions import Decision,materialize_approved
from .registry import Edition,Evidence
from .serie_b_1998_archive import B_DIGEST,C_DIGEST,ORIGIN,DESCENTS,replay_origin,replay_destination,require
ROOT=Path(__file__).resolve().parents[1]
AID='rsssf-serie-b-1998-original';DEST_AID='rsssf-serie-c-1999-original';RECEIPT='descenso-b1998-recibo.json'
RECEIPT_DIGEST='554fa617eea788d6a92380e685360ad9a183290be216889b9ce1b9e4690a282b'
IDS=frozenset(x[1] for x in DESCENTS)
B_URL='https://www.rsssfbrasil.com/tablesae/br1998l2.htm';C_URL='https://www.rsssfbrasil.com/tablesae/br1999l3.htm'
IDENTITY={'url':'https://www.juventus.com.br/2017/11/jogo-comemorativo-de-20-anos-do-acesso-a-serie-b-do-campeonato-brasileiro/','sha256':'435d55a69e2c26a7804f6227715ccb5ef1c9755af9e66cb238e24ee8b959a994','name':'Clube Atlético Juventus','city':'São Paulo','uf':'SP','publisher':'Clube Atlético Juventus','scope':'1997 access, 1998 edition identity corroborated by the two archived tables and contemporary press'}
SOURCES={
 'final':{'url':'https://www.uol.com.br/esporte/futebol/serieb.htm','sha256':'dc003566e81bc117ceb979c114769ad98edd76cb5d75d30129b930915d43b1be','date':'1998-12-20','descents':sorted(IDS)},
 'entry':{'url':'https://www1.folha.uol.com.br/fsp/esporte/fk15079918.htm','sha256':'cb8952b7669d35b72c1bbd08726a7e800aafca336ebfa4ccb95aacc7906bace4','date':'1999-07-15','descents':sorted(IDS),'scope':'six clubs start after state selectors'},
 'entry_regional':{'url':'https://www1.folha.uol.com.br/fsp/ribeirao/ri16079910.htm','sha256':'89b88268c9551eb9f8d6a260dde3df7239fe4e545ca0d0844629d22101d3aca1','date':'1999-07-16','descents':sorted(IDS),'independent_of_folha_entry':False},
 'admin_origin':{'url':'https://www1.folha.uol.com.br/fsp/esporte/fk22109814.htm','access':'indexed_text_only','scope':'contemporary dispute, not final administrative decision'},
 'admin_destination':{'url':'https://www.dgabc.com.br/Noticia/278263/justica-desportiva-rejeita-recurso-do-anapolina','access':'indexed_text_only','scope':'appeal rejected, not exact final score'},
}
# Retain only the independently corroborated sporting descent. Administrative scores are archive-reported.
def expected_receipt(braw,craw):
 b,bd=replay_origin(braw);c,cd=replay_destination(craw)
 return {'scope':'B1998 six descents only; no 1999 or 2000 module inference','original_rec_recovered':False,'original_administrative_decisions_recovered':False,
 'sources':SOURCES,'identity':IDENTITY,
 'origin':{'url':B_URL,'sha256':B_DIGEST,'matches':120,'group_campaigns':b,'printed_discrepancies':bd},
 'destination':{'url':C_URL,'sha256':C_DIGEST,'matches':120,'scope':'groups C–F only, after state selectors','group_campaigns':c,'printed_discrepancies':json.loads(json.dumps(cd))},
 'accepted':[{'club_id':cid,'name':n,'origin_group':g,'position':ORIGIN[g].index(n)+1,'origin_campaign':b[g][n],'destination_group':dg,'destination_campaign_replayed':c[dg][dn]} for n,cid,g,dg,dn in DESCENTS]}
def reconcile(rec,cat,sources,braw,craw):
 require(rec==expected_receipt(braw,craw),'Receipt or campaigns diverge')
 states={'atletico_go':'GO','nautico':'PE','volta_redonda':'RJ','americano_campos':'RJ','fluminense':'RJ','juventus_sp':'SP'}
 for cid,uf in states.items():
  x=cat.get(cid,{});require(x.get('state')==uf and x.get('identity_source_ids'),'Identity missing')
 j=cat['juventus_sp'];sid='identidade-descenso-b1998-juventus_sp'
 require(j['identity_source_ids']==[sid] and sources.get(sid)==IDENTITY['url'] and (j['official_name'],j['city'],j['state'],j['crest'])==(IDENTITY['name'],IDENTITY['city'],'SP',None),'Juventus identity diverges')
 require(cat['americano_campos']['city']=='Campos dos Goytacazes' and cat['volta_redonda']['city']=='Volta Redonda','RJ identity diverges')
 return tuple(x['club_id'] for x in rec['accepted'])
def load_accepted_b_c_1998(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';b=(docs/RECEIPT).read_bytes()
 require(sha256(b).hexdigest()==RECEIPT_DIGEST,'Receipt altered')
 cfg=json.loads((root/'config/observatory.json').read_text())
 ids=reconcile(json.loads(b),{x['id']:x for x in cfg['clubs']},{x['id']:x['url'] for x in cfg['sources']},(docs/f'{AID}.bin').read_bytes(),(docs/f'{DEST_AID}.bin').read_bytes())
 eid='relegation_b_c:1998'
 ds=[Decision(f'serie-b-descenso-1998-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1','2027-01-01T09:04:00Z','Quatro sextos e dois piores quintos dos grupos; seis confirmados nominalmente em UOL final e Folha no anúncio C1999. Todos com dez jogos de destino; não homologar placares administrativos nem extrapolar módulos 2000.') for cid in ids]
 return tuple(materialize_approved(ds,[Edition(eid,'relegation_b_c',1998,'CBF','BR')],[Evidence(AID,B_URL,B_DIGEST,'historical_archive'),Evidence(DEST_AID,C_URL,C_DIGEST,'historical_archive')],archive_root=docs))
