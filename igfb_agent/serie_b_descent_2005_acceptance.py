"""Six B2005 descents at single-round first phase; no modern-format extrapolation."""
from pathlib import Path
from hashlib import sha256
import json
from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .serie_b_2005_archive import (B_DIGEST,C_DIGEST,DESCENTS,ORIGIN_ALIASES,replay_origin,replay_destination,require)

ROOT=Path(__file__).resolve().parents[1]
AID="rsssf-serie-b-2005-original"
DEST_AID="rsssf-serie-c-2006-original"
RECEIPT="descenso-b2005-recibo.json"
RECEIPT_DIGEST="684825c7ef15b9f04a4fb0aa51f37797703965731332be297eb008d1f0c5a4c2"
IDS=frozenset(c[2] for c in DESCENTS)
B_URL="https://www.rsssfbrasil.com/tablesae/br2005l2.htm"
C_URL="https://www.rsssfbrasil.com/tablesae/br2006l3.htm"
ANAPOLINA_URL="https://fgf.esp.br/pt/clubes/view.php?q=226"
BARBARENSE_URL="https://futebolpaulista.com.br/Repositorio/Noticia/30576/30576_0.pdf#page=3"

def reconcile(rec,cat,sources,braw,craw):
 require(rec['scope']=='factual_transition_first_stage_six_descents_not_modern_format'
         and rec['origin_rec_original_recovered'] is False and rec['destination_rec_original_recovered'] is False,
         'Recorte de 2005 não equivale a turno/returno moderno')
 s=rec['sources']
 require(set(s)=={'fgf','rule','press','anapolina','barbarense'},'Fontes incompletas')
 require(s['fgf']['url']=='https://www.fgf.esp.br/pt/noticias/view.php?q=23609'
         and s['fgf']['sha256']=='2190d72e80eec5b9729d88b0296ea4575583f3df9dc57a064fec0c7b799ce52a'
         and set(s['fgf']['confirmed_descents'])==IDS
         and s['rule']['url']=='https://www.uol.com.br/esporte/futebol/campeonatos/brasileiro/2005/serieb/regulamento.jhtm'
         and s['rule']['22_single_round'] is True and s['rule']['six_bottom_first_phase'] is True
         and s['rule']['not_original_rec'] is True
         and s['press']['url']=='https://www1.folha.uol.com.br/folha/esporte/ult92u93294.shtml'
         and set(s['press']['confirmed_descents'])==IDS,'Regra de seis candidatos ou corroboração divergente')
 for cid,key,url in [('anapolina_go_historico','anapolina',ANAPOLINA_URL),('uniao_barbarense','barbarense',BARBARENSE_URL)]:
  v=s[key];c=cat.get(cid,{});sid='identidade-descenso-b2005-'+cid
  require(v['url']==url and sources.get(sid)==url and c.get('identity_source_ids')==[sid]
          and (c.get('official_name'),c.get('city'),c.get('state'),c.get('crest'))==(v['name'],v['city'],v['uf'],None),
          'Identidade histórica nova não conciliada')
 require(s['anapolina']['historical_inactive_association_not_saf'] is True
         and s['anapolina']['saf_separate_url']=='https://www.fgf.esp.br/pt/clubes/view.php?q=323',
         'Anapolina histórica não equivale à SAF')
 o=rec['origin'];d=rec['destination']
 require((o['url'],o['sha256'],o['first_stage_matches'],o['rounds'],o['teams'])==(B_URL,B_DIGEST,231,21,22)
         and o['scoped_aliases']==ORIGIN_ALIASES and o['printed_discrepancies']==[]
         and o['cut']=={'sport_recife_points_wins':[27,8],'vitoria_points_wins':[27,7]}
         and (d['url'],d['sha256'],d['selected_matches'])==(C_URL,C_DIGEST,72)
         and d['scope']=='six first-stage groups only; no C-to-D inference','Formato ou recorte de destino incorreto')
 order,stats,diffs=replay_origin(braw);dest=replay_destination(craw)
 require(o['table']==[{'position':i,'name':n,'campaign':stats[n]} for i,n in enumerate(order,1)]
         and not diffs and d['group_campaigns']=={str(g):v for g,v in dest.items()},'Campanhas não conciliadas')
 actual=[]
 for n,uf,cid,cn,g in DESCENTS:
  require(cid in cat and cat[cid]['state']==uf and cat[cid]['identity_source_ids'] and dest[g][cn][1]==6,
          'Identidade ou presença no destino ausente')
  actual.append({'position':order.index(n)+1,'name':n,'uf':uf,'club_id':cid,'destination_name':cn,
                 'group':g,'destination_campaign':dest[g][cn]})
 require(rec['accepted']==actual and [x['position'] for x in actual]==[17,18,19,20,21,22],
         'Seis descensos exatos obrigatórios')
 return tuple(x['club_id'] for x in actual)

def load_accepted_b_c_2005(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';b=(docs/RECEIPT).read_bytes()
 require(sha256(b).hexdigest()==RECEIPT_DIGEST,'Recibo alterado')
 c=json.loads((root/'config/observatory.json').read_text())
 ids=reconcile(json.loads(b),{x['id']:x for x in c['clubs']},{x['id']:x['url'] for x in c['sources']},
               (docs/f'{AID}.bin').read_bytes(),(docs/f'{DEST_AID}.bin').read_bytes())
 eid='relegation_b_c:2005'
 ds=[Decision(f'serie-b-descenso-2005-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1',
     '2027-01-01T07:52:00Z','Seis descensos da primeira fase reconstituída, 231 partidas, FGF e imprensa, 72 partidas de destino; REC original ausente.') for cid in ids]
 return tuple(materialize_approved(ds,[Edition(eid,'relegation_b_c',2005,'CBF','BR')],
     [Evidence(AID,B_URL,B_DIGEST,'historical_archive'),Evidence(DEST_AID,C_URL,C_DIGEST,'historical_archive')],archive_root=docs))
