"""Verify B2012 archived organizer standings and inline REC, destination annex."""
import json,re,sys,subprocess
from pathlib import Path
from verificar_descensos_2013_2014 import Tables,check_read,decode,plain,digest,require
SOURCES={
 'origin':('classificacao-b2012-20140810064523.html','https://web.archive.org/web/20140810064523id_/http://www.cbf.com.br:80/competicoes/brasileiro-serie-b/classificacao/2012','1292f65a61341cb44e1a2eca346e014b88378a2a31935c29fbd40c1c15c55f31'),
 'rec_b2012':('informacoes-b2012-20160320110136.html','https://web.archive.org/web/20160320110136id_/http://www.cbf.com.br:80/competicoes/brasileiro-serie-b/informacoes/2012','3b59d07af04dbfd66393088c3519bcbec0f851e118e130ec1f16c66a96efe445'),
 'rec_c2013':('rec-c2013.pdf','https://conteudo.cbf.com.br/cdn/201308/493490645.pdf','4c0f2a029794c797b521a816c5dfe38468d04d2edda6ba1d4fd0ea53564e92b8'),
 'ipatinga':('cbf-b2012-ipatinga.html','https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-b/2012/gremio-barueri-x-ipatinga/766113','f55f4e0e9fd66137f45b49e489c84eb7a59656f6b8a21c2519e2b2f0d46c6f72'),
 'crb':('crb-cbf.html','https://www.cbf.com.br/futebol-brasileiro/noticias/detalhes/competicoes-campeonato-brasileiro-serie-b/crb-celebra-112-anos-de-fundacao','17e2f0da0f4616e5f5699a4a3407b25804d39e27d92ce75d7d18dbe0970eaeee'),
}
ANNEX=(('Betim','MG','Betim Esporte Clube'),('CRB','AL','Clube de Regatas Brasil'),('Grêmio Barueri','SP','Grêmio Barueri Futebol LTDA'),('Guarani','SP','Guarani Futebol Clube'))
def generate(d,out):
 raw={k:check_read(d,v[0],v[2]) for k,v in SOURCES.items()}
 p=Tables('standings');s=decode(raw['origin']);p.feed(s)
 require('Série B</h2>' in s and '/classificacao/2012" selected="selected">2012' in s and p.groups==[None],'wrong origin header')
 rows=[r for r in p.tables[0] if r and re.fullmatch(r'\d+º',r[0])]
 require(len(rows)==20 and [x[0] for x in rows]==[f'{i}º' for i in range(1,21)],'origin table incomplete')
 require(sum(int(r[7]) for r in rows)==sum(int(r[8]) for r in rows),'goals mismatch')
 result=[]
 for r in rows:
  pts,j,w,e,l,gf,ga=map(int,r[2:9]);require(j==w+e+l==38 and pts==3*w+e,'campaign mismatch')
  result.append({'position':int(r[0][:-1]),'label':r[1],'values':[pts,j,w,e,l,gf,ga]})
 rule=plain(raw['rec_b2012']);require('Art. 10º' in rule and 'quatro últimos clubes classificados da Série B de 2012 descenderão para a Série C de 2013' in rule and 'Série B 2012' in rule,'inline REC mismatch')
 annex_raw=subprocess.check_output(['pdftotext','-layout','-f','8','-l','8',str(d/SOURCES['rec_c2013'][0]),'-']).decode()
 annex=[]
 for label,uf,name in ANNEX:
  matches=[l for l in annex_raw.splitlines() if re.search(rf'\s{re.escape(label)}\s+{uf}\s+{re.escape(name)}\s+Série B\s*$',l)]
  require(len(matches)==1,'annex mismatch '+label);annex.append({'label':label,'uf':uf,'name':name,'origin':'Série B'})
 require(len(re.findall(r'^\s*\d+\.\s+.*Série B\s*$',annex_raw,re.M))==4,'extra origin')
 require(all(x in plain(raw['ipatinga']) for x in ('Série B | 2012','Jogo: 282','Grêmio Barueri 2 X 0')) and '"visitante":{"id":"20266","nome":"Ipatinga"' in decode(raw['ipatinga']).replace('\\"','"'),'registry ID mismatch')
 require('Clube de Regatas Brasil' in plain(raw['crb']) and 'Maceió, em Alagoas' in plain(raw['crb']),'CRB identity mismatch')
 rec={'scope':'Four B2012 descents; origin standings, contemporary rule and destination annex','sources':{k:{'url':v[1],'sha256':v[2]} for k,v in SOURCES.items()},'origin':result,
 'rule':{'article':10,'inline':True,'descents':4,'origin_year':2012,'destination_year':2013},
 'destination_annex':{'pdf_page':8,'clubs':annex},
 'ipatinga_scope':{'origin_label':'Betim - MG','cbf_registry_id':20266,'cbf_match':766113,'number':282,'home':'Grêmio Barueri','away':'Ipatinga','score':[2,0]},
 'crb_identity':{'name':'Clube de Regatas Brasil','state':'AL','city':'Maceió'}}
 data=(json.dumps(rec,indent=2,ensure_ascii=False)+'\n').encode();(out/'descenso-b2012-recibo.json').write_bytes(data);print(digest(data))
if __name__=='__main__':generate(Path(sys.argv[1]),Path(sys.argv[2]))
