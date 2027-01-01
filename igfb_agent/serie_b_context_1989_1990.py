"""B1989 and C1990 documentary context: replay, not automatic relegation inference."""
import re,json,unicodedata
from hashlib import sha256
from pathlib import Path
from itertools import permutations,combinations
from .serie_b_2005_archive import original,tally,require
from .serie_b_context_1990_1991 import build_context as build_1990
ROOT=Path(__file__).resolve().parents[1]
B_DIGEST='cba1dc161f52e2d94ae9d6b1ca9667b44b8a1ed287fb8b683e49c6d5114e51b7'
C_DIGEST='06a91e699a30493df5373b69daf7a152fab8f009241f27239130e88f3a6b8593'

def identity_matches(raw_b,raw_c):
 def groups(raw,sha):
  s=original(raw,sha)
  p=s.split('First Phase',1)[1].split('Second Phase',1)[0].split('Quarterfinals',1)[0]
  parts=re.split(r'(?m)^\s*Group ([A-Z])\s*$',p);out={}
  for i in range(1,len(parts),2):
   grp=parts[i];p=parts[i+1].split('Participants',1)[1].split('[',1)[0]
   out[grp]=[re.sub(r'\s+',' ',l.strip()).removesuffix(' *') for l in p.splitlines() if re.search(r'\([^)]+-[A-Z]{2}\)\s*\*?\s*$',l.strip())]
  return out
 a=groups(raw_b,B_DIGEST)
 c=groups(raw_c,C_DIGEST)
 def norm(n):return ''.join(x for x in unicodedata.normalize('NFD',n.lower().replace(' - csa','')) if not unicodedata.combining(x) and x.isalnum())
 orig={norm(n):(g,n) for g,v in a.items() for n in v}
 require(len(orig)==96 and len(a)==16 and all(len(v)==6 for v in a.values()),'Origem identidades divergente')
 require(len(c)==6 and all(len(v)==5 for v in c.values()),'Destino identidades divergente')
 matched=[];unmatched=[]
 for g,v in c.items():
  for x in v:
   row={'c1990_group':g,'c1990_name':x}
   if norm(x) in orig:
    o,n=orig[norm(x)];row.update(b1989_group=o,b1989_name=n);matched.append(row)
   else:unmatched.append(row)
 require(len(matched)==23 and len(unmatched)==7,'Vínculos exatos divergentes')
 return {'matched':matched,'unmatched':unmatched}

