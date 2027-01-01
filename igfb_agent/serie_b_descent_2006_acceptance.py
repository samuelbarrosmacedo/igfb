"""Four factual B2006 descents; primary FIFA/CBF sanction confirmed in a historical scan."""
from pathlib import Path
from hashlib import sha256
import json
from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .serie_b_2006_archive import (B_DIGEST,C_DIGEST,DESCENTS,ORIGIN_ALIASES,replay_origin,replay_destination,require)

ROOT=Path(__file__).resolve().parents[1]
AID="rsssf-serie-b-2006-original"
DEST_AID="rsssf-serie-c-2007-original"
RECEIPT="descenso-b2006-recibo.json"
RECEIPT_DIGEST="8dce8d754e076fa57518f55a70b1bb57bdeda57391ebf893357b1258cb47a760"
IDS=frozenset(c[2] for c in DESCENTS)
B_URL="https://www.rsssfbrasil.com/tablesae/br2006l2.htm"
C_URL="https://www.rsssfbrasil.com/tablesae/br2007l3.htm"
IDENTITY_URL="https://www.manaus.am.gov.br/semcom/pesar-ivan-guimaraes/"
NOTICE_URL="https://www.jogosdoguarani.com/2006/determinafifa.tif.tiff"
NOTICE_HASH="4a2afd610fc5d06ee2f011661e087e8295f738f5d40cd5d21f131f19a45b5a14"

