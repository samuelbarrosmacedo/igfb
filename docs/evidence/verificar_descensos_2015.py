import re,html,json,pathlib,hashlib,subprocess,sys
R=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else pathlib.Path(__file__).parent
def read(file):
 b=(R/file).read_bytes()
 try:s=b.decode('utf8')
 except UnicodeDecodeError:s=b.decode('latin1')
 return html.unescape(re.sub('<[^>]+>',' ',s))
def clean(s):return re.sub(r'\s+',' ',s).strip()
def hashfile(file):return hashlib.sha256((R/file).read_bytes()).hexdigest()
B=[('Macaé','Macaé','RJ',17,43,38,10,13,15,46,54),('ABC','ABC','RN',18,32,38,6,14,18,41,64),('Boa','Boa','MG',19,31,38,7,10,21,34,54),('Mogi Mirim','Mogi Mirim','SP',20,23,38,4,11,23,32,69)]
C=[('Águia','Águia de Marabá','PA','A',9,17,15,18,3,6,9,19,28),('Icasa','Icasa','CE','A',10,20,7,18,2,1,15,15,42),('Madureira','Madureira','RJ','B',9,18,13,18,1,10,7,19,34),('Caxias','Caxias','RS','B',10,19,8,18,0,8,10,14,29)]
origin=clean(read('CBF_resultado.html'))
assert 'Macaé-RJ, ABC-RN, Boa Esporte-MG e Mogi Mirim-SP' in origin
assert 'Madureira-RJ, Caxias-RS, Águia de Marabá-PA e Icasa-CE' in origin
b=clean(subprocess.check_output(['pdftotext',str(R/'B15_REC.pdf'),'-'],text=True))
c=clean(subprocess.check_output(['pdftotext',str(R/'C15_REC.pdf'),'-'],text=True))
assert re.search(r'Art\. 10\s*[–-].*?quatro últimos clubes classificados da Série B de 2015\s+descenderão para a Série C de 2016',b)
assert re.search(r'Art\. 16\s*-.+?últimos colocados de cada um dos grupos A e B, ao final da primeira fase, sofrerão decesso para a Série D em 2016',c)
a,b2=clean(read('B15_rsssf.html')),clean(read('B15_ato_espelho.html'))
c1,c2=clean(read('C15_rsssf.html')),clean(read('C15_ato_espelho.html'))
destc=clean(read('C16_rsssf.html'));destd=clean(read('D16_rsssf.html'))
rows=[]
for label,full,uf,pos,pts,j,v,e,d,gf,ga in B:
 assert (j,v+e+d,pts)==(38,38,3*v+e)
 assert f'{pos}.{label} {j} {v} {e} {d} {gf}-{ga} {pts} Relegated' in a
 assert f'{pos}º {full} – {uf} {pts} {j} {v} {e} {d} {gf} {ga} {gf-ga}' in b2
 dl='Boa Esporte' if label=='Boa' else label
 assert re.search(re.escape(dl)+'/'+uf+r'\s+\d+\s+18\s+\d+\s+\d+\s+\d+',destc)
 rows.append(dict(competition='relegation_b_c',origin=2015,destination=2016,club=full,uf=uf,position=pos,values=[pts,j,v,e,d,gf,ga],destination_games=18))
for label,full,uf,g,pos,overall,pts,j,v,e,d,gf,ga in C:
 assert (j,v+e+d,pts)==(18,18,3*v+e)
 assert f'{pos}.{label} {j} {v} {e} {d} {gf}-{ga} {pts} Relegated' in c1
 assert f'{overall}º {full}/{uf} {pts} {j} {v} {e} {d} {gf} {ga} {gf-ga}' in c2
 assert re.search(re.escape(label)+'/'+uf+r'\s+\d+\s+6\s+\d+\s+\d+\s+\d+',destd)
 rows.append(dict(competition='relegation_c_d',origin=2015,destination=2016,club=full,uf=uf,position=pos,group=g,values=[pts,j,v,e,d,gf,ga],destination_games=6))
assert len(rows)==8 and len({(r['club'],r['uf']) for r in rows})==8
assert {(r['group'],r['position']) for r in rows if 'group' in r}=={('A',9),('A',10),('B',9),('B',10)}
sourcefiles={
 'B15_REC.pdf':'https://www.srgoool.com.br/downloads.php?id_anexo=1142#page=8',
 'C15_REC.pdf':'https://www.srgoool.com.br/downloads.php?id_anexo=1145#page=9',
 'CBF_resultado.html':'https://www.cbf.com.br/futebol-brasileiro/noticias/campeonato-brasileiro/a/campeoes-e-rebaixados-do-brasileiro-em-2015',
 'B15_rsssf.html':'https://www.rsssfbrasil.com/tablesae/br2015l2.htm',
 'C15_rsssf.html':'https://rsssfbrasil.com/tablesae/br2015l3.htm',
 'D16_rsssf.html':'https://www.rsssfbrasil.com/tablesae/br2016l4.htm',
 'C16_rsssf.html':'https://rsssfbrasil.com/tablesae/br2016l3.htm',
 'B15_ato_espelho.html':'https://soesporte.com.br/resultado-oficial-do-brasileiro-serie-b-2015/',
 'C15_ato_espelho.html':'https://soesporte.com.br/cbf-homologa-o-resultado-final-a-serie-c/',
 'C16_cbf_macae_mogi.html':'https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-c/2016/macae-x-mogi-mirim/806849',
 'D16_cbf_caxias.html':'https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-a/2016/inter-de-lages-x-caxias/807660'}
for r in rows:
 r['catalogue_id']={('ABC','RN'):'abc_rn',('Boa','MG'):'boa_esporte',('Madureira','RJ'):'madureira'}.get((r['club'],r['uf']))
 r['status']='candidate_only'
result=json.dumps({'scope':'eight candidate descents, no internal acceptance and no score; official CBF statement of descents, regulations and tables from independent archive and republished homologation; destination RSSSF group or league table, partial direct CBF match evidence only','sources':{k:{'url':u,'sha256':hashfile(k)} for k,u in sourcefiles.items()},'rows':rows,'gate':'five identities absent from current catalogue; both lots require four recognised clubs in current audit; original CBF final tables and direct destination records for remaining clubs not retrieved'},ensure_ascii=False,indent=2)+'\n'
expected=pathlib.Path(sys.argv[2]) if len(sys.argv)>2 else R/'receipt.json'
assert result==expected.read_text(encoding='utf-8'), 'Recibo ou bytes de origem divergentes'
print('PASS 8 source-matched rows, 8 destination memberships in independent archive, 2 rules, 8 distinct identities by name/UF, 3 IDs in existing catalogue; no promotion.')
