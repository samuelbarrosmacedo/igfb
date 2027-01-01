"""Normalize C2012 source records; original football pages remain private.
Existing 179 CBF fact records are individually anchored to their public URL and
the source response hash. Regenerate them separately with fetch-c2012.py.
No player identities or images are retained.
"""
import json,re,sys
from pathlib import Path
from verificar_descensos_2013_2014 import check_read,decode,plain,digest,require,Rows
SOURCES={
 'origin_rec':('informacoes-c2012-20150521044056.html','https://web.archive.org/web/20150521044056id_/http://www.cbf.com.br:80/competicoes/brasileiro-serie-c/informacoes/2012','1b654673ec82d3e25ef86b00dcc6a658b2c14b0c0f9a5914f7f38315b6768442'),
 'destination_rec':('cbf-d2013-72333092.pdf','https://conteudo.cbf.com.br/cdn/201304/72333092.pdf','207bb08c75fca8d5902f7aafab10d7fb7b2debd7501a7935148870b12bb6aa2e'),
 'federation_rec_link':('fcf-d2013.html','https://fcf.com.br/cbf-divulga-documentos-da-serie-d/','af5c6e5eb9668aaee26c3d50cb879a933611c9c52c9b8f4f0bb84add66feb119'),
 'bola_c2012_b':('bola-c2012-b.html','https://www.bolanaarea.com/serie_c_2012_fase1_gb.htm','dde1b882e9d4b8fc90458c1839d13be75826bd169867e6eef0c0486b947981ae'),
 'bola_d2013_a':('bola-d2013-a.html','https://www.bolanaarea.com/serie_d_2013_fase1-a.htm','277358383c855b3deeba850161ad5e4d0d7ecf7663a71a36c156b823077f0a15'),
 'bola_d2013_b':('bola-d2013-b.html','https://www.bolanaarea.com/serie_d_2013_fase1-b.htm','f431c3bd3d2e3ac7354f61e1eb2021247ffd67bd1d3eb481dd91b4cf85004d55'),
 'guarany_identity':('fcf-guarany-sobral.html','https://www.futebolcearense.com.br/2011/clube.asp?id=70','b76e10f955aec1f85334ef4738109f33853998b8351ec9ab8490a42352039fec'),
 'substitution_match':('c2012-treze-776903.html','https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-a/2012/salgueiro-x-treze/776903?view=documentos','cffe9881142fc01d8a374a3b5fd04d618f8a897d2e1de98ff57ae409f1f40b2a'),
}
ANNEX=[
 {'page':8,'row':7,'uf':'CE','label':'Guarany','name':'Guarany Sporting Club','origin':'Série C'},
 {'page':8,'row':14,'uf':'MG','label':'Tupi','name':'Tupi Football Club','origin':'Série C'},
 {'page':8,'row':21,'uf':'PE','label':'Salgueiro','name':'Salgueiro Atlético Clube','origin':'Série C'},
 {'page':9,'row':37,'uf':'SP','label':'Santo André','name':'Esporte Clube Santo André','origin':'Série C'},
]
GROUPS={'A':['Fortaleza','Águia de Marabá','Guarany','Paysandu','Icasa','Salgueiro','Cuiabá','Santa Cruz','Luverdense','Treze'],
'B':['Brasiliense','Madureira','Vila Nova','Caxias','Tupi','Chapecoense','Duque de Caxias','Oeste','Macaé','Santo André']}
DEST={'guarany_sobral':('bola_d2013_a','3º Guarany de Sobral (CE)'),
 'salgueiro_pe':('bola_d2013_a','2º Salgueiro (PE)'),
 'tupi_mg':('bola_d2013_b','1º Tupi (MG)'),
 'santo_andre':('bola_d2013_b','2º Santo André (SP)')}
