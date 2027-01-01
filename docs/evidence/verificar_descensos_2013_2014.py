"""Extract factual rows from archived organizer tables and independent sources.
Run from repo root with path to private original captures. Never republishes HTML/PDF
without copy permission. The receipts contain only historical facts, URLs and hashes.
"""
import hashlib
import html
import json
import re
import subprocess
import sys
from pathlib import Path

from verificar_classificacoes_cbf_2015_2017 import Tables
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from igfb_agent.serie_c_descent_2018_acceptance import Rows

HOST='http://www.cbf.com.br:80/competicoes/'
CBF={
 'b2013':('classificacao-b2013-20140810061948.html','20140810061948','b',2013,'','a2fde0c45f4e7f8d0a143792739fb40016de1b88c83d13be20d2657fefb1e109'),
 'b2014':('classificacao-b2014-20141229132221.html','20141229132221','b',2014,'','60629f24c4cd1d05a48f905af331ff8f4de7cea2b379110e52ee00f67c073f3e'),
 'c2014':('classificacao-c2014-20150822040108-fase-975.html','20150822040108','c',2014,'?fase=975','27a9aba5f340cad0e607f5a6ff127fbd5ae7069ec2517d096bb7aa75cda728d2'),
}
D15=('tabela-d2015-20151113083849.html','https://web.archive.org/web/20151113083849id_/'+HOST+'brasileiro-serie-d/tabela/2015','f5e9b43b87ad6c808e4cd7d06b96d3b6fd5b6ec8b527b2d5f00f8515bb2af4ce')
DOCS={
 'b2013':('rec-b2013.pdf','https://conteudo.cbf.com.br/cdn/201308/1871864512.pdf','9f32f83b9830fb3545f439cca6e9d76b6356d72a4b0aa360e6cdf5dd4d3fb4bd',10,4,4,2013),
 'b2014':('rec-b2014.pdf','https://conteudo.cbf.com.br/cdn/201403/1538829508.pdf','9baa598d0974e4de57b1e4528d807210e247e9d85c3c7523d3bbaaf880893ad0',10,4,4,2014),
 'c2014':('rec-c2014-rev.pdf','https://conteudo.cbf.com.br/cdn/201407/20140723114502_0.pdf','d0d548f3d6a71da6cdb17c8801d71b61dcd69bf0524a1228e7d941723a1632a1',15,5,4,2014),
}
SOURCES={
 'uol':('uol-b2014.html','https://www.uol.com.br/esporte/futebol/campeonatos/serie-b/2014/jogos/','3ebad73d451f6e6697d86b293afcf4b5ca95031db688e6d31525dbff11332de2'),
 'bola':('bola-b2014.html','https://www.bolanaarea.com/serie_b_2014.htm','7e98f99d1df9b7323b310ecb610aea56b8acccc248d1cd91cb24b8350609e870'),
 'crac':('fgf-crac.html','https://www.fgf.esp.br/pt/noticias/view.php?q=12739','247ff6a3b31d2199205802404c2445e377a61f8e19c24fb8399405cd81f34f3f'),
 'crac_penalty':('fgf-crac-penalty.html','https://www.fgf.esp.br/pt/noticias/view.php?q=16238','a8f4a800fa60733d72f01ae093681e1c400032fe71ff873f44a243b8bedc3cf1'),
 'duque_de_caxias':('ferj-duque.html','https://www.fferj.com.br/noticias/duque-de-caxias-comemora-sete-anos','c0c7f2af3e3f44283233e6989ec6c6c4d08cf6c5009a7eda6d59729df49bcfcc'),
 'duque_city':('ferj-duque-city.html','https://www.fferj.com.br/clubes/duque-de-caxias-fc','1bf518fb27026e8fe504608756f3d8703ef5a180c9938694469edca0362f384a'),
 'icasa_ge':('ge-icasa-final.html','https://ge.globo.com/futebol/brasileirao-serie-b/noticia/2014/12/stjd-absolve-icasa-e-tabela-da-serie-b-do-brasileirao-nao-sera-modificada.html','73c73339fcadd5f3e838fca021f272b47f216aa7618bd1a5619073121431ab67'),
 'icasa_dn':('dn-icasa-final.html','https://diariodonordeste.verdesmares.com.br/jogada/icasa-e-absolvido-pelo-stjd-em-caso-de-exclusao-da-serie-b-1.1177888','9328e61d29685b19e725992a135244045ef0fb62828422e383300be42020edfa'),
}
D_LABELS={'treze_pb':'Treze - PB','crac':'Crac - GO','sao_caetano':'São Caetano - SP','duque_de_caxias':'Duque de Caxias - RJ'}
def require(condition,message):
 if not condition:raise ValueError(message)
