"""Internal documentary acceptance of complete B→C and C→D lots, 2016–17."""
from hashlib import sha256
import html
import json
from pathlib import Path
import re
import unicodedata

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .serie_c_descent_2018_acceptance import Rows

ROOT=Path(__file__).resolve().parents[1]
ARCHIVE = {
    'b2016': ('rsssf-serie-b-2016-original','https://rsssf.org/tablesb/braz2016.html','6972d5e8dfd30532d22166df9cd44cbf6e20590097e6543d708f763ecbb29dbf'),
    'c2016': ('rsssf-serie-c-2016-original','https://rsssfbrasil.com/tablesae/br2016l3.htm','a58ce88c4ff8c5f85e323a427a0242b52a8bb7de27bb0977168ee4f69430af47'),
    'b2017': ('rsssf-serie-b-2017-original','https://rsssfbrasil.com/tablesae/br2017l2.htm','3c190f72846a737b0400d52da8fd1a1cc9411cecfe4c8872c13b9c368067384d'),
    'c2017': ('rsssf-serie-c-2017-original','https://rsssfbrasil.com/tablesae/br2017l3.htm','0b27904b4e286d6bb80d649f9ccd2895fda89bf53f976671bec65f0a9a479a18'),
}
RECEIPTS = {
    'classificacoes-cbf-2015-2017-recibo.json':'0d966c5ec69df5468cbb264e32892275a25907c8debd65fa2c7d5211b9137b17',
    'destinos-cbf-2016-2017.json':'63bc00aa99ac90287d60c0176116dad4ac2649b01b507f86e51fd43c53062341',
    'descensos-2016-2017-regras-identidades.json':'5080f959de604b78bc248b108424d347f8b40c22af3776ba838a42db4b3e9f8e',
    'serie-b-2016-cbf-replay.json':'d372fdea592ba1bb2c4a9bec39f0fffaefafc4e7fba06677036ba1d9df6a3744',
    'serie-c-2016-cbf-replay.json':'d4ed21758037249ff31b7723faaee2b2513d258f7c61ba55e1d2e382f90b4bcb',
    'serie-b-2017-cbf-replay.json':'73fc4c1b20232cf928cd307af4e42f399d62e36a2ba86abd64df4409b07e4d12',
    'serie-c-descensos-2017-recibo.json':'3bca834b6d722b3e3c27d60232b714f6b73a0091e046b0f55804d9c95e24cdc1',
}
# origin/group/position/organizer label/independent label/UF/canonical ID/CBF registration
CLUBS = (
 ('b2016',None,17,'Joinville - SC','Joinville','SC','joinville',20076),
 ('b2016',None,18,'Tupi - MG','Tupi','MG','tupi_mg',20219),
 ('b2016',None,19,'Bragantino - SP','Bragantino','SP','bragantino',20007),
 ('b2016',None,20,'Sampaio Correa - MA','Sampaio Corrêa','MA','sampaio_correa_ma',20056),
 ('c2016','A',9,'América - RN','América/RN','RN','america_rn',20030),
 ('c2016','A',10,'Ríver - PI','River/PI','PI','river_pi',20077),
 ('c2016','B',9,'Portuguesa - SP','Portuguesa/SP','SP','portuguesa',20009),
 ('c2016','B',10,'Guaratinguetá - SP','Guaratinguetá/SP','SP','guaratingueta',21791),
 ('b2017',None,17,'Luverdense - MT','Luverdense/MT','MT','luverdense',21725),
 ('b2017',None,18,'Santa Cruz - PE','Santa Cruz/PE','PE','santa_cruz',20039),
 ('b2017',None,19,'Abc - RN','ABC/RN','RN','abc_rn',20042),
 ('b2017',None,20,'Náutico - PE','Náutico/PE','PE','nautico',20023),
 ('c2017','A',9,'Moto Club - MA','Moto Club/MA','MA','moto_club',20029),
 ('c2017','A',10,'Asa - AL','ASA/AL','AL','asa',20108),
 ('c2017','B',9,'Macaé - RJ','Macaé/RJ','RJ','macae_efc',20804),
 ('c2017','B',10,'Mogi Mirim - SP','Mogi Mirim/SP','SP','mogi_mirim',20221),
)
IDS = {s:frozenset(r[6] for r in CLUBS if r[0]==s) for s in ARCHIVE}
NEW=frozenset({'river_pi','guaratingueta','moto_club','asa'})
RULES = {'b2016':(10,8),'c2016':(17,9),'b2017':(11,8),'c2017':(18,9)}
WITHDRAWAL="Ituano/SP substitui o Guaratinguetá/SP, rebaixado na Série C/2016, que desistiu de disputar a Série D de 2017."
D2017_LABELS = {'america_rn':'América de Natal - RN','river_pi':'Ríver - PI','portuguesa':'Portuguesa - SP','guaratingueta':'Guaratinguetá - SP','ituano':'Ituano - SP'}

def require(c,m):
    if not c:raise ValueError(m)

