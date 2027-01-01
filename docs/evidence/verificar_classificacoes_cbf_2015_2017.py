"""Verificação reproduzível das páginas oficiais CBF preservadas no Internet Archive.

Sem ingestão de dados no IGFB. Nenhuma classificação é reconstruída por placares:
as linhas vêm da tabela publicada pela entidade organizadora. Os dados extraídos
são exclusivamente competição, clube, posição, métricas e partidas.
"""
import argparse
import hashlib
import json
import re
import unicodedata
from html.parser import HTMLParser
from pathlib import Path

HOST = 'http://www.cbf.com.br:80/competicoes/'
SOURCES = {
    'b2015a': ('classificacao-b-20151205220400.html', '20151205220400', 'b', 2015, '', '4e58161478f77071c19e7dfac78c1080f4589f0134efbb173ba5b1ed8484ff89'),
    'b2015b': ('classificacao-b-20151229235013.html', '20151229235013', 'b', 2015, '', 'b0e3b957a7182ad9274fe4c7926506b0654d06e2f4cb3543cbd1bca93ee63943'),
    'c2015': ('classificacao-c-20151215030149-fase-1013.html', '20151215030149', 'c', 2015, '?fase=1013', 'ae3a8eb56e7292966883dfda25f13489af04478db27b5000ee597e6908d31ae8'),
    'b2016': ('classificacao-b2016-20161207152408.html', '20161207152408', 'b', 2016, '?', '6490da32d85f8a98e103fa6e6b8750d82f1dc88c797ef894d93809e736264b6f'),
    'c2016': ('classificacao-c2016-20161129192516.html', '20161129192516', 'c', 2016, '?fase=1086', 'adb3b5db4847cc99f7ad341a0d38f9ca7165dd50870f2b8542bff49571b425f6'),
    'b2017': ('classificacao-b2017-20180114021155.html', '20180114021155', 'b', 2017, '', '52428d4761070c8985652a27306e3ae2adfae33241e6de497fb64ac0e754e36a'),
    'c2017': ('classificacao-c2017-20170922233035.html', '20170922233035', 'c', 2017, '?fase=1149', 'd6de144308ddee5f59fcbce110bd11a381e8b273afcffa782d73351312005498'),
}
DESTINATION = ('tabela-d2016-20161124014340.html', '20161124014340',
               '8aa65b064025655c3eeee2f038138a970e31bb8f2437fe5a175244692878da49')
DCLUBS = ('Águia de Marabá - PA', 'Icasa - CE', 'Madureira - RJ', 'Caxias - RS')
CDEST = ('Macaé - RJ','Abc - RN','Boa - MG','Mogi Mirim - SP *')
def require(v, reason):
    if not v:
        raise ValueError(reason)