def generate(d,out):
 raw={k:check_read(d,v[0],v[2]) for k,v in SOURCES.items()}
 rule=plain(raw['origin_rec'])
 require('Art. 16' in rule and 'portanto quatro clubes descenderão, no total' in rule and 'dois últimos classificados de cada um dos grupos A e B' in rule,'rule mismatch')
 require('Art. 12' in rule and '1º) maior número de vitórias; 2º) maior saldo de gols; 3º) maior número de gols pró' in rule,'tie breaker mismatch')
 require('vinte e um clubes' in rule and 'Grupo A com 11 clubes e o Grupo B com 10 clubes' in rule,'old wording not preserved')
 anchor='ANEXO B - COMPOSIÇÃO DOS GRUPOS DA PRIMEIRA FASE';grp=rule.split(anchor,1)[1].split('Observação:',1)[0];g=grp.split('GRUPO A',1)[1].split('GRUPO B',1)
 for k,t in zip(('A','B'),g):
  require(all(n in t for n in GROUPS[k]) and 'Rio Branco' not in t,'amended annex B mismatch')
 a=rule.split('ANEXO A - RELAÇÃO DOS CLUBES PARTICIPANTES',1)[1].split('Observações:',1)[0]
 require('13. PB - Treze - Treze Futebol Clube' in a and '20. SP - Oeste - Oeste Futebol Clube - Série D' in a and 'Rio Branco' not in a,'20-club annex A not recovered')
 require('72333092.pdf' in decode(raw['federation_rec_link']),'original federation link mismatch')
 # Visual review of PDF pages 8 and 9 checked the aligned table. OCR is a
 # supplementary control (not an assertion that it independently proves alignment).
 o8=(d/'d2013ocr/rec-08.txt').read_text();o9=(d/'d2013ocr/rec-09.txt').read_text()
 require(all(n in o8 for n in ('Guarany Sporting Club','Tupi Football Club','Salgueiro')) and 'Santo André' in o9 and 'Clubes rebaixados no Campeonato Brasileiro 2012' in o9,'OCR evidence mismatch')
 require('Duque de Caxias 2x1 Caxias' in plain(raw['bola_c2012_b']),'match not independently corroborated')
 require('Guarany Sporting Club' in plain(raw['guarany_identity']) and 'Sobral' in plain(raw['guarany_identity']),'identity mismatch')
 original=[json.loads(p.read_bytes()) for p in sorted((d/'replay-c2012').glob('*.json'))]
 require(len(original)==179 and {r['number'] for r in original}==set(range(1,180)),'incomplete replay beyond documented omission')
 extra=json.loads((d/'replay-c2012-extra-776903.json').read_bytes())
 b=decode(raw['substitution_match']).replace('\\"','"');i=b.find('{"id_jogo":"776903"');a,_=json.JSONDecoder().raw_decode(b[i:])
 require(a['campeonato']['nome_categoria']=='Série C' and a['num_jogo']=='181' and a['ano']=='2012' and a['rodada']=='1','replacement match not proven')
 require(extra['sha256']==digest(raw['substitution_match']) and extra['mandante']==[int(a['mandante']['id']),a['mandante']['nome'],int(a['mandante']['gols'])] and extra['visitante']==[int(a['visitante']['id']),a['visitante']['nome'],int(a['visitante']['gols'])],'replacement fields mismatch')
 destination={}
 for cid,(source,label) in DEST.items():
  p=Rows();p.feed(decode(raw[source]));p.close();rows=[r for r in p.rows if r and r[0]==label]
  require(len(rows)==1 and len(rows[0])==9,'destination row mismatch '+cid)
  destination[cid]={'source':source,'row':rows[0],'values':list(map(int,rows[0][1:8]))}
 rec={'scope':'C2012 only; 179 effective CBF games and one independently corroborated noncandidate game',
 'sources':{k:{'url':v[1],'sha256':v[2]} for k,v in SOURCES.items()},
 'origin_rule':{'article':16,'count':4,'per_group':2,'tiebreak_article':12,'tiebreak':['wins','goal_difference','goals_for'],'stale_body_clubs':21,'annex_a_clubs':20,'annex_b_groups':GROUPS},
 'destination_annex':{'date':'2013-04-02','pages':[8,9],'rows':ANNEX,'note_origin':'Série C = clubes rebaixados no Campeonato Brasileiro 2012','visual_review':True},
 'original_match_records':original,
 'replacement':extra,
 'missing_cbf':{'match_id_attempted':769154,'number':180,'round':18,'group':'B','http_status':500,'mandante':[21796,'Duque de Caxias',2],'visitante':[20062,'Caxias',1],'corroboration':'RSSSF + Bola na Área; not CBF result'},
 'destination_secondary':destination,
 'new_identity':{'id':'guarany_sobral','name':'Guarany Sporting Club','state':'CE','city':'Sobral','cbf_id':20412}}
 data=(json.dumps(rec,ensure_ascii=False,indent=2)+'\n').encode();(out/'cbf-descenso-c2012-recibo.bin').write_bytes(data);print(digest(data))
if __name__=='__main__':generate(Path(sys.argv[1]),Path(sys.argv[2]))
