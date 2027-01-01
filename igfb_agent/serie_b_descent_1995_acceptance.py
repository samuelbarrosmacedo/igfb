"""One effective sporting descent, B1995; Ponte retained and withdrawals separate."""
from pathlib import Path
from hashlib import sha256
import json
from .decisions import Decision,materialize_approved
from .registry import Edition,Evidence
from .serie_b_1995_archive import B_DIGEST,C_DIGEST,B96_DIGEST,replay_origin,replay_context,require
ROOT=Path(__file__).resolve().parents[1]
AID='rsssf-serie-b-1995-original';DEST_AID='rsssf-serie-c-1996-original';CTX_AID='rsssf-serie-b-1996-original';RECEIPT='descenso-b1995-recibo.json';RECEIPT_DIGEST='56520b027056dbe5c30c620a04f1b8485098896ce7bf19f11ce8260331b23e2b'
IDS=frozenset({'democrata_gv'})
B_URL='https://www.rsssfbrasil.com/tablesae/br1995l2.htm';C_URL='https://www.rsssfbrasil.com/tablesae/br1996l3.htm';CTX_URL='https://www.rsssfbrasil.com/tablesae/br1996l2.htm'
IDENTITY={'url':'https://fmf.com.br/Competicoes/DetalheEquipe.aspx?e=910DF45E1763D42789265F94815F9853','sha256':'e5ac8e7c5ebcdd9c2aed1177d859492abfa17f2c5f65296c5d8cced21ede6359','name':'Esporte Clube Democrata','city':'Governador Valadares','uf':'MG'}
SOURCES={
 'press':{'url':'https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1995/11/DIARIO_DA_MANHA_1995_11_26.pdf#page=15','sha256':'feb67e422f6f6dfd89ec8003e8b93f51d4a0a2f90f361aa975f704b7cacf100e','scope':'Contemporaneous report names both sporting descents'},
 'ponte':{'url':'https://ge.globo.com/sp/campinas-e-regiao/futebol/times/ponte-preta/noticia/2026/10/04/ponte-preta-cai-com-novo-recorde-negativo-na-serie-b-e-pode-ter-pior-campanha-da-historia.ghtml','sha256':'16e4898ff7ef3c1e40ccc6e4fc3e53f51460b14b97323a224fbf4bc432866b20','scope':'Ponte retained in B1996'},
 'museum':{'url':'https://acervo.museudofutebol.org.br/pessoas-e-instituicoes/democrata-de-governador-valadares/','scope':'B1994 and B1995; C2007, not C1996'},
 'conflict':{'url':'https://www.bolanaarea.com/serie_b_1995.htm','scope':'Retrospective denies relegation; ranks both last; contemporaneous reporting and destination evidence take precedence'},
 'joinville':{'url':'https://www.clicrbs.com.br/sites/swf/an_jec40anos/assets/40-historias-gloriosas.pdf#page=63','scope':'Indexed institutional historical account confirms both initially relegated and substitutions; no original REC'},
 'barra':{'url':'https://ge.globo.com/mt/noticia/2013/10/barra-do-garcas-foi-ultimo-time-de-mato-grosso-na-serie-b-em-1995.html','scope':'Barra not sporting relegated; did not compete in B1996 due to debt'}
}
def expected_receipt(b,c,b96):
 stats=replay_origin(b);ctx=replay_context(c,b96)
 return {'scope':'B1995 one effective sporting descent; administrative context only','original_rec_recovered':False,'sources':SOURCES,'identity':IDENTITY,'origin':{'url':B_URL,'sha256':B_DIGEST,'matches':120,'campaigns':stats,'marked':['Democrata (G.Val.)','Ponte Preta']},'destination':{'url':C_URL,'sha256':C_DIGEST},'context_1996':{'url':CTX_URL,'sha256':B96_DIGEST,**ctx},'accepted':[{'club_id':'democrata_gv','origin_group':'B','position':6,'origin_campaign':stats['B']['Democrata (G.Val.)'],'destination_campaign':None}]}
def reconcile(rec,cat,sources,b,c,b96):
 require(rec==expected_receipt(b,c,b96),'Receipt changed')
 j=cat.get('democrata_gv',{});sid='identidade-descenso-b1995-democrata_gv'
 require(j.get('identity_source_ids')==[sid] and sources.get(sid)==IDENTITY['url'] and (j['official_name'],j['city'],j['state'],j['crest'])==(IDENTITY['name'],IDENTITY['city'],IDENTITY['uf'],None),'Identity changed')
 return ('democrata_gv',)
def load_accepted_b_c_1995(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';b=(docs/RECEIPT).read_bytes()
 require(sha256(b).hexdigest()==RECEIPT_DIGEST,'Receipt altered')
 cfg=json.loads((root/'config/observatory.json').read_text())
 ids=reconcile(json.loads(b),{x['id']:x for x in cfg['clubs']},{x['id']:x['url'] for x in cfg['sources']},*((docs/f'{aid}.bin').read_bytes() for aid in (AID,DEST_AID,CTX_AID)))
 eid='relegation_b_c:1995'
 ds=[Decision(f'serie-b-descenso-1995-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1','2027-01-01T10:05:00Z','Democrata-GV: descenso esportivo corroborado pela imprensa contemporânea e destino. Ponte mantida, desistências/exclusão separadas; ausência na C1996 sem causa afirmada.') for cid in ids]
 return tuple(materialize_approved(ds,[Edition(eid,'relegation_b_c',1995,'CBF','BR')],[Evidence(AID,B_URL,B_DIGEST,'historical_archive'),Evidence(DEST_AID,C_URL,C_DIGEST,'historical_archive'),Evidence(CTX_AID,CTX_URL,B96_DIGEST,'historical_archive')],archive_root=docs))
