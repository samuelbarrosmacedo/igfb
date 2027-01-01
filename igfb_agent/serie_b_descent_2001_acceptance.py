"""Four direct and two playoff B2001 descents. Destination nonparticipants documented."""
from pathlib import Path
from hashlib import sha256
import json
from .decisions import Decision,materialize_approved
from .registry import Edition,Evidence
from .serie_b_2001_archive import B_DIGEST,C_DIGEST,DESCENTS,GROUPS,replay_origin,replay_destination,require
ROOT=Path(__file__).resolve().parents[1]
AID='rsssf-serie-b-2001-original';DEST_AID='rsssf-serie-c-2002-original';RECEIPT='descenso-b2001-recibo.json'
RECEIPT_DIGEST='6d3808fa5ff5c6707be658fae3df978e3f5aa1e1cfefc1bdd57d7a10a41ee32e'
IDS=frozenset(x[2] for x in DESCENTS)
B_URL='https://www.rsssfbrasil.com/tablesae/br2001l2.htm';C_URL='https://www.rsssfbrasil.com/tablesae/br2002l3.htm'
IDENTITIES={
 'nacional_am':{'url':'https://www.fafamazonas.com.br/site/clubes/nacional/','sha256':'d669a42536790f01311fe0b5d54b2935a9b4c47e4204a9b81ed345214abdd9f3','name':'Nacional Futebol Clube','uf':'AM','city':'Manaus','publisher':'Federação Amazonense de Futebol'},
 'tuna_luso':{'url':'https://www.fpfpara.com.br/filiado/22','sha256':'be262719504289ca7a90a5c257fcaa4acb42bd4d38b1d69d6af4bd6aaf61a6de','name':'Tuna Luso Brasileira','uf':'PA','city':'Belém','publisher':'Federação Paraense de Futebol'},
 'sergipe':{'url':'https://fsf-se.com.br/times/sergipe/','access':'indexed_text_only_HTTP_503','corroboration':'https://www.aracaju.se.gov.br/noticias/78242/praca-inacio-barbosa-homenageia-o-fundador-da-cidade','name':'Club Sportivo Sergipe','uf':'SE','city':'Aracaju','publisher':'Federação Sergipana de Futebol'},
 'serra_es':{'url':'https://futebolcapixaba.com/time/serra-f-c/','sha256':'23355fe78d2af842e52eceb9d684082061be66da10fce549b7f46e23d46c3af0','name':'Sociedade Desportiva Serra Futebol Clube','uf':'ES','city':'Serra','publisher':'Federação de Futebol do Espírito Santo'},
}
SOURCES={
 'direct':{'url':'https://www.terra.com.br/esportes/2001/11/24/104.htm','sha256':'0095e0184e3830de910ca7e5971d37c4399bc760f49785ed19b77dae6f1ef846','direct':sorted(['abc_rn','nacional_am','desportiva_es','serra_es'])},
 'rules':{'url':'https://www.terra.com.br/esportes/2001/12/21/096.htm','sha256':'6b016c1487b3ef6354f9f2b5dd73addfe6bbae812e144c579b9723e4f4ddd279','scope':'CBF playoff schedule reported by press, not original REC'},
 'final':{'url':'https://www.terra.com.br/esportes/2001/12/30/058.htm','sha256':'c7eca1913832f8ad7e55b79f2a8141941a2be77dbccf20f6b65d9308db1bbe00','descents':sorted(IDS)},
 'tuna_playoff':{'url':'https://www.bonde.com.br/esportes/futebol/malutrom-escapa-da-terceirona','sha256':'ff49e9f70f26904e7d5660b4d365bad9af0ae23a9119fa6957a32c6ac0c48b3d','legs_tuna_malutrom':[[1,0],[0,2]]},
 'dgabc':{'url':'https://www.dgabc.com.br/Noticia/172162/serie-b-do-brasileiro-define-os-dois-clubes-rebaixados','access':'indexed_text_only','direct':sorted(['abc_rn','nacional_am','desportiva_es','serra_es'])},
 'sanction':{'url':'https://www.terra.com.br/esportes/2001/10/18/160.htm','sha256':'4f09dccf079c8d00306ee1dcc187ede8fd8fb10e6a5c907f2161ade3248859ef','xv_deduction':5,'original_decision':False},
 'serra_absence':{'url':'https://ge.globo.com/es/futebol/times/serra/noticia/2024/04/26/serie-d-conheca-a-historia-do-serra-no-campeonato-brasileiro.ghtml','sha256':'5b2e2fdbd9232b0d41092963b1873ba44b58220ee3ef3307b66729aa79a6807f','next_national_appearance':2003,'cause_of_2002_absence_not_asserted':True},
 'desportiva_continuity':{'url':'https://www.futebolcapixaba.com/arquivo/desportiva-ferroviaria-vence-o-atletico-ac-e-garante-vaga-na-copa-do-brasil/','sha256':'060c4d8ec42d260bec8cf8ca9782dcc972d33b9cc647e9ecffe1ba351782ebf1','event_name':'Desportiva Capixaba S/A','scope':'sporting_only','same_legal_entity_claim':False},
 'tuna_destination_discrepancy':{'url':'https://futebol80.com.br/links/times/tunaluso/tunalusojg.htm','access':'indexed_text_only','reported_22_sep_2002':[3,2],'no_correction_to_printed_table':True},
}
def expected_receipt(braw,craw):
 st,playoff=replay_origin(braw);d,diff=replay_destination(craw)
 rec={'scope':'four direct and two playoff sporting descents, not modern aggregate ranking','original_rec_recovered':False,'sources':SOURCES,'new_identities':IDENTITIES,
  'origin':{'url':B_URL,'sha256':B_DIGEST,'teams':28,'matches':364,'playoff_matches':4,'xv_deduction':5,'xv_on_pitch_points':38,'group_campaigns':{str(g):v for g,v in st.items()},'playoffs':playoff},
  'destination':{'url':C_URL,'sha256':C_DIGEST,'matches':62,'scope':'four played destination groups and Desportiva withdrawn group', 'printed_discrepancies':json.loads(json.dumps(diff)),'group_campaigns':{str(g):v for g,v in d.items()},'withdrawal':{'desportiva_es':'listed_withdrew','serra_es':'absent_no_games_reason_not_asserted'}},
  'accepted':[]}
 for n,uf,cid,route,g in DESCENTS:
  origin_group=next(i+1 for i,teams in enumerate(GROUPS) if n in teams)
  rec['accepted'].append({'name':n,'club_id':cid,'uf':uf,'route':route,'origin_group':origin_group,'position':GROUPS[origin_group-1].index(n)+1,'destination_group':g,'destination_campaign':d[g][n] if g in d and n in d[g] else None})
 return rec