def norm(s):
    return ' '.join(''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn').casefold().replace('*','').replace('/',' - ').split())
def digest(b):
    return hashlib.sha256(b).hexdigest()

class Tables(HTMLParser):
    """Only reads the first-level data tables; ignores auxiliary match/player tables."""
    def __init__(self, mode):
        super().__init__(convert_charrefs=True)
        self.mode=mode;self.depth=0;self.active=False;self.tables=[];self.groups=[]
        self.row=None;self.cell=None;self.head=None;self.last_group=None
        self.title=[];self.in_title=False;self.text=[]
    def handle_starttag(self,tag,attrs):
        at=dict(attrs)
        if tag=='title':self.in_title=True
        if tag=='h4':self.head=[]
        if tag=='table':
            self.depth+=1
            if self.depth==1 and ((self.mode=='standings' and 'table-standings' in at.get('class','').split()) or (self.mode=='schedule' and not self.tables)):
                self.active=True;self.tables.append([]);self.groups.append(self.last_group)
        if self.active and self.depth==1:
            if tag=='tr':self.row=[]
            if tag in ('td','th') and self.row is not None:self.cell=[]
    def handle_endtag(self,tag):
        if tag=='title':self.in_title=False
        if tag=='h4' and self.head is not None:
            h=' '.join(''.join(self.head).split())
            if h.startswith('GRUPO '):self.last_group=h.split()[-1]
            self.head=None
        if self.active and self.depth==1:
            if tag in ('td','th') and self.cell is not None:
                self.row.append(' '.join(''.join(self.cell).split()));self.cell=None
            if tag=='tr' and self.row is not None:
                self.tables[-1].append(self.row);self.row=None
        if tag=='table':
            if self.depth==1:self.active=False
            self.depth-=1
    def handle_data(self,data):
        if self.in_title:self.title.append(data)
        if self.head is not None:self.head.append(data)
        if self.active and self.depth==1 and self.cell is not None:self.cell.append(data)
        if '133/2016' in data:self.text.append(' '.join(data.split()))

def parse_standings(raw, serie, year):
    t=Tables('standings');t.feed(raw.decode('utf-8',errors='replace'))
    title=''.join(t.title)
    require(f'Série {serie.upper()} {year}' in title and title.startswith('Classificação'), 'wrong original classification')
    expected_groups=[None] if serie=='b' else ['A','B']
    require(t.groups==expected_groups,'unexpected group labels')
    out=[]
    for group,table in zip(t.groups,t.tables):
        for row in table:
            if not row or not re.fullmatch(r'\d+º',row[0]):continue
            require(len(row)==18,'wrong classification column count')
            out.append({'group':group,'position':int(row[0][:-1]),'club_uf':row[2],'values':list(map(int,row[3:10]))})
    require(len(out)==20,'not 20 standings')
    return out,t.text

def parse_d2016(raw):
    t=Tables('schedule');t.feed(raw.decode('utf-8',errors='replace'))
    require('Tabela' in ''.join(t.title) and 'Série D 2016' in ''.join(t.title),'wrong destination')
    res=[]
    for row in t.tables[0]:
        if len(row)<8 or row[1]!='1a Fase' or not set([row[5],row[7]])&set(DCLUBS):continue
        require(re.fullmatch(r'\d+ x \d+',row[6]),'unplayed destination game')
        res.append({'number':int(row[0]),'group':row[2],'round':int(row[3]),'date':row[4].split(' - ')[0],'home':row[5],'away':row[7],'score':list(map(int,row[6].split(' x ')))})
    return res

def source_meta(k):
    name,stamp,serie,year,query,sha=SOURCES[k]
    host='https://www.cbf.com.br/competicoes/' if k=='b2017' else HOST
    return {'file':name,'archive_url':f'https://web.archive.org/web/{stamp}id_/{host}brasileiro-serie-{serie}/classificacao/{year}{query}','sha256':sha,'timestamp':stamp}

def verify(receipt,candidates):
    require(receipt['accepted_results']==0 and receipt['origin_tables_verified']==6,'scope changed')
    rows=receipt['standings'];require(set(rows)==set(SOURCES),'missing original standings')
    require(receipt['sources']=={k:source_meta(k) for k in SOURCES},'source or hash changed')
    for k,table in rows.items():
        groups=[None] if k.startswith('b') else ['A','B']
        require(len(table)==20 and len({norm(r['club_uf']) for r in table})==20,'duplicate or missing club')
        for g in groups:
            rr=[r for r in table if r['group']==g]
            n=20 if g is None else 10
            require([r['position'] for r in rr]==list(range(1,n+1)), 'positions or groups incorrect')
            require(sum(r['values'][5] for r in rr)==sum(r['values'][6] for r in rr),'goals imbalance')
            for r in rr:
                p,j,w,d,l,gf,ga=r['values']
                require(j==(38 if g is None else 18) and j==w+d+l,'incomplete schedule')
                adjustment=-4 if k=='c2016' and norm(r['club_uf'])=='mogi mirim - sp' else 0
                require(p==3*w+d+adjustment,'unexplained points adjustment')
    require(rows['b2015a']==rows['b2015b'],'two official snapshots disagree')
    for c in candidates['rows']:
        k='b2015a' if c['competition']=='relegation_b_c' else 'c2015'
        actual=[r for r in rows[k] if r['group']==c.get('group') and r['position']==c['position']]
        require(len(actual)==1 and norm(actual[0]['club_uf'])==norm(c['club']+' - '+c['uf']) and actual[0]['values']==c['values'],'2015 candidate does not match official row')
    require(len(candidates['rows'])==8,'candidate count')
    for exp in receipt['prior_candidates_2016_2017']:
        actual=[r for r in rows[exp['table']] if r['group']==exp['group'] and r['position']==exp['position']]
        require(len(actual)==1 and norm(actual[0]['club_uf'])==norm(exp['club_uf']) and actual[0]['values']==exp['values'],'prior candidate not confirmed')
    require(len(receipt['prior_candidates_2016_2017'])==16 and len({(e['table'],e['group'],e['position']) for e in receipt['prior_candidates_2016_2017']})==16,'2016/2017 candidate count')
    require(receipt['d2016_destination_source']=={'file':DESTINATION[0],'archive_url':f'https://web.archive.org/web/{DESTINATION[1]}id_/{HOST}brasileiro-serie-d/tabela/2016?','sha256':DESTINATION[2]},'destination source changed')
    require('133/2016' in receipt['c2016_mogi_official_note'] and '19/09/2016' in receipt['c2016_mogi_official_note'] and '04 pontos' in receipt['c2016_mogi_official_note'],'missing CBF official sanction note')
    require(all(len([r for r in rows['c2016'] if norm(r['club_uf'])==norm(n) and r['values'][1]==18])==1 for n in CDEST),'2015 B destination not verified')
    games=receipt['d2016_destination_matches']
    require(len(games)==24 and len({g['number'] for g in games})==24,'missing or duplicate destination games')
    for c in DCLUBS:
        g=[m for m in games if c in (m['home'],m['away'])]
        require(len(g)==6 and sorted(m['round'] for m in g)==list(range(1,7)) and len({m['group'] for m in g})==1,'missing destination participation')
    return True

def replay(directory, receipt, candidates):
    for k,v in SOURCES.items():
        raw=(directory/v[0]).read_bytes();require(digest(raw)==v[5],'archive hash mismatch: '+k)
        rows,note=parse_standings(raw,v[2],v[3]);require(rows==receipt['standings'][k],'normalized original mismatch')
        if k=='c2016':require(note==[receipt['c2016_mogi_official_note']],'sanction note mismatch')
    raw=(directory/DESTINATION[0]).read_bytes();require(digest(raw)==DESTINATION[2],'destination hash mismatch')
    require(parse_d2016(raw)==receipt['d2016_destination_matches'],'destination match mismatch')
    return verify(receipt,candidates)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('receipt',type=Path);p.add_argument('candidates',type=Path);a=p.parse_args()
    replay(a.directory,json.loads(a.receipt.read_text()),json.loads(a.candidates.read_text()))
    print('OK: 6 original classifications, 7 snapshots, 24 historical descent candidates, 8 destinations 2015 verified, 0 accepted')
