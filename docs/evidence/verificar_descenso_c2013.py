"""Extract the exceptional five descents from the original CBF records."""
import json,re,sys,subprocess
from pathlib import Path
from verificar_descensos_2013_2014 import Tables,check_read,decode,plain,digest,require
SOURCES={
 'origin':('classificacao-c2013-20150822040047-fase-796.html','https://web.archive.org/web/20150822040047id_/http://www.cbf.com.br:80/competicoes/brasileiro-serie-c/classificacao/2013?fase=796','a47ea0ac94b7b5b9c8ed16233e66750e6418e5a0e0399be38029a584d79726d9'),
 'destination':('tabela-d2014-20141027143629.html','https://web.archive.org/web/20141027143629id_/http://www.cbf.com.br:80/competicoes/brasileiro-serie-d/tabela/2014','b36df6a113cbb199db407a5414fbdca889a420a11dca3a520581c7d81c5c06b7'),
 'rec_c2013':('rec-c2013.pdf','https://conteudo.cbf.com.br/cdn/201308/493490645.pdf','4c0f2a029794c797b521a816c5dfe38468d04d2edda6ba1d4fd0ea53564e92b8'),
 'rec_d2014':('rec-d2014.pdf','https://www.srgoool.com.br/downloads.php?id_anexo=1095','7f42eb355e2562968232277d28618048bc2ed115bd4000ec589030cc6da27ae6'),
 'rec_d2014_rev':('c2013-sources/rec-d2014-rev.pdf','https://www.srgoool.com.br/downloads.php?id_anexo=1100','5443e759eb5ebc5a9436c28f861970e11ad00acb8d61480673e95e0b92d20a94'),
 'tjce':('c2013-sources/tjce.html','https://www.tjce.jus.br/noticias/suspensa-decisao-que-determinava-inclusao-do-tiradentes-na-serie-c-do-campeonato-brasileiro/','77efcd73367666e7105644889077461d37dbd2ca805ace2ddf52ebbc230cbe51'),
 'ge':('c2013-sources/ge-ipatinga.html','https://ge.globo.com/mg/grande-minas-vales/noticia/2014/02/cbf-confirma-rebaixamento-do-ipatinga-para-serie-d-do-brasileiro.html','0f34e3dfb3d6691e6f7144c216593433aa038bd2f1339fdfd0834899c8e0edc5'),
 'cbf_2013':('c2013-sources/cbf-2013.html','https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-b/2013/santa-cruz-x-ipatinga/801769?view=alteracoes','f19bf679856684f979daa98b0124bc4f2d78aefaaf5af2f981e75b09d8e7bd1d'),
 'cbf_2014':('c2013-sources/cbf-2014.html','https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-c/2014/globo-x-ipatinga/803317','712ec28bfdbfd14321a2d88736fb4e1e72a4a4275e2219ba7fb058b2be4a6a67'),
 'rio_branco_ac':('c2013-sources/ffac-rio-branco.html','https://ffac.com.br/equipe/rio-branco-fc','8cbdb48849e96a049f6092d1d120c2c74f87ba11b1837956c1725e97c25bff65'),
 'baraunas_rn':('c2013-sources/mossoro.html','https://dom.mossoro.rn.gov.br/dom/ato/13685','00828cbb34b54af6ff782602872d8a48cd6ab7985a745f7207a7875fa6cce96d'),
}
D_LABELS={'brasiliense':'Brasiliense - DF','baraunas_rn':'Baraúnas - RN','rio_branco_ac':'Rio Branco - AC','gremio_barueri':'Grêmio Barueri - SP','ipatinga':'Betim - MG','crac':'Crac - GO'}
ANNEX=(('AC','Rio Branco','Rio Branco Football Club'),('DF','Brasiliense','Brasiliense Futebol Clube'),('MG','Betim','Betim Esporte Clube'),('RN','Baraúnas','Ass. Cultural Esporte Clube Baraúnas'),('SP','Grêmio Barueri','Grêmio Barueri Futebol Ltda'))
def generate(d,out):
 raw={k:check_read(d,v[0],v[2]) for k,v in SOURCES.items()}
 p=Tables('standings');p.feed(decode(raw['origin']));require('Série C 2013' in ''.join(p.title) and p.groups==['A','B'],'origin mismatch')
 standings=[]
 for g,table in zip(p.groups,p.tables):
  rows=[r for r in table if r and re.fullmatch(r'\d+º',r[0])]
  n=11 if g=='A' else 10
  require(len(rows)==n and [r[0] for r in rows]==[f'{i}º' for i in range(1,n+1)],'group size mismatch')
  require(sum(int(r[7]) for r in rows)==sum(int(r[8]) for r in rows),'goals mismatch')
  for r in rows:
   pts,j,w,e,l,gf,ga=map(int,r[2:9]);require(j==2*(n-1)==w+e+l and pts==3*w+e,'campaign mismatch')
   standings.append({'group':g,'position':int(r[0][:-1]),'label':r[1],'values':[pts,j,w,e,l,gf,ga]})
 require(len(standings)==21 and len({r['label'] for r in standings})==21,'incomplete original')
 rec_c=' '.join(subprocess.check_output(['pdftotext','-f','5','-l','5',str(d/SOURCES['rec_c2013'][0]),'-']).decode().split())
 require('Art. 15' in rec_c and 'os dois últimos classificados de cada um dos grupos A e B' in rec_c,'original rule mismatch')
 for k in ('rec_d2014','rec_d2014_rev'):
  txt=' '.join(subprocess.check_output(['pdftotext','-f','1','-l','1',str(d/SOURCES[k][0]),'-']).decode().split())
  require('participação de 21 clubes' in txt and 'rebaixados cinco clubes da Série C para a Série D em 2014' in txt,'exception absent')
 rev=subprocess.check_output(['pdftotext','-layout','-f','10','-l','11',str(d/SOURCES['rec_d2014_rev'][0]),'-']).decode()
 annex=[]
 for uf,label,name in ANNEX:
  line=[l for l in rev.splitlines() if re.search(rf'\b{uf}\s+{re.escape(label)}\s+{re.escape(name)}\s+Série C\s*$',l)]
  require(len(line)==1,'Anexo A mismatch: '+label);annex.append({'uf':uf,'label':label,'name':name,'origin':'Série C'})
 require(len(re.findall(r'^\s*\d+\.\s+[A-Z]{2}\s+.*\bSérie C\s*$',rev,re.M))==5,'unexpected sixth origin')
 require(all(x in plain(raw['tjce']) for x in ('Betim-MG','rebaixamento para a Série D','CRAC-GO','herdasse a vaga','0623894-26.2014.8.06.0000')),'judicial evidence mismatch')
 require('Ipatinga (Betim)' in plain(raw['ge']) and 'formalizou o rebaixamento' in plain(raw['ge']),'independent administrative confirmation mismatch')
 for k,y,s in [('cbf_2013',2013,'C'),('cbf_2014',2014,'D')]:
  v=decode(raw[k]).replace('\\"','"');require(f'"visitante":{{"id":"20266","nome":"Ipatinga"' in v and f'Série {s} | {y}' in plain(raw[k]),'historic registry id mismatch')
 require('restituído ao Betim os seis pontos' in plain(raw['cbf_2013']),'origin naming link missing')
 require('Jogo: 127' in plain(raw['cbf_2014']) and 'Globo 4 X 2' in plain(raw['cbf_2014']),'destination naming link missing')
 p=Tables('schedule');p.feed(decode(raw['destination']));require('Série D</h2>' in decode(raw['destination']) and '/tabela/2014" selected="selected">2014' in decode(raw['destination']),'destination mismatch')
 games={}
 for cid,label in D_LABELS.items():
  g=[]
  for r in p.tables[0]:
   if len(r)>7 and r[1]=='1a Fase' and label in (r[5],r[7]):
    require(re.fullmatch(r'\d+ x \d+',r[6]),'unplayed game')
    g.append({'number':int(r[0]),'group':r[2],'round':int(r[3]),'home':r[5],'away':r[7],'score':list(map(int,r[6].split(' x ')))})
  require(len(g)==(10 if cid=='rio_branco_ac' else 0 if cid=='crac' else 8),'destination count '+cid);games[cid]=g
 require(any(g['number']==127 and g['score']==[4,2] and g['away']=='Betim - MG' and g['home']=='Globo - RN' for g in games['ipatinga']),'same match CBF evidence absent')
 require('Rio Branco Football Club' in plain(raw['rio_branco_ac']) and 'Cidade Rio Branco' in plain(raw['rio_branco_ac']),'Acre identity absent')
 require('Associação Cultural Esporte Clube Baraúnas' in plain(raw['baraunas_rn']) and 'Mossoró-RN' in plain(raw['baraunas_rn']),'RN identity absent')
 result={'scope':'C2013 only: five effective descents, no global rule change','sources':{k:{'url':v[1],'sha256':v[2]} for k,v in SOURCES.items()},
 'origin':standings,'original_rule':{'article':15,'pdf_page':5,'ordinary_descents':4},
 'exception':{'article':2,'paragraph':1,'pdf_page':1,'origin_clubs':21,'effective_descents':5,'destination_clubs':41,'annex_pages':[10,11],'annex':annex,'extra_club':'Rio Branco - AC'},
 'administrative':{'judicial_case':'0623894-26.2014.8.06.0000','relegated':'ipatinga','retained':'crac','not_promoted':'Tiradentes','origin_label':'Ipatinga Futebol Clube - MG','destination_label':'Betim - MG','cbf_registry_id':20266,'source_match_ids':[801769,803317],'destination_match':127},
 'identities':{'baraunas_rn':{'name':'Associação Cultural Esporte Clube Baraúnas','state':'RN','city':'Mossoró'},'rio_branco_ac':{'name':'Rio Branco Football Club','state':'AC','city':'Rio Branco'}},
 'destination':games}
 b=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode();(out/'cbf-descenso-c2013-recibo.bin').write_bytes(b);print(digest(b))
if __name__=='__main__':generate(Path(sys.argv[1]),Path(sys.argv[2]))