def reconcile(rec,cat,sources,braw,craw):
 require(rec==expected_receipt(braw,craw),'Recibo ou campanhas divergentes')
 for n,uf,cid,route,g in DESCENTS:
  c=cat.get(cid,{})
  require(c.get('state')==uf and c.get('identity_source_ids'),'Identidade do evento ausente')
 for cid,v in IDENTITIES.items():
  c=cat[cid];sid='identidade-descenso-b2001-'+cid
  require(c['identity_source_ids']==[sid] and sources.get(sid)==v['url'] and (c['official_name'],c['city'],c['state'],c['crest'])==(v['name'],v['city'],v['uf'],None),'Identidade nova divergente')
 require(cat['desportiva_es']['city']=='Cariacica' and cat['abc_rn']['city']=='Natal','Identidade antiga divergente')
 return tuple(x['club_id'] for x in rec['accepted'])
def load_accepted_b_c_2001(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';b=(docs/RECEIPT).read_bytes()
 require(sha256(b).hexdigest()==RECEIPT_DIGEST,'Recibo alterado')
 c=json.loads((root/'config/observatory.json').read_text())
 ids=reconcile(json.loads(b),{x['id']:x for x in c['clubs']},{x['id']:x['url'] for x in c['sources']},(docs/f'{AID}.bin').read_bytes(),(docs/f'{DEST_AID}.bin').read_bytes())
 eid='relegation_b_c:2001'
 ds=[Decision(f'serie-b-descenso-2001-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1',
   '2027-01-01T08:26:00Z','Quatro descensos diretos e dois em repescagem. Dois grupos de 182 jogos; quatro jogos de playoff. Terra, imprensa e destino corroboram; dois sem participação efetiva, sem confundir descenso e presença.') for cid in ids]
 return tuple(materialize_approved(ds,[Edition(eid,'relegation_b_c',2001,'CBF','BR')],
  [Evidence(AID,B_URL,B_DIGEST,'historical_archive'),Evidence(DEST_AID,C_URL,C_DIGEST,'historical_archive')],archive_root=docs))