def replay_b89(raw_b,raw_c,r90):
 s=original(raw_b,B_DIGEST)
 p=s.split('First Phase',1)[1].split('Second Phase',1)[0]
 parts=re.split(r'(?m)^\s*Group ([A-Z])\s*$',p)
 aliases={"A":{"Nacional":"Nacional-AM","Rio Branco":"Rio Branco-AC"},"B":{"Atlético":"Atlético-GO"},"D":{"Flamengo":"Flamengo-PI"},"E":{"América":"América-RN","Botafogo":"Botafogo-PB","Nacional":"Nacional/P-PB"},"F":{"América":"América-PE","Santa Cruz":"Santa Cruz-PE"},"G":{"Fluminense":"Fluminense-BA"},"H":{"Rio Branco":"Rio Branco-ES"},"I":{"América":"América-SP","Botafogo":"Botafogo-SP"},"J":{"Esportivo":"Esportivo-MG"},"L":{"América":"América-RJ","Democrata":"Democrata/SL"},"M":{"América":"América-MG","Rio Branco":"Rio Branco-MG","XV de Novembro":"XV de Novembro/Pir"},"N":{"Operário":"Operário-MS"},"O":{"Esportivo":"Esportivo-RS"},"P":{"Operário":"Operário-PR"},"Q":{"Santa Cruz":"Santa Cruz-RS"}}
 groups={};all_diff=[]
 for i in range(1,len(parts),2):
  grp=parts[i];body,table=parts[i+1].split('Table',1);rows=[]
  for l in table.splitlines():
   m=re.fullmatch(r'\s*(\d+)\s*[-.]\s*(.*?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*-\s*(\d+)\s+(\d+)\s*(.*)',l)
   if m:
    pos,name,j,w,d,l,gf,ga,pts,note=m.groups();rows.append([int(pos),name.strip(),[int(x) for x in (pts,j,w,d,l,gf,ga)],note.strip()])
  teams=[n for _,n,_,_ in rows];games={}
  for l in body.splitlines():
   m=re.fullmatch(r'([^\[]+?)\s+(\d+)\s*[-–\x96]\s*(\d+)\s+([^\[]+?)(?:\s*\[.*)?',l.strip())
   if m:
    a,x,y,b=m.groups();a=a.strip();b=b.strip();a=aliases.get(grp,{}).get(a,a);b=aliases.get(grp,{}).get(b,b);require((a,b) not in games,'Partida duplicada');games[a,b]=(0,int(x),int(y))
  members={n for k in games for n in k}
  if members==set(teams):
   require(set(games)==set(permutations(teams,2)),'Pares B1989 incompletos')
   t=tally(teams,games)
   for v in t.values():v[0]-=v[2]
   diff=[[n,v,t[n]] for _,n,v,_ in rows if v!=t[n]];all_diff.extend([[grp,*r] for r in diff]);groups[grp]={'campaigns':t,'printed':rows,'games':len(games)}

 require(len(groups)==16 and sum(g['games'] for g in groups.values())==480,'Grupos B1989 incompletos')
 phases=re.split(r'(?im)^\s*(Third Phase|Quarterfinals|Semifinals|FINAL)\s*$',s.split('Second Phase',1)[1].split('Final Table - Top 32',1)[0])
 stage={'Second Phase':phases[0],**{phases[i]:phases[i+1] for i in range(1,len(phases),2)}}
 all_stats={n:v.copy() for gr in groups.values() for n,v in gr['campaigns'].items()};matches={}
 for name,body in stage.items():
  rows=[]
  for l in body.splitlines():
   m=re.fullmatch(r'\s*\[[^\]]+\]\s*(.*?)\s+(\d+)\s*-\s*(\d+)\s+(\d+)\s*-\s*(\d+)\s+(.*?)(?:\s*\[.*)?',l.strip())
   if not m:continue
   a,x,y,z,w,b=m.groups();a=a.strip();b=b.strip();a={'XV de Novembro':'XV de Novembro/Pir'}.get(a,a);b={'XV de Novembro':'XV de Novembro/Pir'}.get(b,b)
   rows.append([a,int(x),int(y),int(z),int(w),b])
   for p,q in [(int(x),int(y)),(int(z),int(w))]:
    for n,gf,ga in [(a,p,q),(b,q,p)]:
     v=all_stats[n];v[0]+=2 if gf>ga else int(gf==ga);v[1]+=1;v[2]+=int(gf>ga);v[3]+=int(gf==ga);v[4]+=int(gf<ga);v[5]+=gf;v[6]+=ga
  matches[name]=rows
 final=[]
 for l in s.split('Final Table - Top 32',1)[1].split('About this document',1)[0].splitlines():
  m=re.fullmatch(r'\s*(\d+)\s*[-.]\s*(.*?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*-\s*(\d+)\s+(\d+)\s*(.*)',l)
  if m:
   pos,name,j,w,d,l,gf,ga,pts,note=m.groups();final.append([int(pos),name.strip(),[int(x) for x in (pts,j,w,d,l,gf,ga)],note.strip()])
 require(len(final)==32 and [len(v) for v in matches.values()]==[16,8,4,2,1],'Chaves B1989 incompletas')
 r=r90;actual={n for g in r['groups'].values() for n in g}
 aliases90={'XV de Novembro/Pir':'XV de Piracicaba','Moto Clube':'Moto Club','Santa Cruz-PE':'Santa Cruz'}
 expected={aliases90.get(n,n) for _,n,v,note in final if note=='Qualified'}
 require(len(expected)==20 and len(actual)==24,'Participantes B1990 divergentes')
 identity=identity_matches(raw_b,raw_c)
 short=['Nacional-AM','Fortaleza','Maranhão','Paysandu','CSA','América-PE','América-RN','Fluminense-BA','Colatina','América-MG','América-RJ','Lagarto','Atlético-GO','Vila Nova','União','Ubiratan','Esportivo-MG','Bangu','Mogi-Mirim','Noroeste','Caxias','América-SP','Ponte Preta']
 for row,n in zip(identity['matched'],short):
  gr=row['b1989_group'];p=next(p for p,t,_,_ in groups[gr]['printed'] if t==n)
  row.update(b1989_table_name=n,b1989_group_position=p,b1989_final_rank=next((i for i,t,v,nt in final if t==n),None))
 require(all_diff==[['G','Leônico',[9,10,3,3,4,7,8],[9,10,2,5,3,7,8]]],'Divergência não prevista B1989')
 topdiff=[[n,v,all_stats[n]] for _,n,v,_ in final if v!=all_stats[n]]
 require(topdiff==[['Catuense',[22,18,8,6,4,17,9],[22,18,8,6,4,19,11]],['Ceará',[19,16,6,7,3,16,11],[19,16,6,7,3,16,10]],['Rio Negro',[15,12,5,4,3,11,5],[14,12,5,4,3,11,5]]],'Divergências top32 não previstas')
 require(expected-actual=={'Rio Negro'} and actual-expected=={'Atlético-PR','Botafogo-SP','Coritiba','Guarani','Sport Recife'},'Transição de vagas divergente')
 require([(x['b1989_table_name'],x['b1989_final_rank']) for x in identity['matched'] if x['b1989_final_rank']]==[('Fortaleza',28),('América-RJ',23)],'Vínculo segunda fase divergente')
 return {'first_phase':groups,'first_phase_differences':all_diff,'knockout_pairs':matches,'top32':final,'top32_differences':topdiff,'b1990_expected_qualified':sorted(expected),'b1990_actual':sorted(actual),'missing':sorted(expected-actual),'extra':sorted(actual-expected),'c1990_matches':identity}

