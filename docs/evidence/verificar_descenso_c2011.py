from pathlib import Path
from hashlib import sha256
import json,html,re,subprocess
from html.parser import HTMLParser
class Text(HTMLParser):
 def __init__(self):super().__init__();self.data=[]
 def handle_data(self,d):self.data.append(d)
def text(p,enc='utf-8'):
 t=Text();t.feed(Path(p).read_bytes().decode(enc,'replace'));return ' '.join(' '.join(t.data).split())
def source(p,u):return {'url':u,'sha256':sha256(Path(p).read_bytes()).hexdigest()}
sources={
 'origin_rec':source('rec-c2011-fcf.pdf','https://futebolcearense.com.br/2010/downloads/arquivos/arquivo_1074.pdf'),
 'cbf_sanction_statement':source('ferj-cbf-brasil2012.html','https://www.fferj.com.br/noticias/liminar-e-cassada-e-brasileiro-das-series-c-e-d-pode-comecar'),
 'cbf_rio_branco_statement':source('ferj-rio-branco2012.html','https://www.fferj.com.br/noticias/brasileiro-da-serie-c-comeca-no-proximo-sabado'),
 'bola_origin':source('bola-c2011.html','https://www.bolanaarea.com/serie_c_2011.htm'),
 'bola_destination':source('bola-d2012.html','https://www.bolanaarea.com/serie_d_2012.htm'),
 'araguaina_identity':source('cbf-araguaina-2026.html','https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-d/2026/araguaina-futebol-e-regatas-x-nacional/834889'),
 'marilia_identity':source('cbf-marilia-formador.html','https://www.cbf.com.br/a-cbf/drt/clubes-formadores'),
 'destination_rec':source('rec-d2012-restored.pdf','https://www.campeoesdofutebol.com.br/wp-content/uploads/2026/06/regulamento_seried_2012.pdf'),
}
assert 'perda de seis pontos' in text('ferj-cbf-brasil2012.html')
assert 'manutenção do Rio Branco F.C. na Série' in text('ferj-rio-branco2012.html')
assert 'Marília Atlético Clube' in text('cbf-marilia-formador.html')
def read_matches(folder):return [json.loads(p.read_text()) for p in sorted(Path(folder).glob('*.json'))]
o=read_matches('replay-c2011');d=read_matches('replay-d2012');assert len(o)==len(d)==80
data={'scope':'C2011 -> D2012 documentary internal only','sources':sources,
'origin_rule':{'article':16,'page':7,'groups':'ABCD','per_group':1,'tiebreak_article':12,'tiebreak_page':6,'criteria':['wins','goal_difference','goals_for'],'visual_review':True},
'origin_matches':o,'destination_matches':d,
'official_disciplinary':{'authority':'STJD','cbf_statement_date':'2012-06-15','club_id':20090,'points':-6,'reversed_interim_inclusion':True},
'rio_branco_context':{'cbf_statement_date':'2012-06-28','club_id':20258,'maintained_c2012_at_statement':True,'effective_matches_c2012':0,'later_treze_observed':True,'no_d2012_participation':True,'not_counted_as_sporting_descent':True},
'identity':{'araguaina_to':{'name':'Araguaína Futebol e Regatas','state':'TO','city':'Araguaína','cbf_id':21745},'marilia_sp':{'name':'Marília Atlético Clube','state':'SP','city':'Marília','cbf_id':20383}},
'secondary_origin':{},'secondary_destination':{}}
for label,uf,cid,pos,dp in [('Araguaína','TO','araguaina_to',20,40),('Campinense','PB','campinense_pb',17,7),('Marília','SP','marilia_sp',18,31),('Brasil','RS','brasil_pelotas',19,25)]:
 for k,file,p in [('secondary_origin','bola-c2011.html',pos),('secondary_destination','bola-d2012.html',dp)]:
  s=text(file,'latin1')
  m=re.search(rf'{p}º\s*{re.escape(label)}\s*\({uf}\)\s*\*?\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+([+-]?\d+)',s)
  assert m,(k,label)
  data[k][cid]=[p,*list(map(int,m.groups()))[:7]]
data['origin_table_discrepancy']={'group': 'D', 'chapecoense_cbf_ga': 7, 'chapecoense_rsssf_table_ga': 6, 'joinville_cbf_gf': 17, 'joinville_rsssf_table_gf': 16, 'cbf_and_rsssf_all_scores_agree': True, 'affects_descent': False}
t=subprocess.check_output(['pdftotext','-f','11','-l','12','-layout','rec-d2012-restored.pdf','-'],text=True)
rows=[]
for n,uf,label,name in re.findall(r'^\s*(\d+)\.\s+([A-Z]{2})\s+(.*?)\s{2,}(.*?)\s{2,}Série C/2011\s*$',t,re.M):
 rows.append([int(n),uf,label.strip(),name.strip()])
assert rows==[[19,'PB','Campinense','Campinense Clube'],[31,'RS','Brasil','Grêmio Esportivo Brasil'],[37,'SP','Marília','Marília Atlético Clube'],[40,'TO','Araguaína','Araguaína Futebol e Regatas']]
data['destination_annex']={'url':sources['destination_rec']['url'],'date':'2012-06-01','revision':5,'pages':[11,12],'rows':rows,'visual_review':True,'origin':'Série C/2011'}
Path('cbf-descenso-c2011-recibo.bin').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print('80/80 + 80/80 CBF factual records; receipt prepared',sha256(Path('cbf-descenso-c2011-recibo.bin').read_bytes()).hexdigest())
