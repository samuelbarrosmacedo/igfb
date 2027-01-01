"""Two B2003 descents, with nondecisive administrative source discrepancies."""
from pathlib import Path
from hashlib import sha256
import json
from .decisions import Decision,materialize_approved
from .registry import Edition,Evidence
from .serie_b_2003_archive import B_DIGEST,C_DIGEST,DESCENTS,ALIASES,MOVED,ADJUSTMENTS,replay_origin,replay_destination,require
ROOT=Path(__file__).resolve().parents[1]
AID='rsssf-serie-b-2003-original'
DEST_AID='rsssf-serie-c-2004-original'
RECEIPT='descenso-b2003-recibo.json'
RECEIPT_DIGEST='adad2cea18d3d9e61c3669614709ea9cabe60e5706c216719cb6fdf0b29f4be3'
IDS=frozenset(x[2] for x in DESCENTS)
B_URL='https://www.rsssfbrasil.com/tablesae/br2003l2.htm'
C_URL='https://www.rsssfbrasil.com/tablesae/br2004l3.htm'
SOURCES={
 'folha':{'url':'https://www1.folha.uol.com.br/folha/especial/2003/campeonatobrasileiro/serie_b-classificacao.shtml','sha256':'3b2a1c31dfe1ffd54591a20889308e6c2f618f29b00775b0b42a1b8e15bd911d','cut':[['América-MG',24],['Gama',19],['União São João',16]],'nautico_joinville_points_transfer':True,'anapolina_america_rn_points_transfer_shown':False},
 'uol':{'url':'https://www.uol.com.br/esporte/futebol/brasileiro/serieb/class.jhtm','sha256':'34fe911a68e2f60ce854ef8e47f871eacfe5c291ff801a22ccbbb4d000b01d8f','cut':[['América-MG',24],['Gama',19],['União São João',16]],'nautico_joinville_points_transfer':True,'anapolina_america_rn_points_transfer_shown':False,'administrative_match_note':'1-0 Joinville; printed campaign retains field score'},
 'imirante':{'url':'https://imirante.com/esporte/brasil/2004/05/14/serie-c-fmf-vai-indicar-moto-e-sampaio','sha256':'d1c87e97edece815c0f7355cdb2640542fe4b0352d45843e29f2198698dcc30c','confirmed_descents':sorted(IDS),'scope':'CBF destination criteria reproduced in contemporaneous press, not original regulation'},
 'uol_destination':{'url':'https://www.uol.com.br/esporte/futebol/campeonatos/brasileiro/2004/seriec/regulamento.jhtm','sha256':'4f28dc8a5df7facc8dd5459a240218e1143bf7c24c4c85f06897484e8c54e73b','includes_2003_descents':True,'not_original_rec':True},
 'bola':{'url':'https://www.bolanaarea.com/serie_b_2003.htm','access':'indexed_text_only_HTTP_406','two_bottom_first_stage':True}
}

def expected_receipt(braw,craw):
 order,stats,original=replay_origin(braw);dest=replay_destination(craw)
 return {'scope':'two factual descents, first stage only','original_rec_recovered':False,'sources':SOURCES,
  'origin':{'url':B_URL,'sha256':B_DIGEST,'teams':24,'matches':276,'labeled_rounds':23,'moved_without_round':sorted([list(p) for p in MOVED]),'aliases':ALIASES,
   'points_adjustments_from_rsssf':ADJUSTMENTS,'administrative_differences_not_applied_to_other_editions':True,'cut_invariant':True,
   'table':[{'position':i,'name':n,'campaign':stats[n],'on_pitch_points':original[n][0]} for i,n in enumerate(order,1)]},
  'destination':{'url':C_URL,'sha256':C_DIGEST,'scope':'only two first-stage groups','matches':24,'group_campaigns':{str(g):v for g,v in dest.items()}},
  'accepted':[{'position':order.index(n)+1,'name':n,'uf':uf,'club_id':cid,'group':g,'destination_campaign':dest[g][n]} for n,uf,cid,g in DESCENTS]}

def reconcile(rec,cat,braw,craw):
 require(rec==expected_receipt(braw,craw),'Recibo ou campanhas divergentes')
 for n,uf,cid,g in DESCENTS:
  c=cat.get(cid,{})
  require(c.get('state')==uf and c.get('identity_source_ids') and rec['destination']['group_campaigns'][str(g)][n][1]==6,'Identidade ou presença no destino ausente')
 require(cat['uniao_sao_joao_araras']['city']=='Araras' and cat['gama_df']['city']=='Gama','Identidade de clube divergente')
 return tuple(x['club_id'] for x in rec['accepted'])

def load_accepted_b_c_2003(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';b=(docs/RECEIPT).read_bytes()
 require(sha256(b).hexdigest()==RECEIPT_DIGEST,'Recibo alterado')
 c=json.loads((root/'config/observatory.json').read_text())
 ids=reconcile(json.loads(b),{x['id']:x for x in c['clubs']},(docs/f'{AID}.bin').read_bytes(),(docs/f'{DEST_AID}.bin').read_bytes())
 eid='relegation_b_c:2003'
 ds=[Decision(f'serie-b-descenso-2003-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1',
    '2027-01-01T08:10:00Z','Dois descensos confirmados na origem e nos critérios de destino reproduzidos, 276 + 24 partidas. Sanções contextuais não alteram corte; REC original ausente.') for cid in ids]
 return tuple(materialize_approved(ds,[Edition(eid,'relegation_b_c',2003,'CBF','BR')],
    [Evidence(AID,B_URL,B_DIGEST,'historical_archive'),Evidence(DEST_AID,C_URL,C_DIGEST,'historical_archive')],archive_root=docs))