def replay_c90(raw):
 s=original(raw,C_DIGEST).replace("\u00a0"," ")
 p=s.split('First Phase',1)[1].split('Second Phase',1)[0]
 parts=re.split(r'(?m)^\s*Group ([A-Z])\s*$',p)
 groups={};diffs=[]
 for i in range(1,len(parts),2):
  grp=parts[i];body,tab=parts[i+1].split('Table',1)
  if grp=='F':
   body=re.sub(r'(América|Caxias|Paraná)\s*\n\s*(\d+-\d+)',r'\1 \2',body)
   body=re.sub(r'(\d+-\d+)\s*\n\s*(Ponte Preta|Caxias)',r'\1 \2',body)
   tab=re.sub(r'(\d+)[ \r]*\n(\d+\s+\d+-)',r'\1 \2',tab)
  aliases={'E':{'Esportivo':'Esportivo-MG'},'F':{'América':'América-SP'}}
  rows=[]
  for l in tab.splitlines():
   m=re.fullmatch(r'\s*(\d+)\s*[-.]\s*(.*?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*-\s*(\d+)\s+(\d+)\s*(.*)',l)
   if m:
    pos,n,j,w,d,l,gf,ga,pts,note=m.groups();rows.append([int(pos),n.strip(),[int(x) for x in (pts,j,w,d,l,gf,ga)],note])
  teams=[n for _,n,_,_ in rows];games={}
  for l in body.splitlines():
   l=re.sub(r'^\s*\[[^\]]+\]\s*','',l).strip()
   m=re.fullmatch(r'([^\d\[]+?)\s+(\d+)\s*-\s*(\d+)\s+([^\d\[]+?)(?:\s*\(according to Diario de PE: 3-0\))?',l)
   if m:
    a,x,y,b=m.groups();a=a.strip();b=b.strip();a=aliases.get(grp,{}).get(a,a);b=aliases.get(grp,{}).get(b,b);require((a,b) not in games,'Partida duplicada');games[a,b]=(0,int(x),int(y))
  require(len(teams)==5 and len(games)==10 and {frozenset(k) for k in games}=={frozenset(x) for x in combinations(teams,2)},'Pares C1990 incompletos')
  stats=tally(teams,games)
  for v in stats.values():v[0]-=v[2]
  diff=[[grp,n,v,stats[n]] for _,n,v,_ in rows if v!=stats[n]]
  diffs+=diff;groups[grp]={'campaigns':stats,'diff':diff,'count':len(games)}
 require(len(groups)==6 and not diffs,'Campanhas C1990 divergentes')
 return {'groups':groups,'differences':diffs}

