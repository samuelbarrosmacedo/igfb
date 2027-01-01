"""Documentary acceptance: B1994 two bottom campaigns, C1995 both present."""
from pathlib import Path
from hashlib import sha256
import json
from .decisions import Decision,materialize_approved
from .registry import Edition,Evidence
from .serie_b_1994_archive import B_DIGEST,C_DIGEST,replay_origin,replay_destination,require
ROOT=Path(__file__).resolve().parents[1]
AID='rsssf-serie-b-1994-original';DEST_AID='rsssf-serie-c-1995-original';RECEIPT='descenso-b1994-recibo.json';RECEIPT_DIGEST='acf7804a7b5b70511a28069bf1e0ddca550fa95c95376ffd465c56de424427de'
IDS=frozenset({'fortaleza','tiradentes_df'})
B_URL='https://www.rsssfbrasil.com/tablesae/br1994l2.htm';C_URL='https://www.rsssfbrasil.com/tablesae/br1995l3.htm'
IDENTITY={'url':'https://www.sinj.df.gov.br/sinj/BaixarArquivoDiario.aspx?id_file=57d93ffd-4446-3a19-b5c1-a200dc4e1646#page=55','name':'Grêmio Esportivo Tiradentes','uf':'DF','city':None,'scope':'Official DODF extract indexed; precise seat not asserted. Historic identity only.'}
SOURCES={
 'rule':{'url':'https://www1.folha.uol.com.br/fsp/1994/8/13/caderno_especial/4.html','sha256':'3e1edd85babd9be4da495baad32f4013329d7517c8534851294dbbf03f1050ed','scope':'Contemporary two worst campaigns across groups; tiebreak by wins, goal difference'},
 'retrospective':{'url':'https://www.bolanaarea.com/serie_b_1994.htm','sha256':'68952f5c11f38cbaf7093a7d22919a96c3a6c5259e08c8293b9fe09e4ddb6587','scope':'Confirms two relegated clubs'},
 'df1994':{'url':'https://www.rsssfbrasil.com/tablesae/df1994.htm','scope':'Full historical name and territory; related RSSSF source, not independent confirmation'},
 'history':{'url':'https://historiadofutebol.com/blog/?p=91338','scope':'Historical club and both descent names; seat not conflated with stadium'},
 'historical_name':{'url':'https://www.rsssfbrasil.com/tablesae/br234hist.htm','sha256':'3efab33cd9a1532aada892c7c5f27dd29e649da9ab91591fb5dd5b255f3b12e7','scope':'Later name context; do not equate to Flamengo-RJ or globally merge identities'}
}
def expected_receipt(b,c):
 o=replay_origin(b);d=replay_destination(c)
 return {'scope':'B1994 first phase two effective sporting descents','original_rec_recovered':False,'sources':SOURCES,'identity':IDENTITY,'origin':{'url':B_URL,'sha256':B_DIGEST,**o},'destination':{'url':C_URL,'sha256':C_DIGEST,**d},'accepted':[{'club_id':cid,'origin_group':g,'origin_campaign':o['campaigns'][g][n],'destination_group':h,'destination_campaign':d['campaigns'][h][m]} for cid,g,n,h,m in [('fortaleza','A','Fortaleza','11','Fortaleza'),('tiradentes_df','D','Tiradentes-DF','9','Tiradentes')]]}
def reconcile(rec,cat,sources,b,c):
 require(rec==expected_receipt(b,c),'Receipt changed')
 j=cat.get('tiradentes_df',{});sid='identidade-descenso-b1994-tiradentes_df'
 require(j.get('identity_source_ids')==[sid] and sources.get(sid)==IDENTITY['url'] and (j['official_name'],j['city'],j['state'],j['crest'])==(IDENTITY['name'],IDENTITY['city'],IDENTITY['uf'],None),'Historical identity changed')
 require(cat.get('fortaleza',{}).get('state')=='CE','Fortaleza identity changed')
 return tuple(x['club_id'] for x in rec['accepted'])
def load_accepted_b_c_1994(root=ROOT):
 root=Path(root);docs=root/'docs/evidence';b=(docs/RECEIPT).read_bytes()
 require(sha256(b).hexdigest()==RECEIPT_DIGEST,'Receipt altered')
 cfg=json.loads((root/'config/observatory.json').read_text())
 ids=reconcile(json.loads(b),{x['id']:x for x in cfg['clubs']},{x['id']:x['url'] for x in cfg['sources']},*((docs/f'{aid}.bin').read_bytes() for aid in (AID,DEST_AID)))
 eid='relegation_b_c:1994'
 ds=[Decision(f'serie-b-descenso-1994-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1','2027-01-01T10:32:00Z','Dois últimos da primeira fase, 2 pontos por vitória; regra contemporânea, reconstrução e presença efetiva C1995; REC original não recuperado.') for cid in ids]
 return tuple(materialize_approved(ds,[Edition(eid,'relegation_b_c',1994,'CBF','BR')],[Evidence(AID,B_URL,B_DIGEST,'historical_archive'),Evidence(DEST_AID,C_URL,C_DIGEST,'historical_archive')],archive_root=docs))
