"""Five sporting descents from B1997, distinct from the cancelled 1996 descents."""
from pathlib import Path
from hashlib import sha256
import json
from .decisions import Decision,materialize_approved
from .registry import Edition,Evidence
from .serie_b_1997_archive import B_DIGEST,C_DIGEST,B96_DIGEST,DESCENTS,replay_origin,replay_destination,replay_1996_context,require
ROOT=Path(__file__).resolve().parents[1]
AID='rsssf-serie-b-1997-original';DEST_AID='rsssf-serie-c-1998-original';CTX_AID='rsssf-serie-b-1996-original';RECEIPT='descenso-b1997-recibo.json';RECEIPT_DIGEST='8cfc94e79edbe68ff59e7b1dfd01bd8cc58c5c1e6f1f8ba1993fe68035b940d1'
IDS=frozenset(x[1] for x in DESCENTS)
B_URL='https://www.rsssfbrasil.com/tablesae/br1997l2.htm';C_URL='https://www.rsssfbrasil.com/tablesae/br1998l3.htm';CTX_URL='https://www.rsssfbrasil.com/tablesae/br1996l2.htm'
IDENTITIES={
 'central_pe':{'url':'https://fpf-pe.com.br/pt/noticias/view.php?q=6351','sha256':'a90242bc5f0c86397076a8b6314df63f579f4e5322c2291bc21abe1471f0671c','name':'Central Sport Club','city':'Caruaru','uf':'PE','publisher':'Federação Pernambucana de Futebol'},
 'goiatuba_go':{'url':'https://www.fgf.esp.br/assets/uploads/estadios/laudos/174370647862.pdf#page=2','sha256':'c5fe2e105b53235a850e0f882096c4de538ca5690d3eecc4e0c3cb7872bec5d5','name':'Goiatuba Esporte Clube','city':'Goiatuba','uf':'GO','publisher':'Prefeitura de Goiatuba, laudo publicado pela FGF'}
}
SOURCES={
 'rule':{'url':'https://www1.folha.uol.com.br/fsp/1997/7/02/esporte/17.html','sha256':'264bc157c350317b98252dc9b900f514d9a02f10f22dfd0a8106d427a05b0723','scope':'CBF format reported contemporaneously; last of each five-team group descends'},
 'five':{'url':'https://www.bolanaarea.com/serie_b_1997.htm','sha256':'77c9d3132090f8692a6181b43dba73e55f152c3c18c20ea802ed728f82d3787c','descents':sorted(IDS),'scope':'retrospective corroboration, not official REC'},
 'mogi':{'url':'https://www1.folha.uol.com.br/fsp/1997/10/23/esporte/24.html','sha256':'3cbc1d6c0335cfa73d0ccde230cb53f566c21efc8f564cfb66796fa71aaa8be4','club':'mogi_mirim'},
 'moto':{'url':'https://www1.folha.uol.com.br/fsp/1997/11/26/esporte/26.html','sha256':'b67d90d6b2a081804a06c3b057b3212d64f58d862514e91161745a6b86d6f22d','club':'moto_club'},
 'goiatuba':{'url':'https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1997/09/DIARIO_DA_MANHA_1997_09_04.pdf#page=14','sha256':'6667533ba0e98f12661cd01a86c2da0914d805edfb01983c0780b026b982309f','club':'goiatuba_go'},
 'cancellation':{'url':'https://www.folhadelondrina.com.br/esporte/ricardo-teixeira-foge-e-cbf-divulga-nota-oficial-27287.html','sha256':'ef39cb089bd6f4c05f1f471494ec9b0e9079dda56ae8f555fd7c63bd0c48f490','scope':'CBF statement reproduced in June 1997 cancels 1996 A and B relegation, original act not recovered'}
}
def expected_receipt(braw,craw,b96):
 b=replay_origin(braw);c=replay_destination(craw);ctx=replay_1996_context(b96,b)
 return {'scope':'B1997 five sporting descents only; B1996 cancellation is context','original_rec_recovered':False,'sources':SOURCES,'identities':IDENTITIES,
 'origin':{'url':B_URL,'sha256':B_DIGEST,'matches':100,'campaigns':b},
 'destination':{'url':C_URL,'sha256':C_DIGEST,'matches':60,'campaigns':{str(k):v for k,v in c.items()},'absent_reason_not_asserted':['central_pe','sergipe','goiatuba_go']},
 'context_1996':{'url':CTX_URL,'sha256':B96_DIGEST,**ctx},
 'accepted':[{'club_id':cid,'name':n,'origin_group':g,'position':5,'origin_campaign':b[g][n],'destination_group':dg,'destination_campaign':c[dg][n] if dg is not None else None} for n,cid,uf,g,dg in DESCENTS]}
def reconcile(rec,cat,sources,braw,craw,b96):
 require(rec==expected_receipt(braw,craw,b96),'Receipt or campaigns differ')
 for n,cid,uf,g,dg in DESCENTS:
  require(cat.get(cid,{}).get('state')==uf and cat[cid].get('identity_source_ids'),'Identity missing')
 for cid,v in IDENTITIES.items():
  j=cat[cid];sid='identidade-descenso-b1997-'+cid
  require(j['identity_source_ids']==[sid] and sources.get(sid)==v['url'] and (j['official_name'],j['city'],j['state'],j['crest'])==(v['name'],v['city'],v['uf'],None),'New identity differs')
 return tuple(x['club_id'] for x in rec['accepted'])
def load_accepted_b_c_1997(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';b=(docs/RECEIPT).read_bytes()
 require(sha256(b).hexdigest()==RECEIPT_DIGEST,'Receipt altered')
 cfg=json.loads((root/'config/observatory.json').read_text())
 ids=reconcile(json.loads(b),{x['id']:x for x in cfg['clubs']},{x['id']:x['url'] for x in cfg['sources']},*( (docs/f'{aid}.bin').read_bytes() for aid in (AID,DEST_AID,CTX_AID)))
 eid='relegation_b_c:1997'
 ds=[Decision(f'serie-b-descenso-1997-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1','2027-01-01T09:36:00Z','Últimos dos cinco grupos, regra CBF reproduzida em imprensa, cinco nomes corroborados. Moto e Mogi disputaram C1998; três ausências sem causa afirmada. Descensos de 1996 anulados, sem duplicação.') for cid in ids]
 return tuple(materialize_approved(ds,[Edition(eid,'relegation_b_c',1997,'CBF','BR')],[Evidence(AID,B_URL,B_DIGEST,'historical_archive'),Evidence(DEST_AID,C_URL,C_DIGEST,'historical_archive'),Evidence(CTX_AID,CTX_URL,B96_DIGEST,'historical_archive')],archive_root=docs))
