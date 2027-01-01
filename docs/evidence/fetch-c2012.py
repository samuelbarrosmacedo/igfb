"""Public CBF match pages; retain only competition and football facts, not player data."""
import urllib.request,urllib.error,json,hashlib,time,concurrent.futures,threading,re
from pathlib import Path
stop=threading.Event(); out=Path('replay-c2012')
def check(n):
 if stop.is_set():return
 target=out/f'{n:03d}.json'
 if target.exists():return
 mid=768974+n; url=f'https://www.cbf.com.br/futebol-brasileiro/jogos/undefined/partida/{mid}'
 try:
  with urllib.request.urlopen(url,timeout=18) as r: raw=r.read()
  s=raw.decode().replace('\\"','"'); i=s.find(f'{{"id_jogo":"{mid}"')
  if i<0:raise ValueError('match json not found')
  a,_=json.JSONDecoder().raw_decode(s[i:])
  assert a['campeonato']['nome_categoria']=='Série C' and a['ano']=='2012' and a['etapa']=='1a Fase' and int(a['id_jogo'])==mid and int(a['num_jogo'])==n
  rd=int(a['rodada']);assert 1<=rd<=18
  fields={'number':n,'match_id':mid,'round':rd,'group':'A' if n<=90 else 'B','date':a['data'].strip(),'url':url,'sha256':hashlib.sha256(raw).hexdigest()}
  for role in ('mandante','visitante'):
   fields[role]=[int(a[role]['id']),a[role]['nome'],int(a[role]['gols'])]
  # record only count of alterations; notes may need separate case-specific investigation
  fields['alterations_count']=a.get('qtd_alteracoes_jogo')
  target.write_text(json.dumps(fields,ensure_ascii=False)+'\n')
  if n%10==0:print('verified',n,flush=True)
 except urllib.error.HTTPError as e:
  print(n,'http',e.code,flush=True)
  if e.code in (403,429):stop.set()
 except Exception as e:print(n,type(e).__name__,str(e)[:120],flush=True)
 finally:time.sleep(.45)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 list(pool.map(check,range(1,181)))
print('verified total',len(list(out.glob('*.json'))),'stopped',stop.is_set(),flush=True)
