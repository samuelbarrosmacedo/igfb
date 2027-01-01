"""Six factual B2004 descents. No inference of modern formats or legal identity."""
from pathlib import Path
from hashlib import sha256
import json
from .decisions import Decision,materialize_approved
from .registry import Edition,Evidence
from .serie_b_2004_archive import B_DIGEST,C_DIGEST,DESCENTS,ORIGIN_ALIASES,replay_origin,replay_destination,require
from .serie_b_descent_2022_2023_acceptance import SAF_FPF,SAF_REPORT,SAF_SHA
ROOT=Path(__file__).resolve().parents[1]
AID='rsssf-serie-b-2004-original'
DEST_AID='rsssf-serie-c-2005-original'
RECEIPT='descenso-b2004-recibo.json'
RECEIPT_DIGEST='a91809cdae7c8e55445ef38c8bdd61c3ae9cb0c0b826633be0a99224c47c37db'
IDS=frozenset(x[2] for x in DESCENTS)
B_URL='https://www.rsssfbrasil.com/tablesae/br2004l2.htm'
C_URL='https://www.rsssfbrasil.com/tablesae/br2005l3.htm'
SOURCES={
 'fgf':{'url':'https://www.fgf.esp.br/pt/noticias/view.php?q=23609','sha256':'2190d72e80eec5b9729d88b0296ea4575583f3df9dc57a064fec0c7b799ce52a','confirmed_descents':sorted(IDS)},
 'rule':{'url':'https://www.uol.com.br/esporte/futebol/campeonatos/brasileiro/2004/serieb/regulamento.jhtm','sha256':'cb6a22807a8215f8571934db081bc8c07fe6938e12277e942c26df09c77ed140','single_round_24':True,'six_bottom':True,'not_original_rec':True},
 'press':{'url':'https://www1.folha.uol.com.br/fsp/esporte/fk2609200408.htm','sha256':'3c432ee60a187f691bf953665e276d18dd3b3e1547b5333104681b97616e06e6','confirmed_descents':sorted(IDS),'santo_andre_deduction':12},
 'ebc':{'url':'https://memoria.ebc.com.br/agenciabrasil//noticia/2004-01-09/cbf-divulga-tabela-da-serie-b-do-campeonato-brasileiro','sha256':'4eb41453cf79e8e1b61b62107af4605067f7b50ad3b80d87f74be3a1f632f556','first_stage_matches':276,'six_bottom':True},
 'dgabc':{'url':'https://www.dgabc.com.br/Noticia/123386/santo-andre-perde-e-se-despede-da-serie-b-do-brasileiro','access':'indexed_text','santo_andre_final':29,'deduction':12,'original_stjd_decision_recovered':False},
}
CONTINUITY={'club_id':'londrina','event_identity':'Londrina Esporte Clube (associação, PR)','sporting_only':True,'same_legal_entity_claim':False,'club_report_url':SAF_REPORT,'club_report_sha256':SAF_SHA,'federation_url':SAF_FPF}

def expected_receipt(braw,craw):
 order,stats=replay_origin(braw);dest=replay_destination(craw)
 return {'scope':'six factual first-stage descents only','original_rec_recovered':False,'sources':SOURCES,
  'londrina_continuity':CONTINUITY,
  'origin':{'url':B_URL,'sha256':B_DIGEST,'teams':24,'rounds':23,'matches':276,'aliases':ORIGIN_ALIASES,
    'santo_andre':{'on_pitch':41,'deduction':12,'final':29,'player_names_in_conflict_not_resolved':True},
    'cut':{'vila_nova':27,'america_rn':26},
    'table':[{'name':n,'position':i,'campaign':stats[n]} for i,n in enumerate(order,1)]},
  'destination':{'url':C_URL,'sha256':C_DIGEST,'scope':'six first-stage groups only','matches':72,
     'nacional_pb_deduction_context_only':6,'group_campaigns':{str(g):v for g,v in dest.items()}},
  'accepted':[{'name':n,'position':order.index(n)+1,'uf':uf,'club_id':cid,'group':g,'destination_campaign':dest[g][n]} for n,uf,cid,g in DESCENTS]}

def reconcile(rec,cat,braw,craw):
 require(rec==expected_receipt(braw,craw),'Recibo, campanhas, identidade ou corroboração divergente')
 for n,uf,cid,g in DESCENTS:
  c=cat.get(cid,{})
  require(c.get('state')==uf and c.get('identity_source_ids') and rec['destination']['group_campaigns'][str(g)][n][1]==6,'Identidade ou presença de destino ausente')
 require(cat['londrina']['city']=='Londrina','Identidade territorial divergente')
 return tuple(x['club_id'] for x in rec['accepted'])

def load_accepted_b_c_2004(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';b=(docs/RECEIPT).read_bytes()
 require(sha256(b).hexdigest()==RECEIPT_DIGEST,'Recibo alterado')
 c=json.loads((root/'config/observatory.json').read_text())
 ids=reconcile(json.loads(b),{x['id']:x for x in c['clubs']},(docs/f'{AID}.bin').read_bytes(),(docs/f'{DEST_AID}.bin').read_bytes())
 eid='relegation_b_c:2004'
 ds=[Decision(f'serie-b-descenso-2004-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1',
    '2027-01-01T08:05:00Z','Seis descensos da primeira fase de 276 partidas, FGF, EBC e imprensa; 72 partidas de destino. REC original não recuperado.') for cid in ids]
 return tuple(materialize_approved(ds,[Edition(eid,'relegation_b_c',2004,'CBF','BR')],
    [Evidence(AID,B_URL,B_DIGEST,'historical_archive'),Evidence(DEST_AID,C_URL,C_DIGEST,'historical_archive')],archive_root=docs))