def digest(b): return hashlib.sha256(b).hexdigest()
def check_read(d,filename,expected):
 b=(d/filename).read_bytes();require(digest(b)==expected,'hash mismatch: '+filename);return b
def decode(b):
 try:return b.decode('utf-8')
 except UnicodeDecodeError:return b.decode('latin-1')
def plain(b):return ' '.join(html.unescape(re.sub('<[^>]+>',' ',decode(b))).split())
def parse_cbf(b,key):
 _,_,serie,year,_,_=CBF[key];text=decode(b);p=Tables('standings');p.feed(text)
 require(p.groups==([None] if serie=='b' else ['A','B']),'groups mismatch')
 if serie=='b':
  require(f'Série B</h2>' in text and f'/classificacao/{year}" selected="selected">{year}' in text,'wrong old B header/year')
 else:require(f'Série C {year}' in ''.join(p.title) and 'fase=975' in text,'wrong C year/phase')
 rows=[]
 for g,t in zip(p.groups,p.tables):
  for r in t:
   if not r or not re.fullmatch(r'\d+º',r[0]):continue
   require(len(r)==17,'wrong old column count')
   rows.append({'group':g,'position':int(r[0][:-1]),'club_uf':r[1],'values':list(map(int,r[2:9]))})
 require(len(rows)==20 and len({r['club_uf'] for r in rows})==20,'wrong standings size')
 for g in p.groups:
  q=[r for r in rows if r['group']==g]
  require([r['position'] for r in q]==list(range(1,(21 if g is None else 11))),'wrong positions')
  require(sum(r['values'][5] for r in q)==sum(r['values'][6] for r in q),'goals mismatch')
  for r in q:
   pts,j,w,e,l,gf,ga=r['values'];penalty=6 if key=='b2014' and 'América - MG *'==r['club_uf'] else 3 if key=='c2014' and r['club_uf']=='C.r.a.c. - GO *' else 0
   require(j==w+e+l==(38 if g is None else 18) and pts==3*w+e-penalty,'campaign mismatch '+str(r))
 if key=='c2014':
  require('Processo 055/14' in plain(b) and 'perda de 03 pontos' in plain(b),'CRAC penalty missing')
 return rows
def independent_rows(raw,labels):
 p=Rows();p.feed(decode(raw));p.close();out=[]
 for pos,label in zip(range(17,21),labels):
  r=[r for r in p.rows if len(r)>8 and r[0].strip('º°')==str(pos) and r[1]==label]
  require(len(r)==1,'independent row missing '+label);out.append({'position':pos,'label':label,'values':list(map(int,r[0][2:9]))})
 return out