def expected_receipt(raw_b,raw_c,r90):
 b=replay_b89(raw_b,raw_c,r90);c=replay_c90(raw_c)
 return {'status':'documentary_context','source_sha256':{'b1989':B_DIGEST,'c1990':C_DIGEST},'origin':b,'destination':c,'explicit_named_candidates':[
 {'club_id':'america_gb','origin_group':'L','origin_rank':23,'destination_group':'C','destination_campaign':c['groups']['C']['campaigns']['América-RJ']},
 {'club_id':'bangu','origin_group':'L','origin_rank':None,'destination_group':'E','destination_campaign':c['groups']['E']['campaigns']['Bangu']},
 {'club_id':'paysandu','origin_group':'C','origin_rank':None,'destination_group':'A','destination_campaign':c['groups']['A']['campaigns']['Paysandu']},
 {'club_id':'csa','origin_group':'F','origin_rank':None,'destination_group':'B','destination_campaign':c['groups']['B']['campaigns']['CSA']}],'canonical_results':[]}

RECEIPT='descenso-b1989-recibo.json'
RECEIPT_DIGEST='ee9374ca1b8c411eaa39bed1e813fa39c09879aa6fc8640505e4bf6c56673739'
SOURCES={
 'regulation':{'url':'https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22464.pdf#page=41','scope':'Regulamento publicado em 1989, arts. 74–75 e 78; texto indexado, fac-símile não recuperado'},
 'named_descents':{'url':'https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22488.pdf#page=12','scope':'O Liberal, 14/11/1989, p. 12; texto indexado nomeia América-RJ e Bangu como rebaixados à C1990; América terminou com 14 pontos'},
 'paysandu_named':{'url':'https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22474.pdf#page=12','scope':'O Liberal, 31/10/1989, p. 12: Paysandu expressamente rebaixado após eliminação'},
 'csa_named':{'url':'https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22467.pdf#page=12','scope':'O Liberal, 24/10/1989, p. 12: CSA entre os quatro do grupo F destinados à C1990'},
 'paysandu_confirmation':{'url':'https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22502.pdf#page=12','scope':'O Liberal, 28/11/1989, p. 12: confirma novamente o rebaixamento do Paysandu; mesmo periódico, não segunda fonte independente'},
 'planned_first_phase':{'url':'https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22474.pdf#page=12','scope':'O Liberal, 31/10/1989, p. 12: 64 eliminados e previsão de terceira divisão; Tuna Luso nominalmente rebaixada mas ausente do destino'},
 'rio_negro_penalty':{'url':'https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22495.pdf#page=12','scope':'O Liberal, 21/11/1989, p. 12: perda de cinco pontos e vaga na terceira fase por atleta irregular; não comprova o motivo final da substituição'},
 '1990_projected':{'url':'https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22512.pdf#page=61','scope':'Jornal do Loto, 08/12/1989, p. 3: lista prospectiva da B1990 inclui Botafogo-SP; C1990 por indicações federativas'},
 'parallel_archive':{'url':'https://www.rsssf.org/tablesb/braz89.html','scope':'Mesma família RSSSF, não independente; observa Botafogo no lugar de Rio Negro sem explicar causa'},
 'c1990_format':{'url':'https://www.bolanaarea.com/serie_c_1990.htm','scope':'Compilação complementar do formato e participantes, sem presumir independência'}
}
B_URL='https://www.rsssfbrasil.com/tablesae/br1989l2.htm'
C_URL='https://rsssfbrasil.com/tablesae/br1990l3.htm'
AID='rsssf-serie-b-1989-original'
DEST_AID='rsssf-serie-c-1990-original'
BASE_IDS=frozenset({'america_gb','bangu','paysandu','csa'})
ADDITIONAL={
 'america_pe':('América-PE','América Futebol Clube','Recife','PE','F','B',[1,10,0,1,9,2,19],[2,4,0,2,2,0,2]),
 'america_sp':('América-SP','América Futebol Clube','São José do Rio Preto','SP','I','F',[8,10,1,6,3,3,5],[2,4,1,0,3,1,4]),
 'esportivo_passos':('Esportivo-MG','Clube Esportivo de Futebol','Passos','MG','J','E',[7,10,2,3,5,2,7],[4,4,1,2,1,5,5]),
}
OCT28={
 'lagarto_historico':('Lagarto','Lagarto','Lagarto EC','Lagarto Esporte Clube','Lagarto','SE','G','C',6,[4,10,0,4,6,2,14],[2,4,0,2,2,1,4]),
 'colatina_aa':('Colatina','Colatina','Colatina','Associação Atlética Colatina','Colatina','ES','H','C',6,[4,10,1,2,7,7,17],[5,4,1,3,0,4,2]),
 'atletico_go':('Atlético-GO','Atlético','Atlético Goianiense','Atlético Clube Goianiense','Goiânia','GO','B','D',6,[8,10,3,2,5,11,13],[8,4,4,0,0,12,3]),
 'vila_nova_go':('Vila Nova','Vila Nova','Vila Nova','Vila Nova Futebol Clube','Goiânia','GO','B','D',4,[9,10,3,3,4,12,11],[4,4,2,0,2,6,6]),
}
OCT28_NEW=frozenset({'lagarto_historico','colatina_aa'})
IDS=BASE_IDS|frozenset(ADDITIONAL)|frozenset(OCT28)
OCT28_RECEIPT='descenso-b1989-adendo-28out.json'
OCT28_DIGEST='169d061584da54fd210b9e24cad14fcd0feef8b7b2935370f4df4156437355d6'
OCT28_SOURCES={
 'nominal_28_oct':{'url':'https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22471.pdf#page=12','scope':'O Liberal, 28/10/1989, p. 12; grupos B, G e H: Atlético-GO, Vila Nova, Lagarto e Colatina expressamente rebaixados. Texto indexado; origem e destino reconstituídos.'},
 'lagarto_historico':{'url':'https://jornaisdesergipe.ufs.br/bitstream/123456789/37780/1/Gazeta%20de%20Sergipe%201989.07.19.pdf#page=8','scope':'Gazeta de Sergipe, 19/07/1989: nome e cidade do clube histórico; acervo UFS.'},
 'lagarto_atlas':{'url':'https://www.listasconfef.org.br/arquivos/atlas/atlas.pdf#page=562','scope':'Atlas do esporte, histórico do Lagarto Esporte Clube e profissionalização em 1968.'},
 'colatina_aa':{'url':'https://www3.al.es.gov.br/Arquivo/Documents/PL/PL6032020/789185-155132740517122020.pdf#page=22','scope':'Assembleia Legislativa ES, item 321: Associação Atlética Colatina, sede Colatina.'},
 'colatina_contemporary':{'url':'https://hemeroteca.ciasc.sc.gov.br/oestadofpolis/1979/EST197919530.pdf#page=9','scope':'O Estado, 1979, nome da Associação Atlética Colatina em futebol nacional; não equiparar entidades posteriores.'},
 'colatina_1989':{'url':'https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22401.pdf#page=13','scope':'O Liberal, 19/08/1989, Colatina terceiro representante capixaba da Divisão Especial.'},
 'atletico_go':{'url':'https://www.fgf.esp.br/pt/clubes/view.php?q=319','scope':'FGF: identidade goianiense, título da Série C 1990; sem afirmar equivalência jurídica à SAF.'},
 'atletico_go_club':{'url':'https://atleticogoianiense.com.br/o-clube/historia.html','scope':'Histórico institucional, Atlético Clube Goianiense, Goiânia.'},
 'vila_nova_go':{'url':'https://www.vilanovafc.com.br/contato','scope':'Identidade de clube goianiense já catalogada, não Villa Nova-MG.'},
}

