"""Read official CBF match metadata without retaining unrelated personal data."""
import urllib.request,urllib.error,json,hashlib,time,concurrent.futures,threading,sys
from pathlib import Path
season=sys.argv[1];out=Path('replay-'+season);out.mkdir(exist_ok=True);stop=threading.Event()
category,year,offset,nums,rounds={
'c2009':('Série C','2009',768675,range(1,81),10),
'd2010':('Série D','2010',771731,range(1,121),6),
'b2009':('Série B','2009',764691,range(371,381),38)
}[season]
def check(n):
 if stop.is_set():return
 target=out/f'{n:03d}.json'
 if target.exists():return
 mid=offset+n;url=f'https://www.cbf.com.br/futebol-brasileiro/jogos/undefined/partida/{mid}'
 try:
  with urllib.request.urlopen(url,timeout=20) as r:raw=r.read()
  s=raw.decode().replace('\\"','"');i=s.find(f'{{"id_jogo":"{mid}"')
  if i<0:raise ValueError('missing match')
  a,_=json.JSONDecoder().raw_decode(s[i:]);assert a['campeonato']['nome_categoria']==category and a['ano']==year and int(a['id_jogo'])==mid and int(a['num_jogo'])==n
  rd=int(a['rodada']);assert 1<=rd<=rounds
  rec={'number':n,'match_id':mid,'round':rd,'stage':a['etapa'],'date':a['data'].strip(),'url':url,'sha256':hashlib.sha256(raw).hexdigest(),'group':('A'+str(1+(n-1)//12) if season=='d2010' else chr(65+(n-1)//20) if season=='c2009' else 'único')}
  for r in ('mandante','visitante'):
   rec[r]=[int(a[r]['id']),a[r]['nome'],a[r]['gols']]
  rec['alterations_count']=a.get('qtd_alteracoes_jogo')
  target.write_text(json.dumps(rec,ensure_ascii=False)+'\n')
  if n%10==0:print('verified',n,flush=True)
 except urllib.error.HTTPError as e:
  print(n,'http',e.code,flush=True)
  if e.code in (403,429):stop.set()
 except Exception as e:print(n,type(e).__name__,str(e)[:120],flush=True)
 finally:time.sleep(.65)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as p:list(p.map(check,nums))
print('verified total',len(list(out.glob('*.json'))),'stop',stop.is_set())