def generate(d,out):
 official={}
 for k,(filename,stamp,serie,year,query,h) in CBF.items():
  b=check_read(d,filename,h);official[k]={'url':f'https://web.archive.org/web/{stamp}id_/{HOST}brasileiro-serie-{serie}/classificacao/{year}{query}','sha256':h,'rows':parse_cbf(b,k)}
 rules={}
 for k,(filename,url,h,article,page,count,year) in DOCS.items():
  check_read(d,filename,h);s=' '.join(subprocess.check_output(['pdftotext','-f',str(page),'-l',str(page),str(d/filename),'-']).decode().split())
  phrase=f'últimos clubes classificados da Série B de {year} descenderão para a Série C de {year+1}.' if k.startswith('b') else 'dois últimos classificados de cada um dos grupos A e B, ao final da primeira fase, descenderão para o Campeonato Brasileiro da Série D de 2015.'
  require(phrase in s and f'Art. {article}' in s,'rule mismatch')
  rules[k]={'url':url,'sha256':h,'article':article,'page':page,'count':count,'origin_year':year,'destination_year':year+1}
 fn,url,h=D15;raw=check_read(d,fn,h);t=Tables('schedule');t.feed(decode(raw));require('Série D 2015' in ''.join(t.title),'wrong destination')
 games={}
 for cid,label in D_LABELS.items():
  g=[]
  for r in t.tables[0]:
   if len(r)>7 and r[1]=='1a Fase' and label in (r[5],r[7]):
    require(re.fullmatch(r'\d+ x \d+',r[6]),'unplayed D2015');g.append({'number':int(r[0]),'group':r[2],'round':int(r[3]),'home':r[5],'away':r[7],'score':list(map(int,r[6].split(' x ')))})
  require(len(g)==8,'wrong D2015 game count');games[cid]=g
 extra={k:check_read(d,*[v[0],v[2]]) for k,v in SOURCES.items()}
 def src(k):return {'url':SOURCES[k][1],'sha256':SOURCES[k][2]}
 require('Clube Recreativo e Atlético Catalano - CRAC (Catalão)' in plain(extra['crac']),'CRAC identity missing')
 require('perda de 3 pontos' in plain(extra['crac_penalty']) and '17/07/14' in plain(extra['crac_penalty']),'CRAC penalty confirmation missing')
 require('Duque de Caxias Futebol Clube' in plain(extra['duque_de_caxias']) and 'Duque de Caxias / RJ' in plain(extra['duque_city']),'Duque identity missing')
 require('prescrição' in plain(extra['icasa_ge']) and 'pontos conquistados foram mantidos' in plain(extra['icasa_ge']),'Icasa final GE absent')
 require('prescrição' in plain(extra['icasa_dn']) and 'não sofreu alterações' in plain(extra['icasa_dn']),'Icasa final DN absent')
 b2014={'scope':'Normalized football facts, not a copy of the source documents','uol':{**src('uol'),'rows':independent_rows(extra['uol'],['América-RN','Icasa 2','Vila Nova-GO','Portuguesa'])},'bola':{**src('bola'),'rows':independent_rows(extra['bola'],['AMÉRICA (RN)','ICASA (CE)','VILA NOVA (GO)','PORTUGUESA (SP)'])}}
 receipt={'scope':'Facts from 3 original CBF tables and D2015 schedule; no public approval','official':official,'rules':rules,'d2015':{'url':url,'sha256':h,'games':games},
 'crac_sanction':{**src('crac_penalty'),'points':-3,'process':'055/14','initial':'2014-06-03','plenary':'2014-07-17'},
 'icasa_interim_exclusion':{'decision_date':'2014-12-18','final':'prescription; 43 points and placement retained','sources':[src('icasa_ge'),src('icasa_dn')]},
 'identities':{'crac':{**src('crac'),'name':'Clube Recreativo e Atlético Catalano','city':'Catalão','uf':'GO'},'duque_de_caxias':{**src('duque_de_caxias'),'city_source':src('duque_city'),'name':'Duque de Caxias Futebol Clube','city':'Duque de Caxias','uf':'RJ'}}}
 for name,obj in [('descensos-2013-2014-cbf-recibo.json',receipt),('serie-b-2014-fatos-confrontados.bin',b2014)]:
  data=(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode();(out/name).write_bytes(data);print(name,digest(data))
if __name__=='__main__':generate(Path(sys.argv[1]),Path(sys.argv[2]))