def expected_oct28(r,cat,sources):
 out=[]
 for cid,(tag,dtag,label,name,city,state,og,dg,pos,ov,dv) in OCT28.items():
  club=cat.get(cid,{})
  require((club.get('name'),club.get('state'))==(label,state),'Identidade nominal 28/10 divergente')
  sid='identidade-descenso-b1989-'+cid
  if cid in OCT28_NEW:
   require((club.get('official_name'),club.get('city'))==(name,city) and club.get('identity_source_ids')==[sid] and sources.get(sid,{}).get('url')==OCT28_SOURCES[cid]['url'],'Identidade histórica nova divergente')
  elif cid=='vila_nova_go':
   require((club.get('official_name'),club.get('city'))==(name,city) and 'vila-nova-go-consulta' in club.get('identity_source_ids',[]),'Vila Nova identidade divergente')
   sid='vila-nova-go-consulta'
  else:
   require('cbf-serie-a-2022-lista-clubes' in club.get('identity_source_ids',[]),'Atlético identidade divergente')
   sid='cbf-serie-a-2022-lista-clubes'
  matches=[x for x in r['origin']['c1990_matches']['matched'] if x['b1989_table_name']==tag]
  require(len(matches)==1 and (matches[0]['b1989_group'],matches[0]['c1990_group'],matches[0]['b1989_group_position'])==(og,dg,pos) and matches[0]['b1989_final_rank'] is None,'Vínculo histórico 28/10 divergente')
  require(r['origin']['first_phase'][og]['campaigns'][tag]==ov and r['destination']['groups'][dg]['campaigns'][dtag]==dv,'Campanha 28/10 divergente')
  out.append({'club_id':cid,'identity':[name,city,state],'origin_group':og,'origin_campaign':ov,'destination_group':dg,'destination_campaign':dv,'match':matches[0],'identity_source_id':sid})
 return {'status':'documentary_addendum_oct28','base_receipt_sha256':RECEIPT_DIGEST,'first_addendum_sha256':ADD_DIGEST,'sources':OCT28_SOURCES,'additional_named_candidates':out}

