"""Recreate factual B2010 receipt from FGF and independent table; REC pages visually audited."""
from pathlib import Path
from hashlib import sha256
from html.parser import HTMLParser
import json,re,sys
class Text(HTMLParser):
 def __init__(self):super().__init__();self.data=[]
 def handle_data(self,d):self.data.append(d)
def text(p,enc):t=Text();t.feed(p.read_bytes().decode(enc,'replace'));return ' '.join(' '.join(t.data).split())
def source(p,u):return {'url':u,'sha256':sha256(p.read_bytes()).hexdigest()}
def extract(fgf,rec,dest,bola):
 t=text(fgf,'utf-8').split('Col. Times PG J V E D GP GC SG',1)[1].split('380 jogos realizados',1)[0];rows=[]
 for m in re.finditer(r'(\d+)º\s+(.+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+([+-]?\d+)(?=\s+\d+º|\s*$)',t):
  pos,label,*v=m.groups();label=re.sub(r'\s*\((?:Campeão[^)]*|Vice-Campeão|Acesso à Série A/2011|Rebaixado à Série C/2011)\)','',label).strip()
  rows.append({'position':int(pos),'label':label,'values':list(map(int,v))[:7]})
 assert len(rows)==20
 bt=text(bola,'latin1');secondary=[]
 for pos,name,uf in [(17,'Brasiliense','DF'),(18,'Santo André','SP'),(19,'Ipatinga','MG'),(20,'América','RN')]:
  m=re.search(rf'{pos}\s*º\s*{re.escape(name)}\s*\({uf}\)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+([+-]?\d+)',bt)
  assert m,name
  secondary.append({'position':pos,'label':name,'uf':uf,'values':list(map(int,m.groups()))[:7]})
 return {'scope':'B2010 -> C2011 documentary internal only','sources':{'fgf':source(fgf,'https://www.fgf.esp.br/pt/noticias/view.php?q=11102'),'rec_b2010':source(rec,'https://www.campeoesdofutebol.com.br/wp-content/uploads/2026/06/regulamento_serieb2010.pdf'),'rec_c2011':source(dest,'https://futebolcearense.com.br/2010/downloads/arquivos/arquivo_1074.pdf'),'bola_b2010':source(bola,'https://www.bolanaarea.com/serie_b_2010.htm')},'rule':{'article':12,'physical_page':4,'descents':4,'origin_year':2010,'destination_year':2011,'visual_review':True},'official_federation_classification':rows,'secondary':secondary,'destination_rec':{'article':2,'pages':[1,2],'visual_review':True,'origin':'Série B/2010','rows':[[2,'RN','América','América Futebol Clube'],[5,'DF','Brasiliense','Brasiliense Futebol Clube'],[12,'MG','Ipatinga','Ipatinga Futebol Clube'],[20,'SP','Santo André','Esporte Clube Santo André']]}}
if __name__=='__main__':
 a=list(map(Path,sys.argv[1:]));a[-1].write_text(json.dumps(extract(*a[:-1]),ensure_ascii=False,indent=2)+'\n')
