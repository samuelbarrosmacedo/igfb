"""Descensos C→D de 2019–2021. Somente auditoria interna, sem pontuação."""
import json
import re
from hashlib import sha256
from html import unescape
from pathlib import Path

from .decisions import Decision, materialize_approved
from .lower_division_descent_pilot import build_pilot
from .registry import Edition, Evidence

ROOT=Path(__file__).resolve().parents[1]
RECEIPT="docs/evidence/serie-c-descensos-2019-2021-recibos.json"
RECEIPT_DIGEST="940e6073bf071e26ca24187712aa9c0fc34b688c9b237a05109fd74ad224abd0"
CBF='https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro'
CASES={
 2019:[('A',9,'ABC','Abc','abc_rn','RN',20042,'A4'),('A',10,'Globo','Globo','globo_rn','RN',40377,'A3'),('B',9,'Luverdense','Luverdense','luverdense','MT',21725,None),('B',10,'Atlético Acreano','Atlético','atletico_acreano','AC',20381,'A1')],
 2020:[('A',9,'Treze','Treze','treze_pb','PB',20071,'A3'),('A',10,'Imperatriz','Imperatriz','imperatriz_ma','MA',20372,'A2'),('B',9,'São Bento','São Bento','sao_bento_sorocaba','SP',20110,'A7'),('B',10,'Boa Esporte','Boa','boa_esporte','MG',21926,'A6')],
 2021:[('A',9,'Jacuipense','Jacuipense','jacuipense','BA',35152,'A4'),('A',10,'Santa Cruz','Santa Cruz','santa_cruz','PE',20039,'A4'),('B',9,'Paraná','Paraná','parana','PR',20015,'A7'),('B',10,'Oeste','Oeste','oeste_sp','SP',21853,'A7')],
}
ORIGIN={2019:'2019/1277?documento=Regulamento',2020:'2020/1372',2021:'2021/1453'}
DEST={2019:('2020/1373?documento=Tabela+Detalhada','D2020.html'),2020:('2021/1452','D2021-phase.html'),2021:('2022/1570','D2022-phase.html')}
REC={
 2019:(5,'https://conteudo.cbf.com.br/cdn/201903/20190319165949_951.pdf#page=5'),
 2020:(6,'https://www.srgoool.com.br/downloads.php?id_anexo=1362#page=5'),
 2021:(6,'https://www.srgoool.com.br/downloads.php?id_anexo=1393#page=5'),
}
REVISED='https://fpfpara.com.br/images/blog/Tabela%20Revisada%20do%20Turno%20da%20Primeira%20Fase%20da%20S%C3%A9rie%20D.pdf'
REPLACED='https://ge.globo.com/pi/futebol/brasileirao-serie-d/noticia/serie-d-cbf-confirma-desistencia-de-tres-times-escolhe-substitutos-e-agenda-fase-preliminar-confira.ghtml'
RSSSF_INDEX='https://www.rsssfbrasil.com/tablesae/br234hist.htm'
BOLA='https://www.bolanaarea.com/serie_c_2019_fase1.htm'

def require(ok, message):
    if not ok:
        raise ValueError(message)


def archive_id(year):
    return 'rsssf-acessos-descensos-historico' if year==2019 else f'rsssf-serie-b-{year}-original'


def from_archive(year, raw):
    text=raw.decode('latin-1')
    require('You are free to copy' in text, 'Licença do acervo não reconhecida')
    if year==2019:
        require('Ricardo Pontes, Marcelo Leme de Arruda, RSSSF' in text, 'Autoria do índice não reconhecida')
        plain=unescape(re.sub('<[^>]*>','',text))
        marker='2019    Brusque FC (Brusque, SC)'
        require(plain.count(marker)==1,'Índice histórico sem bloco inequívoco')
        lines=plain[plain.index(marker):].splitlines()[:4]
        names=('ABC FC (Natal, RN)','Globo FC (Ceará-Mirim, RN)','Luverdense EC (Lucas do Rio Verde, MT)','Atlético Acreano (Rio Branco, AC)')
        require(len(lines)==4 and all(x.endswith(n) for x,n in zip(lines,names,strict=True)),'Descensos de 2019 ausentes do índice')
        return None # O índice não traz números. O recibo compara CBF com Bola n@ Área.
    require('Author: RSSSF Brazil' in text, 'Autoria não reconhecida')
    head='<h4><a name="sc">Série C</a></h4>'
    require(text.count(head)==1,'Seção Série C ambígua')
    phase=text.split(head,1)[1].split('Group C',1)[0]
    pattern=r'^\s*(9|10)\.([^\d]+?)\s+(18)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*-\s*(\d+)\s+(\d+)\s+(?:\[[RP]\]\s+)?Relegated'
    group=None; rows=[]
    for line in phase.splitlines():
        if re.fullmatch(r'Group [AB]',line.strip()):
            group=line.strip()[-1]
        m=re.match(pattern,line)
        if m:
            pos,label,j,w,d,l,gf,ga,points=m.groups()
            rows.append((group,int(pos),label,list(map(int,(points,j,w,d,l,gf,ga)))))
    require([x[:2] for x in rows]==[('A',9),('A',10),('B',9),('B',10)],'O acervo exige 9/10 por grupo')
    return rows


