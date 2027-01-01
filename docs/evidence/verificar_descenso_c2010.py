"""Build factual receipt from recovered documents and CBF source fixtures."""
from pathlib import Path
from hashlib import sha256
from html.parser import HTMLParser
import json,re,subprocess
class Text(HTMLParser):
 def __init__(self):super().__init__();self.data=[]
 def handle_data(self,d):self.data.append(d)
def text(p,enc='utf-8'):
 t=Text();t.feed(Path(p).read_bytes().decode(enc,'replace'));return ' '.join(' '.join(t.data).split())
def source(p,u):return {'url':u,'sha256':sha256(Path(p).read_bytes()).hexdigest()}
sources={
 'origin_rec':source('rec-c2010.pdf','https://www.campeoesdofutebol.com.br/wp-content/uploads/2026/07/regulamento_seriec2010-1.pdf'),
 'destination_rec':source('rec-d2011.pdf','https://www.campeoesdofutebol.com.br/wp-content/uploads/2026/06/regulamento_seried_2011.pdf'),
 'bola_origin':source('bola-c2010.html','https://www.bolanaarea.com/serie_c_2010.htm'),
 'bola_d_a':source('bola-d2011-g1-g4.html','https://www.bolanaarea.com/serie_d_2011_fase1-a.htm'),
 'bola_d_b':source('bola-d2011-g5-g8.html','https://www.bolanaarea.com/serie_d_2011_fase1-b.htm'),
 'alecrim_identity':source('cbf-alecrim-2010.html','https://www.cbf.com.br/futebol-brasileiro/jogos/undefined/partida/768799'),
 'sao_raimundo_identity':source('fpf-saoraimundo-detail.html','https://www.fpfpara.com.br/filiado/10'),
 'boa_history':source('boa-historia.html','https://boaesporte.com.br/institucional-boa/'),
 'cbf_statement_via_ge':source('ge-anapolina-2011.html','https://ge.globo.com/futebol/brasileirao-serie-d/noticia/2011/10/cbf-oficializa-cancelamento-de-anapolina-go-x-tocantinopolis-.html')
}
assert 'Machadão - Natal - RN' in Path('cbf-alecrim-2010.html').read_text() and 'Alecrim' in Path('cbf-alecrim-2010.html').read_text()
assert 'São Raimundo Esporte Clube' in text('fpf-saoraimundo-detail.html') and 'Santarém' in text('fpf-saoraimundo-detail.html')
assert 'o Ituiutaba passa a jogar sob o nome de' in text('boa-historia.html')
assert '803/2011' in text('ge-anapolina-2011.html')
t=subprocess.check_output(['pdftotext','-f','6','-l','7','-layout','rec-c2010.pdf','-'],text=True)
assert 'Art. 13' in t and 'Art. 16' in t and 'Série D de 2011 os últimos classificados' in t
o=[json.loads(p.read_text()) for p in sorted(Path('replay-c2010').glob('*.json'))];d=[json.loads(p.read_text()) for p in sorted(Path('replay-d2011').glob('[0-9]*.json'))];replacement=json.loads(Path('replay-d2011/replacement.json').read_text())
assert len(o)==80 and len(d)==81 and replacement['number']==177
data={'scope':'C2010 -> D2011 documentary internal only','sources':sources,
 'origin_rule':{'article':16,'page':7,'revision':1,'date':'2010-05-21','groups':'ABCD','per_group':1,'tiebreak_article':13,'tiebreak_page':6,'criteria':['wins','goal_difference','goals_for'],'visual_review':True},
 'destination_annex':{'pages':[12,13,14],'visual_review':True,'origin':'Série C/2010','rows':[[12,10,'DF','Sociedade Esportiva do Gama'],[13,20,'PA','São Raimundo Esporte Clube'],[13,30,'RN','Alecrim Futebol Clube'],[14,34,'RS','Esporte Clube Juventude']]},
 'origin_matches':o,'destination_collected_records':d,'destination_replacement':replacement,
 'destination_group_corrections':{'excluded_a6_number':100,'number_160_group':'A5','number_140_group':'A8','annulled_number':99,'replacement_number':177,'replacement_official_stage_label':'Quartas de Final','effective_round':10,'effective_group':'A5','stjd_oficio':'803/2011','replacement_reason':'STJD cancellation and replay, confirmed by CBF match record and independent archives'},
 'origin_table_discrepancy':{'group':'B','club_id':20032,'cbf_goals_for':8,'rsssf_printed_goals_for':9,'bola_goals_for':8,'all_match_scores_agree':True,'affects_descent':False},
 'scoped_name':{'id':20803,'source_current_label':'Boa','historical_label':'Ituiutaba','competition':'C2010','no_global_alias':True},
 'identity':{'alecrim':{'name':'Alecrim Futebol Clube','state':'RN','city':'Natal','cbf_id':20125},'sao_raimundo_pa':{'name':'São Raimundo Esporte Clube','state':'PA','city':'Santarém','cbf_id':21732}},
 'secondary_origin':{},'secondary_destination':{}}
for n,uf,cid,op,dp,df in [('São Raimundo','PA','sao_raimundo_pa',20,4,'bola-d2011-g1-g4.html'),('Alecrim','RN','alecrim',17,4,'bola-d2011-g1-g4.html'),('Gama','DF','gama_df',19,4,'bola-d2011-g5-g8.html'),('Juventude','RS','juventude',18,1,'bola-d2011-g5-g8.html')]:
 for k,f,p in [('secondary_origin','bola-c2010.html',op),('secondary_destination',df,dp)]:
  m=re.search(rf'{p}\s*º\s*{re.escape(n)}\s*\({uf}\)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+([+-]?\d+)',text(f,'latin1'))
  assert m,(k,n)
  data[k][cid]=[p,*list(map(int,m.groups()))[:7]]
# Independently document CRB and the replacement's two team rows.
for n,uf,cid,p,f in [('CRB','AL','CRB',11,'bola-c2010.html'),('Anapolina','GO','Anapolina',2,'bola-d2011-g5-g8.html'),('Tocantinópolis','TO','Tocantinópolis',5,'bola-d2011-g5-g8.html')]:
 m=re.search(rf'{p}\s*º\s*{re.escape(n)}\s*\({uf}\)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+([+-]?\d+)',text(f,'latin1'))
 assert m,n
 data.setdefault('supplemental_secondary',{})[cid]=[p,*list(map(int,m.groups()))[:7]]
Path('cbf-descenso-c2010-recibo.bin').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print(sha256(Path('cbf-descenso-c2010-recibo.bin').read_bytes()).hexdigest())
