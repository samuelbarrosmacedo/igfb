"""Public CBF match pages; retain only competition and football facts, not player data."""
import urllib.request,urllib.error,json,hashlib,time,concurrent.futures,threading,re,sys
from pathlib import Path
stop=threading.Event(); season=sys.argv[1]; out=Path('replay-'+season); out.mkdir(exist_ok=True)
category,year,offset,groups=('Série C','2011',768863,20) if season=='c2011' else ('Série D','2012',772087,20)
def check(n):
 if stop.is_set():return
 target=out/f'{n:03d}.json'
 if target.exists():return
 mid=offset+n; url=f'https://www.cbf.com.br/futebol-brasileiro/jogos/undefined/partida/{mid}'
 try:
  with urllib.request.urlopen(url,timeout=18) as r: raw=r.read()
  s=raw.decode().replace('\\"','"'); i=s.find(f'{{"id_jogo":"{mid}"')
  if i<0:raise ValueError('match json not found')
  a,_=json.JSONDecoder().raw_decode(s[i:])
  assert a['campeonato']['nome_categoria']==category and a['ano']==year and a['etapa']=='1a Fase' and int(a['id_jogo'])==mid and int(a['num_jogo'])==n
  rd=int(a['rodada']);assert 1<=rd<=10
  fields={'number':n,'match_id':mid,'round':rd,'group':chr(65+(n-1)//groups) if season=='c2011' else 'A'+str(1+(n-1)//groups),'date':a['data'].strip(),'url':url,'sha256':hashlib.sha256(raw).hexdigest()}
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
 list(pool.map(check,range(1,81) if season=='c2011' else [i for g in (2,3,7,8) for i in range((g-1)*20+1,g*20+1)]))
print('verified total',len(list(out.glob('*.json'))),'stopped',stop.is_set(),flush=True)
