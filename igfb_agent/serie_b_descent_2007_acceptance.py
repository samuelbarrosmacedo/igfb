"""Four factual B2007 descents; no claim of original REC or complete CBF table."""
from pathlib import Path
from hashlib import sha256
import json
from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .serie_b_2007_archive import (B_DIGEST,C_DIGEST,DESCENTS,replay_origin,replay_destination,require)

ROOT=Path(__file__).resolve().parents[1]
AID="rsssf-serie-b-2007-original"
DEST_AID="rsssf-serie-c-2008-original"
RECEIPT="descenso-b2007-recibo.json"
RECEIPT_DIGEST="65ab552aa9ebb4acd3648d438ee504c642050487a8b8cb6c234ed79d6c434710"
IDS=frozenset(c[2] for c in DESCENTS)
B_URL="https://www.rsssfbrasil.com/tablesae/br2007l2.htm"
C_URL="https://www.rsssfbrasil.com/tablesae/br2008l3.htm"

def reconcile(rec,cat,braw,craw):
 require(rec['scope']=='factual_transition_not_original_regulation_or_complete_official_table'
         and rec['origin_rec_original_recovered'] is False and rec['destination_rec_original_recovered'] is False
         and rec['independent_official_match_collection']=='not attempted after previous CBF access denial',
         'Escopo e limitações não preservados')
 s=rec['source_evidence']
 require(set(s)=={'fgf','ituano','fpf_sanction_corroboration','rule','press_final','destination_announcement'},'Fontes incompletas')
 require(s['fgf']['url']=='https://www.fgf.esp.br/pt/noticias/view.php?q=23454'
         and s['fgf']['publisher']=='Federação Goiana de Futebol'
         and s['fgf']['date']=='2021-10-31'
         and set(s['fgf']['confirmed_descents'])==IDS and s['fgf']['last_place']=='ituano'
         and s['fgf']['bytes_sha256']=='28bbcaa86baef10c8a03700f2a60a6eb65f7625dd7b34ad9c3a961881cdb583d',
         'Confirmação institucional FGF diverge')
 require(s['ituano']['url']=='https://ituanofc.com/noticias/comunicado' and s['ituano']['confirmed_transition']==2007
         and s['ituano']['bytes_sha256']=='6a18f9570ce3997a1f3524ab5a37bfa8fb8ac6b8c145ab120b585a1fb44a3938',
         'Identidade histórica de Ituano não confirmada')
 require(s['fpf_sanction_corroboration']['url']=='https://www.futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=13467'
         and s['fpf_sanction_corroboration']['marilia_points_penalty']==6
         and s['rule']['url']=='https://www.futeboldegoyaz.com.br/campeonatos/94/edicao?aba=rg'
         and s['rule']['four_bottom'] is True and s['rule']['first_three_tiebreakers']==['wins','goal_difference','goals_for'],
         'Sanção ou regra transcrita divergente')
 require(s['press_final']['url']=='https://www.dgabc.com.br/Noticia/150781/confira-um-raio-x-da-ultima-rodada-e-a-classificacao-final-da-serie-b'
         and set(s['press_final']['confirmed_descents'])==IDS, 'Quatro descensos não corroborados pela imprensa')
 news=s['destination_announcement']
 require(news['url']=='https://imirante.com/esporte/sao-luis/2008/05/07/cbf-divulga-regulamento-e-tabela-da-serie-c'
         and news['bytes_sha256']=='9897489118f3e9ab6a25c2fef3abab8db5db549d77640c98f57dfbae15f6767f'
         and news['preliminary_not_final'] is True and news['not_counted_as_independent_of_other_cbf_news_copies'] is True
         and news['groups']=={str(g):cid for _,_,cid,_,g in DESCENTS}, 'Anúncio preliminar de destino divergente')
 origin=rec['origin'];dest=rec['destination']
 require((origin['url'],origin['sha256'],origin['matches'],origin['rounds'])==(B_URL,B_DIGEST,380,38)
         and origin['sanction']=={'club':'Marília','in_field_points':59,'penalty':6,'official_points_reported':53}
         and (dest['url'],dest['sha256'],dest['selected_matches'])==(C_URL,C_DIGEST,48)
         and dest['scope']=='four relevant first-stage groups only; 2008 format differs from 2009, no C-to-D result inferred',
         'Cobertura ou sanção divergente')
 order,stats,diffs=replay_origin(braw)
 d=replay_destination(craw)
 require(origin['table']==[{'position':i,'name':n,'campaign':stats[n]} for i,n in enumerate(order,1)]
         and origin['printed_discrepancy']==[{'club':n,'printed':v,'reconstructed':st} for n,v,st in diffs]
         and dest['groups']=={str(g):v for g,v in d.items()},'Reconstrução não concilia com recibo')
 actual=[]
 for n,uf,cid,cn,g in DESCENTS:
  require(cid in cat and cat[cid]['state']==uf and cat[cid].get('identity_source_ids')
          and d[g][cn][1]==6,'Identidade ou participação de destino ausente')
  if cid=='ituano':
   require('cbf-ituano-consulta' in cat[cid]['identity_source_ids'],
           'Falta vínculo existente de Ituano corroborado pelo próprio clube')
  actual.append({'position':order.index(n)+1,'name':n,'uf':uf,'club_id':cid,
                 'destination_name':cn,'group':g,'destination_campaign':d[g][cn]})
 require(rec['accepted']==actual and [x['position'] for x in actual]==[17,18,19,20],
         'Conjunto efetivamente rebaixado diverge')
 return tuple(x['club_id'] for x in actual)

def load_accepted_b_c_2007(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';b=(docs/RECEIPT).read_bytes()
 require(sha256(b).hexdigest()==RECEIPT_DIGEST,'Recibo alterado')
 cat={c['id']:c for c in json.loads((root/'config/observatory.json').read_text())['clubs']}
 ids=reconcile(json.loads(b),cat,(docs/f'{AID}.bin').read_bytes(),(docs/f'{DEST_AID}.bin').read_bytes())
 eid='relegation_b_c:2007'
 ds=[Decision(f'serie-b-descenso-2007-{cid}-v1',eid,cid,'relegated',AID,
      'igfb:validacao-documental-v1','2027-01-01T07:42:00Z',
      'Descenso factual confirmado em 380 jogos RSSSF reconstruídos, Federação Goiana, imprensa contemporânea e 48 partidas dos grupos de destino; regra transcrita, sem REC oficial original.') for cid in ids]
 return tuple(materialize_approved(ds,[Edition(eid,'relegation_b_c',2007,'CBF','BR')],
     [Evidence(AID,B_URL,B_DIGEST,'historical_archive'),Evidence(DEST_AID,C_URL,C_DIGEST,'historical_archive')],archive_root=docs))
