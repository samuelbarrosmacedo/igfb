"""Extract factual receipt from FGF classification, FCF REC and archived CBF destination."""
from pathlib import Path
from hashlib import sha256
from html.parser import HTMLParser
import json,re,sys
class Text(HTMLParser):
 def __init__(self): super().__init__();self.data=[]
 def handle_data(self,d):self.data.append(d)
 def handle_starttag(self,t,a):
  if t=='br':self.data.append('\n')
def text(b):
 p=Text();p.feed(b.decode('utf-8','replace'));return ' '.join(' '.join(p.data).split())
def source(p,u):return {'url':u,'sha256':sha256(p.read_bytes()).hexdigest()}
def extract(fgf,rec,cbf,bola):
 t=text(fgf.read_bytes())
 span=t.split('Col. Times PG J V E D GP GC SG',1)[1].split('Obs. :',1)[0]
 pattern=r'(\d+)º\s+(.+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+([+-]?\d+)(?=\s+\d+º|\s*$)'
 rows=[]
 for m in re.finditer(pattern,span):
  pos,label,*v=m.groups();v=list(map(int,v))
  rows.append({'position':int(pos),'label':label.split(' (')[0],'values':v[:7],'relegated':'Rebaixado' in label})
 assert len(rows)==20
 assert 'O Salgueiro perdeu 3 pontos no STJD em 31/10' in t
 s=text(cbf.read_bytes());a=s.split('ANEXO A - RELAÇÃO DOS CLUBES PARTICIPANTES',1)[-1].split('Observações:',1)[0]
 # format uses dashes, not HTML table.
 entries=re.findall(r'(\d+)\. ([A-Z]{2}) - ([^-]+?) -\s*([^-]+?)\s*-\s*Série B',a)
 assert len(entries)==4,entries
 raw=bola.read_bytes().decode('latin1');p=Text();p.feed(raw);bt=' '.join(' '.join(p.data).split())
 secondary=[]
 for pos,label,uf in [(17,'Icasa','CE'),(18,'Vila Nova','GO'),(19,'Salgueiro','PE'),(20,'Duque de Caxias','RJ')]:
  m=re.search(rf'{pos}º\s*{re.escape(label)}\s*\({uf}\)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+([+-]?\d+)',bt)
  assert m,label
  secondary.append({'position':pos,'label':label,'values':list(map(int,m.groups()))[:7]})
 return {'scope':'B2011 -> C2012; documentary internal only','sources':{
 'fgf':source(fgf,'https://www.fgf.esp.br/pt/noticias/view.php?q=12160'),
 'rec_b2011':source(rec,'https://www.futebolcearense.com.br/2010/downloads/arquivos/arquivo_975.pdf'),
 'rec_c2012':source(cbf,'https://web.archive.org/web/20150521044056id_/http://www.cbf.com.br:80/competicoes/brasileiro-serie-c/informacoes/2012'),
 'bola_b2011':source(bola,'https://www.bolanaarea.com/serie_b_2011.htm')},
 'rule':{'article':10,'physical_page':4,'descents':4,'origin_year':2011,'destination_year':2012},
 'official_federation_classification':rows,'sanction':{'label':'Salgueiro','points':-3,'date':'2011-10-31','round':29,'authority':'STJD'},
 'secondary_unadjusted':secondary,'destination_annex':[{'row':int(n),'uf':uf,'label':l.strip(),'name':name.strip(),'origin':'Série B'} for n,uf,l,name in entries]}
if __name__=='__main__':
 a=list(map(Path,sys.argv[1:]));r=extract(*a[:-1]);a[-1].write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