def reconcile(s, raw, pilot, catalogue):
    y=s['year']; cases=CASES[y]; rule=s['rule']; arc=s['archive_url']; dphase,_=DEST[y]
    require((s['source_table'],s['next_table'])==(f'{CBF}/serie-c/'+ORIGIN[y],f'{CBF}/serie-d/'+dphase),'Edição ou fase CBF divergente')
    require((rule['article'],rule['page'],rule['url'])==(REC[y][0],5,REC[y][1]),'REC divergente')
    require(all(re.fullmatch('[a-f0-9]{64}',x) for x in (s['source_sha256'],s['next_sha256'],rule['sha256'])),'Hash de procedência inválido')
    require(arc==(RSSSF_INDEX if y==2019 else f'https://rsssf.org/tablesb/braz{y}.html') and s['archive_sha256']==sha256(raw).hexdigest(),'Evidência de acervo divergente')
    observed=from_archive(y,raw)
    require(len(s['rows'])==len(pilot)==4,'O ano não tem quatro descensos documentais')
    if y==2019:
        numeric=s['numeric_confirmation']; wd=s['withdrawal']
        require(numeric['url']==BOLA and re.fullmatch('[a-f0-9]{64}',numeric['sha256']),'Conferência numérica independente ausente')
        require((wd['origin_id'],wd['played_in_destination'],wd['replacement_id'],wd['replacement_group'],wd['replacement_is_relegated'],wd['confirmed_in_revised_table'],wd['announcement'])==
                (21725,False,35103,'A2',False,REVISED,REPLACED),'A desistência não é presença e a vaga não rebaixa o Sinop')
        require(wd['revised_table_sha256']=='f4c948b8d9579cb8aa2ad03e911efffc11ccefdc74e190eb5d9892fb0971a8c5','Tabela revisada de destino divergente')
    else:
        require('withdrawal' not in s and 'numeric_confirmation' not in s,'Recibo de desistência em ano incorreto')
    confirmed=[]
    for i,((group,pos,label,cbf_name,cid,uf,number,target), row, p) in enumerate(zip(cases,s['rows'],pilot,strict=True)):
        require((row['group'],row['position'],row['club'],row['cbf_label'],row['club_id'],row['uf'],row['cbf_id'],row['destination_group'],row['destination_games'])==
                (group,pos,label,cbf_name,cid,uf,number,target,14 if target else None),f'Identidade ou presença divergente: {label}')
        pts,j,w,d,l,_,_=row['stats']
        require(j==18 and w+d+l==j and 3*w+d==pts,'Campos numéricos incompatíveis')
        require(y==2019 or observed[i]==(group,pos,label,row['stats']),f'Classificação histórica divergente: {label}')
        require((p['group'],p['position'],p['points'],p['club'],p['uf'],p['destination_year'],p['phase'],p['table'],p['regulation'],p['regulation_sha256'])==
                (group,pos,pts,label,uf,y+1,'primeira fase',s['source_table'],rule['url'],rule['sha256']),f'Piloto de origem divergente: {label}')
        require(catalogue.get(cid)==uf,'Ficha editorial ausente ou UF errada')
        if target is None:
            require(p['presence'] is None and p['destination_status']=='withdrawn_before_play' and p['replacement_club']=='Sinop','Não converter vaga de destino em presença')
        elif label=='Imperatriz':
            require('/1452/20372?' in p['presence'] and '20029' not in p['presence'],'O ID 20029 é Moto Club, não Imperatriz')
        confirmed.append(cid)
    return confirmed


def load_accepted_c_d_2019_2021(root=ROOT):
    root=Path(root)
    payload=(root/RECEIPT).read_bytes()
    require(sha256(payload).hexdigest()==RECEIPT_DIGEST,'Recibo alterado')
    doc=json.loads(payload)
    require(doc['status']=='observed_not_accepted' and [s['year'] for s in doc['seasons']]==list(CASES),'Lote incorreto')
    catalogue={x['id']:x['state'] for x in json.loads((root/'config/observatory.json').read_text())['clubs']}
    forest=root/'docs/evidence';out=[]
    for s in doc['seasons']:
        year=s['year']; aid=archive_id(year); eid=f'relegation_c_d:{year}'
        ids=reconcile(s,(forest/f'{aid}.bin').read_bytes(),[p for p in build_pilot(year) if p['origin']=='C'],catalogue)
        src=Evidence(aid,s['archive_url'],s['archive_sha256'],'historical_archive')
        decisions=[Decision(f'serie-c-descenso-{year}-{cid}-v1',eid,cid,'relegated',aid,'igfb:validacao-documental-v1',
                    '2026-12-12T18:30:00Z','Classificação de origem documentada; desistência de destino não elimina o descenso nem transfere o resultado ao substituto.')
                   for cid in ids]
        out.extend(materialize_approved(decisions,[Edition(eid,'relegation_c_d',year,'CBF','BR')],[src],archive_root=forest))
    return tuple(out)