def norm(s):
    return ' '.join(''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn').casefold().split())

def exact_source(s):
    return re.fullmatch(r'[0-9a-f]{64}',s.get('sha256','')) and s.get('url','').startswith('https://')

def read_archive(raw, key):
    require(sha256(raw).hexdigest()==ARCHIVE[key][2],'Hash RSSSF divergente')
    try:t=raw.decode('utf-8')
    except UnicodeDecodeError:t=raw.decode('latin-1')
    require('You are free to copy' in t and ('RSSSF Brazil' in t or 'RSSSF Brazil' in html.unescape(t)), 'Atribuição e permissão RSSSF ausentes')
    return t

def rsssf_rows(text,key,group,pos,label):
    if key=='b2016':
        t=html.unescape(re.sub('<[^>]+>',' ',text))
        rows=re.findall(rf'^\s*{pos}\.{re.escape(label)}\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-(\d+)\s+(\d+)\s+(?:\[[RP]\]\s+)?Relegated',t,re.M)
        distinct=set(tuple(map(int,r)) for r in rows)
        require(len(distinct)==1,'Linha RSSSF B2016 faltante ou conflitante')
        j,v,e,d,gf,ga,p=next(iter(distinct));return [p,j,v,e,d,gf,ga]
    p=Rows();p.feed(text);p.close();rows=p.rows
    if group:
        start=rows.index([f'Group {group}'])
        end=next((i for i,r in enumerate(rows[start+1:],start+1) if len(r)==1 and re.fullmatch(r'Group [A-Z]',r[0])),None)
        rows=rows[start:end]
    selected=[r for r in rows if len(r)>=9 and r[0]==str(pos) and r[1]==label]
    require(len(selected)==1,'Linha RSSSF não coincide com grupo, posição, clube')
    return list(map(int,selected[0][2:9]))

def verify_destination(key,label,cid,cbf,dest,official):
    if key=='b2016':
        require(dest['c2017']['source']==official['sources']['c2017'],'Fonte C2017 divergente')
        rows=[r for r in dest['c2017']['rows'] if r['club_uf']==label and r['values'][1]==18]
        require(len(rows)==1 and rows[0] in official['standings']['c2017'],'Presença C2017 ausente')
    elif key=='c2016':
        d=dest['d2017']; require(d['sha256']=='1ca1b601fb744b4e8f99373cc8e8d426f7127dbeb86f9a520a9329e4dc7b2b2d' and d['source']=='https://web.archive.org/web/20170903134928id_/http://www.cbf.com.br:80/competicoes/brasileiro-serie-d/tabela/2017','Fonte D2017 divergente')
        require(set(d['games'])==set(D2017_LABELS),'Clubes D2017 divergentes')
        if cid=='guaratingueta':
            require(d['games'][cid]==[] and d['exception']=='Guaratinguetá relegated, withdrew; Ituano substitution not descent, REC D2017 p.20 note','Exceção de desistência ausente')
            cid='ituano' # only verify replacement; never produce a descent for Ituano
        g=d['games'][cid];n=D2017_LABELS[cid]
        require(len(g)==6 and sorted(m['round'] for m in g)==list(range(1,7)) and len({m['number'] for m in g})==6 and len({m['group'] for m in g})==1 and all(n in (m['home'],m['away']) for m in g),'Presença D2017 divergente')
    elif key=='b2017':
        d=dest['c2018'];require(d['url']=='https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-c/2018/1222' and d['sha256']=='2811e06c6180abe3c12e1a591c48c75137670b471548fbd6216e4ea7bcdb22e4','Fonte C2018 divergente')
        rows=[r for r in d['rows'] if r['links']==[f'/futebol-brasileiro/times/campeonato-brasileiro/serie-c/2018/1222/{cbf}']]
        require(len(rows)==1 and rows[0]['row'][2]=='18' and norm(rows[0]['row'][0]).endswith(norm(label.split(' - ')[0])),'Presença C2018 ausente')
    elif key=='c2017':
        g=[x for x in dest['d2018'] if x['cbf_id']==cbf]
        require(len(g)==6 and sorted(m['round'] for m in g)==list(range(1,7)) and len({m['match_id'] for m in g})==6,'Presença D2018 ausente')
        require(all(exact_source(m) and m['url'].endswith('/'+str(m['match_id'])) and '/serie-d/2018/' in m['url'] and len(m['teams'])==2 and cbf in {x[0] for x in m['teams']} and len(m['score'])==2 and all(type(z)==int and z>=0 for z in m['score']) for m in g),'Partida oficial de destino divergente')

def reconcile(official,dest,legal,b16,c16,b17,c17,catalogue,source_ids,raw_archives):
    require(official['origin_tables_verified']==6 and official['accepted_results']==0,'Recibo da classificação alterado')
    require(set(legal['rules'])==set(RULES) and all((r['article'],r['page'])==RULES[k] and exact_source(r) for k,r in legal['rules'].items()),'Regra de descenso divergente')
    w=legal['withdrawal'];require(w['club']=='Guaratinguetá - SP' and w['cbf_id']==21791 and w['destination_games']==0 and w['replacement']=='Ituano - SP' and w['replacement_games']==6 and w['rule_note']['page']==20 and w['rule_note']['anchor']==WITHDRAWAL and exact_source(w['rule_note']),'Exceção oficial não comprovada')
    identities={x['id']:x for x in legal['identities']}
    require(set(identities)==NEW and len(legal['identities'])==4,'Identidades incompletas')
    require(identities['moto_club']['prior_scoped_keys']==['moto_club','moto_club_ma'],'Escopos históricos de Moto Club divergem')
    require(len(b16['matches'])==380 and len(c16['matches'])==180 and len(b17['fixtures'])==380 and len(c17['matches'])==180,'Replays da origem incompletos')
    texts={k:read_archive(raw_archives[k],k) for k in ARCHIVE}
    require(len(dest['c2017']['rows'])==4 and len(dest['c2018']['rows'])==4 and len(dest['d2018'])==24 and len({x['match_id'] for x in dest['d2018']})==24,'Lotes de destino incompletos')
    result={k:[] for k in ARCHIVE}
    for key,group,pos,label,independent,uf,cid,cbf in CLUBS:
        require(catalogue.get(cid,{}).get('state')==uf,'Clube canônico ausente ou UF divergente')
        if cid in NEW:
            ident=identities[cid];c=catalogue[cid];sid='federacao-descenso-2016-2017-'+cid
            require((ident['label'],ident['uf'],ident['cbf_id'],ident['official_name'],ident['city'])==(label,uf,cbf,c.get('official_name'),c.get('city')) and exact_source(ident) and sid in c.get('identity_source_ids',[]) and source_ids.get(sid)==ident['url'],'Identidade federativa divergente')
        orig=[r for r in official['standings'][key] if r['group']==group and r['position']==pos]
        require(len(orig)==1 and orig[0]['club_uf']==label,'Linha originária CBF não coincide')
        v=orig[0]['values'];require(v==rsssf_rows(texts[key],key,group,pos,independent),'Sete métricas independentes divergem')
        p,j,win,draw,loss,gf,ga=v;require(j==win+draw+loss==(38 if key.startswith('b') else 18) and p==3*win+draw,'Campanha da origem inválida')
        if key=='b2016':
            r=b16['standings'][pos-1];require(r['position']==pos and r['cbf_id']==cbf and r['values']==v,'Replay B2016 diverge')
        elif key=='c2016':
            require(c16['candidate_cbf_ids'].get(independent)==cbf,'Identidade CBF C2016 diverge')
        elif key=='b2017':
            r=b17['standings'][pos-1];require(r['position']==pos and r['id']==cbf and r['values']==v,'Replay B2017 diverge')
        else:
            r=c17['standings'][group][pos-1];require(r['position']==pos and r['cbf_id']==cbf and r['values']==v,'Replay C2017 diverge')
        verify_destination(key,label,cid,cbf,dest,official)
        result[key].append(cid)
    require(all(frozenset(ids)==IDS[k] and len(ids)==4 for k,ids in result.items()),'Lote de quatro incompleto')
    require(all(len(set(result['b'+str(y)]+result['c'+str(y)]))==8 for y in (2016,2017)),'Descenso duplicado no ano')
    return result

def load_accepted_lower_2016_2017(root=ROOT):
    root=Path(root);docs=root/'docs/evidence';receipts=[]
    for name,digest in RECEIPTS.items():
        r=(docs/name).read_bytes();require(sha256(r).hexdigest()==digest,'Recibo alterado: '+name);receipts.append(json.loads(r))
    catalog=json.loads((root/'config/observatory.json').read_text())
    raw_archives={k:(docs/(v[0]+'.bin')).read_bytes() for k,v in ARCHIVE.items()}
    rows=reconcile(*receipts,{c['id']:c for c in catalog['clubs']},{s['id']:s['url'] for s in catalog['sources']},raw_archives)
    editions=[];evidence=[];decisions=[]
    for key,ids in rows.items():
        year=int(key[1:]);series=key[0];eid=('relegation_b_c' if series=='b' else 'relegation_c_d');edition=eid+':'+str(year)
        editions.append(Edition(edition,eid,year,'CBF','BR'));aid,url,digest=ARCHIVE[key];evidence.append(Evidence(aid,url,digest,'historical_archive'))
        for cid in ids:
            rationale='REC, classificação originária, arquivo independente e identidade/destino confrontados.'
            if cid=='guaratingueta':rationale+=' REC D2017 confirma descenso em 2016 e desistência posterior; substituto não rebaixado.'
            decisions.append(Decision(f'serie-{series}-descenso-{year}-{cid}-v1',edition,cid,'relegated',aid,'igfb:validacao-documental-v1','2027-01-01T05:04:00Z',rationale))
    return tuple(materialize_approved(decisions,editions,evidence,archive_root=docs))

def load_accepted_b_c_2016_2017(root=ROOT):
    return tuple(r for r in load_accepted_lower_2016_2017(root) if r.competition=='relegation_b_c')

def load_accepted_c_d_2016_2017(root=ROOT):
    return tuple(r for r in load_accepted_lower_2016_2017(root) if r.competition=='relegation_c_d')
