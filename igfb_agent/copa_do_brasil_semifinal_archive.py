"""Reproduce semifinal score facts from exact archived RSSSF pages."""
import re,unicodedata,html
from .lower_descents_2016_2017_acceptance import require
from pathlib import Path
ALIASES={
'atletico_mg':['Atletico MG'],'atletico_go':['Atletico GO'],'athletico_pr':['Atletico PR','Athletico PR'],
'america_mg':['America MG'],'vasco':['Vasco','Vasco da Gama'],'sao_paulo':['Sao Paulo'],
'criciuma':['Criciuma'],'goias':['Goias'],'brasiliense':['Brasiliense'],'nautico_capibaribe_recife_1990':['Nautico'],
'ponte_preta_campinas_2001':['Ponte Preta'],'quinze_novembro_campo_bom_2004':['15 de Novembro'],
'ipatinga_mg_2006':['Ipatinga'],'linhares_esporte_clube_es_1994':['Linhares'],
'flamengo':['Flamengo'],'fluminense':['Fluminense'],'corinthians':['Corinthians'],'gremio':['Gremio'],
'cruzeiro':['Cruzeiro'],'internacional':['Internacional'],'palmeiras':['Palmeiras'],'santos':['Santos'],
'sport':['Sport','Sport Recife'],'vitoria':['Vitoria'],'juventude':['Juventude'],'botafogo':['Botafogo'],
'ceara':['Ceara'],'fortaleza':['Fortaleza'],'coritiba':['Coritiba'],'remo':['Remo'],'avai':['Avai'],
'paulista_jundiai':['Paulista'],'santo_andre':['Santo Andre'],'figueirense':['Figueirense']}
def norm(s):
 s=''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn')
 return ' '.join(re.sub(r'[^a-z0-9]+',' ',s).split())
UF={'criciuma':'sc','goias':'go','brasiliense':'df','nautico_capibaribe_recife_1990':'pe','ponte_preta_campinas_2001':'sp','quinze_novembro_campo_bom_2004':'rs','ipatinga_mg_2006':'mg','linhares_esporte_clube_es_1994':'es','flamengo':'rj','fluminense':'rj','corinthians':'sp','gremio':'rs','cruzeiro':'mg','internacional':'rs','palmeiras':'sp','santos':'sp','sport':'pe','vitoria':'ba','juventude':'rs','botafogo':'rj','ceara':'ce','fortaleza':'ce','coritiba':'pr','remo':'pa','avai':'sc','paulista_jundiai':'sp','santo_andre':'sp','figueirense':'sc','vasco':'rj','sao_paulo':'sp'}
def alias_forms(cid):
 a=[norm(x) for x in ALIASES[cid]]
 if cid in UF:a += [x+' '+UF[cid] for x in a]
 return sorted(set(a),key=len,reverse=True)
def label(s,cid):return norm(s) in alias_forms(cid)
def ends_label(s,cid):
 n=norm(s);return any(n==a or n.endswith(' '+a) for a in alias_forms(cid))
def begins_label(s,cid):
 n=norm(s);return any(n==a or n.startswith(a+' ') for a in alias_forms(cid))
def decode(raw):
 try:s=raw.decode('utf-8')
 except UnicodeDecodeError:s=raw.decode('latin1')
 # Text is parsed only, original bytes preserved.
 return html.unescape(re.sub('<[^>]+>',' ',s))
def phase(raw,year):
 s=decode(raw)
 lines=s.splitlines()
 starts=[i for i,l in enumerate(lines) if re.match(r'^\s*(?:(?:7ª Phase|Sixth Stage) - )?Semi[\s-]*Fina(?:ls?|is)\b',l,re.I)]
 require(len(starts)==1,f'Cabeçalho semifinal ambíguo: {year}')
 i=starts[0]
 end=next(j for j in range(i+1,len(lines)) if re.match(r'^\s*(?:FINAL(?:S)?\b|Standings\s*$|(?:8ª Phase|7ª Stage) - Final)',lines[j],re.I))
 a=lines[i:end]
 a[0]=re.sub(r'^\s*(?:(?:7ª Phase|Sixth Stage) - )?Semi[\s-]*Fina(?:ls?|is)\b','',a[0],flags=re.I)
 return a
SCORE=re.compile(r'(?<![\d/])(\d+)\s*[-x]\s*(\d+)(?![\d/])',re.I)
def compact(l,year,w,e):
 sc=list(SCORE.finditer(l))
 if len(sc)<2:return None
 a,b=sc[:2]
 before=l[:a.start()].strip();after=l[b.end():].strip()
 # Early years 1990-99: club left of the two scores, opponent immediately after the second.
 if 1990<=year<=1999:
  if label(before,w) and begins_label(after,e):flip=False
  elif label(before,e) and begins_label(after,w):flip=True
  else:return None
 else:
  before=re.sub(r'^(?:\d+|[MN])\s+','',before)
  names=re.split(r'\s+(?:-|x)\s+',before,flags=re.I)
  if len(names)!=2:return None
  if label(names[0],w) and label(names[1],e):flip=False
  elif label(names[0],e) and label(names[1],w):flip=True
  else:return None
 vals=[list(map(int,m.groups())) for m in sc]
 legs=[v[::-1] if flip else v for v in vals[:2]]
 require(len(vals) in (2,3),'Quantidade de placares inválida')
 p=vals[2] if len(vals)==3 else None
 if p:require(bool(re.search(r'(?:pen|pk)',l,re.I)),'Terceiro placar não é desempate')
 if p:
  # 1990 source explicitly names Goiás before shootout; 2015 RSSSF gives winner-first despite Fluminense first.
  if (year,w)==(1990,'goias'):require('goias 3 1 on pen' in norm(l),'Desempate nominal Goiás ausente')
  elif (year,w)==(2015,'palmeiras'):require(bool(re.search(r'\[4-1\s+pk',l,re.I)),'Orientação de pênaltis 2015 divergente')
  elif flip:p=p[::-1]
 return legs,p
def separate(l,w,e):
 sc=list(SCORE.finditer(l))
 for k,m in enumerate(sc):
  before=l[:m.start()].strip();after=l[m.end():].strip()
  if ends_label(before,w) and begins_label(after,e):flip=False
  elif ends_label(before,e) and begins_label(after,w):flip=True
  else:continue
  v=list(map(int,m.groups()));p=None
  # Penalty scores explicitly labelled after the match.
  p1=re.search(r'(?:Pen|PK)\s*:?\s*(\d+)\s*-\s*(\d+)',after,re.I)
  if p1:p=list(map(int,p1.groups()))
  if flip:v=v[::-1];p=p[::-1] if p else None
  return v,p
 return None
def tie(raw,year,w,e):
 lines=phase(raw,year)
 if year<=2018:
  rows=[v for l in lines if (v:=compact(l,year,w,e)) is not None]
  require(len(rows)==1,f'Chave compacta ambígua: {year} {w} {e}')
  return rows[0]
 rows=[v for l in lines if (v:=separate(l,w,e)) is not None]
 require(len(rows)==2,f'Chave ida/volta incompleta: {year} {w} {e}')
 require(rows[0][1] is None,'Pênaltis inesperados na ida')
 return [r[0] for r in rows],rows[1][1]
