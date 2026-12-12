"""Reproduz oito descensos C→D de 2022–2023 para a auditoria interna."""
from hashlib import sha256
import json
from pathlib import Path
import re
from .decisions import Decision, materialize_approved
from .lower_division_descent_pilot import build_pilot
from .lower_division_identity_queue import build_registry_audit
from .registry import Edition, Evidence

ROOT=Path(__file__).resolve().parents[1]
RECEIPT="docs/evidence/serie-c-descensos-2022-2023-recibos.json"
RECEIPT_DIGEST="4a1fe1d5f10a3a7da76e507ddac2dfbab4da656b0cae89c40e3c1c0d1fab1f5a"

CASES={
    2022: {
        'Atlético/CE': ('Atlético Cearense','CE',35316,35316,'A2','Atlético Cearense'),
        'Brasil de Pelotas': ('Brasil de Pelotas','RS',20090,20090,'A8','Brasil'),
        'Ferroviário': ('Ferroviário','CE',20091,20091,'A2','Ferroviário'),
        'Campinense': ('Campinense','PB',20060,20060,'A3','Campinense'),
    },
    2023: {
        'Manaus': ('Manaus','AM',52844,52844,'A1','Manaus'),
        'América/RN': ('América','RN',20030,62025,'A3','America F.c. Saf'),
        'Altos': ('Altos','PI',53914,53914,'A2','Altos'),
        'Pouso Alegre': ('Pouso Alegre','MG',34519,34519,'A7','Pouso Alegre'),
    },
}
SAF='https://fnf.org.br/america-comunica-transferencia-do-controle-acionario-da-saf-para-hi-pe'

def require(condition, message):
    if not condition:
        raise ValueError(message)

def replay(doc, root=ROOT):
    require(doc['status']=='observed_not_accepted' and [s['year'] for s in doc['seasons']]==list(CASES),'Escopo alterado')
    audited=build_registry_audit()
    replayed={}
    for s in doc['seasons']:
        y=s['year']; cases=CASES[y]; rec=s['rule']
        require(s['phase']=='primeira_fase' and (rec['article'],rec['page'])==(6,5),'Fase ou regra incorreta')
        require(s['archive_author']=='RSSSF Brazil' and s['archive_url']==f'https://rsssf.org/tablesb/braz{y}.html','Acervo não atribuído')
        require(all(re.fullmatch('[a-f0-9]{64}',s[k]) for k in ('source_sha256','next_sha256','archive_sha256')),'Hash inválido')
        raw=(root/f'docs/evidence/rsssf-serie-b-{y}-original.bin').read_bytes()
        require(sha256(raw).hexdigest()==s['archive_sha256'],'Original compartilhado alterado')
        text=raw.decode('latin-1')
        require('Author: RSSSF Brazil' in text and 'You are free to copy' in text,'Licença não reconhecida')
        head='<h4><a name="sc">Série C</a></h4>'
        require(text.count(head)==1,'Seção do acervo ambígua')
        season=text.split(head,1)[1].split('<H2>About this document</H2>',1)[0]
        names='|'.join(re.escape(n) for n in cases)
        pat=rf'^(1[7-9]|20)\.({names})\s+(19)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*-\s*(\d+)\s+(\d+)\s+(?:\[[PR]\]\s+)?Relegated'
        rows=[[int(i),name,int(pts),*map(int,(j,v,e,d,gf,ga))] for i,name,j,v,e,d,gf,ga,pts in re.findall(pat,season,re.M)]
        require([r[0] for r in rows]==[17,18,19,20] and rows==s['rows'],'Posição ou números divergentes')
        if y==2023:
            require(s['america_rn_scope']==dict(institution_url=SAF,start=20030,end=62025,uf='RN',legal_equivalence=False,not_america_mg=True),'América-RN exige prova e separação jurídica')
        elif 'america_rn_scope' in s:
            raise ValueError('Prova da SAF está fora do ano')
        pilot=[p for p in build_pilot(y) if p['origin']=='C']
        links=[r for r in audited if r['origin']=='C' and r['year']==y]
        records=s['registries']
        require(len(pilot)==len(links)==len(records)==4,'Conjunto incompleto')
        p={row['club']:row for row in pilot}
        r={row['club']:row for row in links}
        d={row['archive_name']:row for row in records}
        for place,name,pts,*_ in rows:
            label,uf,start,end,group,dest=cases[name]
            a,b,c=p[label],r[label],d[name]
            require((a['event_year'],a['destination_year'],a['origin'],a['uf'],a['phase'],a['position'],a['points'])==(y,y+1,'C',uf,'primeira fase',place,pts),f'Fase ou posição do piloto divergente: {name}')
            require((a['table'],a['regulation'],a['article'],a['page'],a['regulation_sha256'])==(s['source_table'],rec['url'],6,5,rec['sha256']),f'Regra do piloto divergente: {name}')
            require((b['start'],b['end'],b['origin'],b['destination'],b['destination_table'],b['reference'],b['uf'])==(str(start),str(end),'C','D',s['next_table'],SAF if name=='América/RN' else None,uf),f'Cadastro do capítulo de identidade divergente: {name}')
            require((c['position'],c['cbf_start'],c['cbf_end'],c['destination_group'])==(place,start,end,group) and c['destination_label'].endswith(dest),f'Grupo ou presença divergentes: {name}')
        replayed[y]=[row[1] for row in rows]
    return replayed


CLUB_IDS={
 'Atlético/CE':'atletico_cearense','Brasil de Pelotas':'brasil_pelotas',
 'Ferroviário':'ferroviario_ce','Campinense':'campinense_pb',
 'Manaus':'manaus','América/RN':'america_rn','Altos':'altos','Pouso Alegre':'pouso_alegre',
}

def load_accepted_c_d_2022_2023(root=ROOT):
    root=Path(root)
    payload=(root/RECEIPT).read_bytes()
    require(sha256(payload).hexdigest()==RECEIPT_DIGEST,'Recibo foi alterado')
    doc=json.loads(payload)
    observed=replay(doc, root)
    catalogue={x['id']:x['state'] for x in json.loads((root/'config/observatory.json').read_text())['clubs']}
    results=[]
    for s in doc['seasons']:
        y=s['year']
        aid=f'rsssf-serie-b-{y}-original'
        eid=f'relegation_c_d:{y}'
        source=Evidence(aid,s['archive_url'],s['archive_sha256'],'historical_archive')
        ids=[CLUB_IDS[n] for n in observed[y]]
        require(len(set(ids))==4 and all(catalogue.get(CLUB_IDS[n])==CASES[y][n][1] for n in observed[y]),'Ficha e UF não conferem')
        decisions=[Decision(f'serie-c-descenso-{y}-{cid}-v1',eid,cid,'relegated',aid,'igfb:validacao-documental-v1',
                     '2026-12-12T18:00:00Z','Descenso da primeira fase confirmado na Série D seguinte, com vínculo esportivo no evento; não autoriza pontuação.')
                   for cid in ids]
        results.extend(materialize_approved(decisions,[Edition(eid,'relegation_c_d',y,'CBF','BR')],[source],archive_root=root/'docs/evidence'))
    return tuple(results)