ADD_RECEIPT='descenso-b1989-adendo-identidades.json'
ADD_DIGEST='5a3ad4f01a0b350ed8a98136bef0f1ec460b6f262013d325372ecf218d7ae76e'
ADD_SOURCES={
 'nominal_24_oct':{'url':'https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22467.pdf#page=12','scope':'O Liberal, 24/10/1989; grupos F, I e J: América-PE, América-SP e Esportivo-MG expressamente destinados à divisão C; texto indexado.'},
 'america_pe_10_oct':{'url':'https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22453.pdf#page=10','scope':'O Liberal, 10/10/1989; América-PE expressamente rebaixado, um ponto.'},
 'america_pe_17_oct':{'url':'https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22460.pdf#page=12','scope':'O Liberal, 17/10/1989; reitera o descenso. Mesmo periódico, não fonte independente.'},
 'america_pe':{'url':'https://www.fpf-pe.com.br/pt/noticias/view.php?q=6162','scope':'FPF-PE: história e nome do América em Recife; não equipara SAF.'},
 'america_sp':{'url':'https://futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=22710','scope':'FPF-SP: América Futebol Clube de São José do Rio Preto.'},
 'esportivo_passos':{'url':'https://www.almg.gov.br/projetos-de-lei/MSG/1777/1990','scope':'ALMG, mensagem 1777 de 1990: Clube Esportivo de Futebol de Passos.'},
 'seletiva_mg':{'url':'https://historiadofutebol.com/blog/?p=72260','scope':'Compilação menciona seletiva mineira para a C1990. Não inferir vaga automática; descenso nominal de 1989 e presença efetiva são fatos distintos.'}
}

def expected_addendum(r,cat,sources):
 out=[]
 for cid,(tag,name,city,state,og,dg,ov,dv) in ADDITIONAL.items():
  club=cat.get(cid,{})
  sid='identidade-descenso-b1989-'+cid
  require((club.get('name'),club.get('official_name'),club.get('city'),club.get('state'))==(tag,name,city,state),'Identidade adicional B1989 divergente')
  require(club.get('identity_source_ids')==[sid] and sources.get(sid,{}).get('url')==ADD_SOURCES[cid]['url'],'Fonte de identidade adicional divergente')
  matches=[x for x in r['origin']['c1990_matches']['matched'] if x['b1989_table_name']==tag]
  require(len(matches)==1 and (matches[0]['b1989_group'],matches[0]['c1990_group'])==(og,dg) and matches[0]['b1989_final_rank'] is None,'Vínculo histórico adicional divergente')
  require(r['origin']['first_phase'][og]['campaigns'][tag]==ov and r['destination']['groups'][dg]['campaigns'][tag]==dv,'Campanha adicional divergente')
  out.append({'club_id':cid,'identity':[name,city,state],'origin_group':og,'origin_campaign':ov,'destination_group':dg,'destination_campaign':dv,'match':matches[0],'identity_source_id':sid})
 return {'status':'documentary_addendum','base_receipt_sha256':RECEIPT_DIGEST,'sources':ADD_SOURCES,'additional_named_candidates':out}


