"""Six sporting B2002 descents; pre-start withdrawal is distinct context."""
from pathlib import Path
from hashlib import sha256
import json
from .decisions import Decision,materialize_approved
from .registry import Edition,Evidence
from .serie_b_2002_archive import B_DIGEST,C_DIGEST,DESCENTS,ALIASES,MOVED,replay_origin,replay_destination,require
ROOT=Path(__file__).resolve().parents[1]
AID='rsssf-serie-b-2002-original'
DEST_AID='rsssf-serie-c-2003-original'
RECEIPT='descenso-b2002-recibo.json'
RECEIPT_DIGEST='1b003a86a3d3bd12cb21aa96a65e68288342de4ba17d456d8c351b3d049d2eaf'
IDS=frozenset(x[2] for x in DESCENTS)
B_URL='https://www.rsssfbrasil.com/tablesae/br2002l2.htm'
C_URL='https://www.rsssfbrasil.com/tablesae/br2003l3.htm'
IDENTITIES={
 'americano_campos':{'url':'https://servicos.fferj.com.br/ClubesLigas/ViewTeam?alias=13','sha256':'27bf2506e39cf159ffd20e398d079e2d7316ce35589c168f743a6d80065cc726','name':'Americano Futebol Clube','city':'Campos dos Goytacazes','uf':'RJ','publisher':'FERJ'},
 'xv_piracicaba':{'url':'https://piracicaba.sp.gov.br/noticias/codepac-inicia-processo-para-reconhecer-o-xv-de-piracicaba-como-patrimonio-cultural-imaterial/','sha256':'6132699ab67b8d0d06eed94304f425ebb0db0b6aaf7d7a26e046d211fa97f38c','name':'Esporte Clube XV de Novembro de Piracicaba','city':'Piracicaba','uf':'SP','publisher':'Prefeitura de Piracicaba','fpf_confirmation':'https://www.futebolpaulista.com.br/Repositorio/Institucional/2023/Relat%C3%B3rio%20final%20XV.pdf#page=14'},
}
SOURCES={
 'folha':{'url':'https://www1.folha.uol.com.br/folha/esporte/ult92u51027.shtml','sha256':'f21f92cddaf09fa0efe5a410203bd95117e0d0d287202c62066bba58d393d985','confirmed_descents':sorted(IDS)},
 'tribuna':{'url':'https://www.tribunapr.com.br/esportes/cbf-avisa-so-vai-ajudar-33-clubes-da-c/','sha256':'3c83289220e955051e9cc1fb98dd4b37f34e2019c205124b9276aa1b9042b0a7','confirmed_descents':sorted(IDS),'scope':'CBF destination funding and entrants reported by contemporary press'},
 'bola':{'url':'https://www.bolanaarea.com/serie_b_2002.htm','access':'indexed_text_only','six_bottom_first_stage':True,'not_original_rec':True},
 'withdrawal':{'url':'https://www1.folha.uol.com.br/fsp/esporte/fk1108200213.htm','access':'indexed_text_only','malutrom_pre_start_withdrawal':True,'no_admin_outcome_accepted':True},
 'bragantino_continuity':{'url':'https://www.cbf.com.br/futebol-brasileiro/noticias/detalhes/competicoes-campeonato-brasileiro-serie-a/red-bull-bragantino-completa-97-anos','previous_document':'ACEITE_DESCENSOS_A_B_1998.md','sporting_only':True,'same_legal_entity_claim':False}
}
def expected_receipt(braw,craw):
 order,stats=replay_origin(braw);dest,diffs=replay_destination(craw)
 return {'scope':'six sporting first-stage descents only','original_rec_recovered':False,'sources':SOURCES,'new_identities':IDENTITIES,
  'origin':{'url':B_URL,'sha256':B_DIGEST,'teams':26,'matches':325,'archive_blocks_not_inferred_rounds':True,'moved_without_round':sorted([list(p) for p in MOVED]),'aliases':ALIASES,
  'malutrom_context':'withdrew before start; Guarany of Sobral replaced, no seventh sporting result','cut':{'nautico':[32,9,3],'americano':[32,9,-2]},
  'table':[{'position':i,'name':n,'campaign':stats[n]} for i,n in enumerate(order,1)]},
  'destination':{'url':C_URL,'sha256':C_DIGEST,'scope':'six first-stage groups only','matches':42,'guaxupe_withdrawal_context_only':True,'group_campaigns':{str(g):v for g,v in dest.items()},'printed_discrepancies':json.loads(json.dumps(diffs))},
  'accepted':[{'position':order.index(n)+1,'name':n,'uf':uf,'club_id':cid,'group':g,'destination_campaign':dest[g][n]} for n,uf,cid,g in DESCENTS]}
def reconcile(rec,cat,sources,braw,craw):
 require(rec==expected_receipt(braw,craw),'Recibo ou campanhas divergentes')
 for n,uf,cid,g in DESCENTS:
  c=cat.get(cid,{})
  require(c.get('state')==uf and c.get('identity_source_ids') and rec['destination']['group_campaigns'][str(g)][n][1]==(6 if g==20 else 4),'Identidade ou presença de destino ausente')
 for cid,v in IDENTITIES.items():
  c=cat[cid];sid='identidade-descenso-b2002-'+cid
  require(c['identity_source_ids']==[sid] and sources.get(sid)==v['url'] and (c['official_name'],c['city'],c['state'],c['crest'])==(v['name'],v['city'],v['uf'],None),'Identidade nova divergente')
 require(cat['bragantino']['city']=='Bragança Paulista' and cat['guarany_sobral']['city']=='Sobral','Continuidade esportiva ou homônimo divergente')
 return tuple(x['club_id'] for x in rec['accepted'])
def load_accepted_b_c_2002(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';b=(docs/RECEIPT).read_bytes()
 require(sha256(b).hexdigest()==RECEIPT_DIGEST,'Recibo alterado')
 c=json.loads((root/'config/observatory.json').read_text())
 ids=reconcile(json.loads(b),{x['id']:x for x in c['clubs']},{x['id']:x['url'] for x in c['sources']},(docs/f'{AID}.bin').read_bytes(),(docs/f'{DEST_AID}.bin').read_bytes())
 eid='relegation_b_c:2002'
 ds=[Decision(f'serie-b-descenso-2002-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1',
   '2027-01-01T08:18:00Z','Seis descensos esportivos confirmados pela imprensa e 325 partidas da origem, 42 de destino. Malutrom desistente não integra o corte. REC original ausente.') for cid in ids]
 return tuple(materialize_approved(ds,[Edition(eid,'relegation_b_c',2002,'CBF','BR')],
  [Evidence(AID,B_URL,B_DIGEST,'historical_archive'),Evidence(DEST_AID,C_URL,C_DIGEST,'historical_archive')],archive_root=docs))