def reconcile(rec,cat,sources,braw,craw):
 require(rec['scope']=='factual_transition_with_primary_sanction_not_complete_official_table'
         and rec['origin_rec_original_recovered'] is False and rec['destination_rec_original_recovered'] is False
         and rec['independent_official_match_collection']=='not attempted after previous CBF access denial',
         'Escopo de aceite ou limitações indevidos')
 s=rec['sources']
 require(set(s)=={'fgf','notice','identity','rule','press_final','secondary_full_table','correction_1','correction_2','destination_penalty_context'},'Fontes incompletas')
 f=s['fgf']
 require(f['url']=='https://fgf.esp.br/pt/noticias/view.php?q=14711' and f['publisher']=='Federação Goiana de Futebol'
         and f['sha256']=='24c03e93fef5a67970156c3d36ac5091cec4ef2891e24be3b2379c9cdc3686a8'
         and f['date']=='2013-11-23' and set(f['confirmed_descents'])==IDS,'Confirmação FGF divergente')
 n=s['notice']
 require(n['url']==NOTICE_URL and n['sha256']==NOTICE_HASH and n['pages']==9
         and n['cbf_letter']=={'page':1,'number':'DT-0475/06','date':'2006-08-07','recipient':'Federação Paulista de Futebol','competition':'Série B 2006','club':'Guarani FC','deduction':3}
         and n['fifa_letter']=={'page':3,'ref':'050548','date_as_printed':'02/08/2005','fax_header_date':'06-08-02','decision_date':'2005-10-31','deduction':3,'date_inconsistency_preserved':True},
         'Sanção primária ou data literal divergente')
 i=s['identity'];new=cat.get('sao_raimundo_am',{});sid='identidade-descenso-b2006-sao_raimundo_am'
 require(i['url']==IDENTITY_URL and i['sha256']=='87bd87d73720a1cc4e612fd70fd182cf9b11f02fbe9845d612827ffb85dd252b'
         and (i['club'],i['city'],i['uf'],i['series_b_2000_to_2006'])==('São Raimundo Esporte Clube','Manaus','AM',True)
         and (new.get('official_name'),new.get('city'),new.get('state'),new.get('crest'))==(i['club'],i['city'],i['uf'],None)
         and new.get('identity_source_ids')==[sid] and sources.get(sid)==IDENTITY_URL
         and cat['sao_raimundo_pa']['state']=='PA' and cat['sao_raimundo_pa']['city']=='Santarém',
         'Identidade AM não comprovada ou confusão com PA')
 require(s['rule']['four_bottom'] is True and s['rule']['20_double_round_robin'] is True and s['rule']['not_original_rec'] is True
         and s['press_final']['confirmed_guarani_vila_paysandu_and_crb_survival'] is True
         and s['secondary_full_table']['guarani_penalty']==3 and s['secondary_full_table']['corrected_ituano_vila_campaigns'] is True
         and s['correction_1']['round']==22 and s['correction_1']['score']==[1,1]
         and s['correction_2']['date']=='2006-09-09' and s['correction_2']['score']==[1,1]
         and s['correction_1']['url']!=s['correction_2']['url']
         and s['destination_penalty_context']['printed_araguaina_deduction']==12
         and s['destination_penalty_context']['reversal_then_suspensive_effect_reported'] is True,
         'Corroboração de regra, sanção, correção ou contexto insuficiente')
 o=rec['origin'];d=rec['destination']
 require((o['url'],o['sha256'],o['matches'],o['rounds'])==(B_URL,B_DIGEST,380,38)
         and o['scoped_aliases']==ORIGIN_ALIASES
         and o['sanction']=={'club':'Guarani','in_field_points':47,'penalty':3,'official_points_reported':44}
         and o['score_correction']=={'round':22,'home':'Ituano','away':'Vila Nova','printed':[1,0],'corrected':[1,1],'original_preserved':True,'scorer_line_lists_both_goals':True},
         'Recorte de origem divergente')
 require((d['url'],d['sha256'],d['selected_matches'])==(C_URL,C_DIGEST,48)
         and d['group3_printed_deduction_araguaina']==12
         and d['group3_printed_discrepancy']=={'club':'Ananindeua','goals_against_printed':5,'reconstructed':6,'not_decisive_for_b2006_transition':True}
         and d['scope']=='four first-stage groups, participation only; no final C2007 placement or C-to-D outcome accepted',
         'Recorte de destino divergente')
 order,stats=replay_origin(braw);dest=replay_destination(craw)
 require(o['table']==[{'position':i,'name':n,'campaign':stats[n]} for i,n in enumerate(order,1)]
         and d['groups']=={str(g):v for g,v in dest.items()},'Campanhas não conciliadas')
 actual=[]
 for n,uf,cid,cn,g in DESCENTS:
  require(cid in cat and cat[cid]['state']==uf and cat[cid]['identity_source_ids'] and dest[g][cn][1]==6,
          'Identidade ou participação efetiva de destino divergente')
  actual.append({'position':order.index(n)+1,'name':n,'uf':uf,'club_id':cid,'destination_name':cn,
                 'group':g,'destination_campaign':dest[g][cn]})
 require(rec['accepted']==actual and [x['position'] for x in actual]==[17,18,19,20],
         'Conjunto de descensos divergente')
 return tuple(x['club_id'] for x in actual)

def load_accepted_b_c_2006(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';b=(docs/RECEIPT).read_bytes()
 require(sha256(b).hexdigest()==RECEIPT_DIGEST,'Recibo alterado')
 c=json.loads((root/'config/observatory.json').read_text())
 ids=reconcile(json.loads(b),{x['id']:x for x in c['clubs']},{x['id']:x['url'] for x in c['sources']},
               (docs/f'{AID}.bin').read_bytes(),(docs/f'{DEST_AID}.bin').read_bytes())
 eid='relegation_b_c:2006'
 ds=[Decision(f'serie-b-descenso-2006-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1',
     '2027-01-01T07:49:00Z','Descenso comprovado em 380 partidas RSSSF, FGF, sanção Guarani DT-0475/06, desempate e 48 partidas dos grupos destino; REC original ausente.') for cid in ids]
 return tuple(materialize_approved(ds,[Edition(eid,'relegation_b_c',2006,'CBF','BR')],
     [Evidence(AID,B_URL,B_DIGEST,'historical_archive'),Evidence(DEST_AID,C_URL,C_DIGEST,'historical_archive')],archive_root=docs))
