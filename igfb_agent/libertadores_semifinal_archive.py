"""Strict replay of 19 Brazilian eliminations from the two-leg semifinals."""
import re, html, unicodedata

# Explicit source spellings only. Country suffixes are part of identity checks.
ALIASES={
'palmeiras':('Bra',('Palmeiras','Palmeiras (São Paulo)','SE Palmeiras')),
'internacional':('Bra',('Internacional','Internacional (P.Alegre)','SC Internacional','Internacional (Porto Alegre)')),
'gremio':('Bra',('Grêmio','Grêmio (Porto Alegre)')),
'corinthians':('Bra',('Corinthians','Corinthians (São Paulo)')),
'sao_paulo':('Bra',('São Paulo','São Paulo FC')),
'santos':('Bra',('Santos','Santos FC')),
'cruzeiro':('Bra',('Cruzeiro','Cruzeiro (Belo Horizonte)')),
'flamengo':('Bra',('Flamengo','Flamengo (Rio de Janeiro)')),
'atletico_mg':('Bra',('Atlético Mineiro',)),
'athletico_pr':('Bra',('Athletico Paranaense','Atlético Paranaense')),
'fluminense':('Bra',('Fluminense','Fluminense FC')),
}
FOREIGN={
('PY','Olimpia'):('Par',('Olimpia','Olimpia (Asunción)')),
('CO','América de Cali'):('Col',('América','América (Cali)','América de Cali')),
('AR','Boca Juniors'):('Arg',('Boca Juniors','Boca Juniors (Bs. Aires)','Boca Juniors (B. Aires)')),
('CO','Once Caldas'):('Col',('Once Caldas','Once Caldas (Manizales)')),
('MX','Tigres UANL'):('Mex',('Tigres UANL','Tigres UANL (Monterrey)')),
('CO','Atlético Nacional'):('Col',('Atlético Nacional',)),
('AR','River Plate'):('Arg',('River Plate','River Plate (Bs. Aires)')),
}
def normalized(s):
 return unicodedata.normalize('NFC', s).casefold().strip()
def matches(name,country,identity):
 code,variants=ALIASES[identity] if isinstance(identity,str) else FOREIGN[(identity['country'],identity['name'])]
 return country==code and normalized(name) in tuple(map(normalized,variants))
def parse(raw):
 # Limit removal to syntactically formed HTML tags; retain the stray '<)' in 2023.
 s=html.unescape(re.sub(r'</?[A-Za-z][A-Za-z0-9]*\b[^<>]*>','',raw.decode('latin1')))
 lines=s.splitlines()
 start=[i for i,l in enumerate(lines) if re.match(r'^\s*semi[ -]?finals?\b',l,re.I)]
 if len(start)!=1:raise ValueError(f'Unexpected semifinal headings {start}')
 i=start[0]
 end=next((j for j in range(i+1,len(lines)) if re.match(r'^\s*final(?:\s|\(|$)',lines[j],re.I)), None)
 if end is None:raise ValueError('Final phase delimiter missing')
 # Country codes and columns delimit exact two opponents; leg scores and aggregate are in first named club order.
 p=re.compile(r'^\s*(.+?)\s*(Bra|Arg|Col|Par|Uru|Ecu|Mex|Chi|Per|Bol|Ven)\s+(.+?)\s*(Bra|Arg|Col|Par|Uru|Ecu|Mex|Chi|Per|Bol|Ven)\s+(\d+-\d+)\s+(\d+-\d+)\s+(\*?\d+-\d+\*?)[a-z]?(?:\s+(\d+-\d+)p)?\s*$',re.I)
 rows=[]
 for l in lines[i+1:end]:
  m=p.match(l)
  if m:rows.append(m.groups())
 if len(rows)!=2:raise ValueError(f'Expected two semifinal rows: {rows}')
 return rows
def score(s):
 return tuple(map(int,s.strip('*').split('-')))
def replay(raw,t):
 found=[]
 for a,ac,b,bc,leg1,leg2,agg,pk in parse(raw):
  if matches(a,ac,t['winner']) and matches(b,bc,t['eliminated']):reverse=False
  elif matches(b,bc,t['winner']) and matches(a,ac,t['eliminated']):reverse=True
  else:continue
  orient=lambda x: score(x)[::-1] if reverse else score(x)
  legs=(orient(leg1),orient(leg2));aggregate=orient(agg);penalties=orient(pk) if pk else None
  if list(map(list,legs))!=[t['first_leg'],t['return_leg']] or list(aggregate)!=t['aggregate'] or (list(penalties) if penalties else None)!=t['penalties']:raise ValueError((legs,aggregate,penalties,t))
  if t.get('away_goals_tiebreak') and (('*' not in agg) or (agg.startswith('*')==reverse)):raise ValueError('Away-goals marker contradicts winner')
  found.append((legs,aggregate,penalties))
 if len(found)!=1:raise ValueError(f'Expected one exact tie {found}')
 return found[0]