def build_context(root=ROOT):
 root=Path(root);e=root/'docs/evidence';raw=(e/RECEIPT).read_bytes()
 require(sha256(raw).hexdigest()==RECEIPT_DIGEST,'Recibo B1989 alterado')
 r=expected_receipt((e/f'{AID}.bin').read_bytes(),(e/f'{DEST_AID}.bin').read_bytes(),build_1990(root))
 require(json.loads(raw)=={**r,'sources':SOURCES},'Recibo B1989 divergente')
 return r

def load_accepted_b_c_1989(root=ROOT):
 from .decisions import Decision,materialize_approved
 from .registry import Edition,Evidence
 root=Path(root);r=build_context(root)
 cfg=json.loads((root/'config/observatory.json').read_text());cat={x['id']:x for x in cfg['clubs']}
 require(all(cat.get(cid,{}).get('state')=='RJ' and cat[cid].get('city')=='Rio de Janeiro' for cid in ('america_gb','bangu')),'Identidade carioca divergente')
 require((cat['paysandu']['official_name'],cat['paysandu']['city'],cat['paysandu']['state'])==('Paysandu Sport Club','Belém','PA') and (cat['csa']['official_name'],cat['csa']['city'],cat['csa']['state'])==('Centro Sportivo Alagoano','Maceió','AL'),'Identidades PA/AL divergentes')
 require(cat['america_gb']['official_name']=='America Football Club' and cat['bangu']['official_name']=='Bangu Atlético Clube','Identidade histórica divergente')
 require({x['club_id'] for x in r['explicit_named_candidates']}==BASE_IDS,'Conjunto explicitamente nomeado divergente')
 require(r['origin']['first_phase']['L']['campaigns']['Bangu']==[10,10,4,2,4,12,12] and r['origin']['top32'][22][1:3]==['América-RJ',[14,12,5,4,3,15,11]],'Campanhas cariocas divergentes')
 require(r['origin']['first_phase']['C']['campaigns']['Paysandu']==[12,10,4,4,2,10,6] and r['origin']['first_phase']['F']['campaigns']['CSA']==[7,10,3,1,6,5,14],'Campanhas PA/AL divergentes')
 require(all(x['destination_campaign'][1]==4 for x in r['explicit_named_candidates']),'Participação no destino incompleta')
 sources={x['id']:x for x in cfg['sources']}
 add=(root/'docs/evidence'/ADD_RECEIPT).read_bytes()
 require(sha256(add).hexdigest()==ADD_DIGEST,'Adendo B1989 alterado')
 require(json.loads(add)==expected_addendum(r,cat,sources),'Adendo B1989 divergente')
 oct28=(root/'docs/evidence'/OCT28_RECEIPT).read_bytes()
 require(sha256(oct28).hexdigest()==OCT28_DIGEST,'Adendo 28/10 alterado')
 require(json.loads(oct28)==expected_oct28(r,cat,sources),'Adendo 28/10 divergente')
 eid='relegation_b_c:1989'
 ds=[Decision(f'serie-b-descenso-1989-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1','2027-01-01T13:10:00Z','Recorte parcial: cobertura nominal O Liberal em 24/10, 31/10 e 14/11 de 1989; reconstituição da origem e presença no destino; sem inferir demais descensos.') for cid in sorted(BASE_IDS)]
 ds.extend(Decision(f'serie-b-descenso-1989-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1','2027-01-01T14:10:00Z','Adendo: cobertura nominal O Liberal 24/10/1989, identidade institucional e presença efetiva C1990; sem inferir vaga automática.') for cid in sorted(ADDITIONAL))
 ds.extend(Decision(f'serie-b-descenso-1989-{cid}-v1',eid,cid,'relegated',AID,'igfb:validacao-documental-v1','2027-01-01T15:10:00Z','Adendo 28/10: cobertura nominal O Liberal, identidade histórica e presença efetiva C1990; sem inferir vaga automática.') for cid in sorted(OCT28))
 return tuple(materialize_approved(ds,[Edition(eid,'relegation_b_c',1989,'CBF','BR')],[Evidence(AID,B_URL,B_DIGEST,'historical_archive'),Evidence(DEST_AID,C_URL,C_DIGEST,'historical_archive')],archive_root=root/'docs/evidence'))
