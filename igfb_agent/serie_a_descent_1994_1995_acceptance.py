"""Aceite documental de quatro transições efetivas em 1994/95, sem pontos."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json
import re

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .serie_a_historical_placement_1997_1999 import ARCHIVE, _archive_lines

ROOT=Path(__file__).resolve().parents[1]
RECEIPT="docs/evidence/serie-a-descensos-1994-1995-recibos.json"
RECEIPT_DIGEST="b7f3bbcd24e8edbc8e6b18058ca28a2490d3281366806858eca457bd792d56d8"
RS='https://www.rsssfbrasil.com/tablesae/br'
RULE={
 1994:('https://www1.folha.uol.com.br/fsp/1994/9/26/esporte/3.html',None,'repescagem'),
 1995:('https://www1.folha.uol.com.br/fsp/1995/8/16/esporte/1.html',10,'duas_etapas_fase_inicial'),
}
PROOF={
 1994:'https://placar.com.br/revista/edicao-1100/pagina/76/',
 1995:'https://www1.folha.uol.com.br/fsp/esporte/fk1412200305.htm',
}
CLUBS={
 1994:{'Remo':('remo','PA',7,'A',3,10),'Náutico':('nautico','PE',8,'A',6,10)},
 1995:{'Paysandu':('paysandu','PA',23,'A',5,8),'União São João':('uniao_sao_joao_araras','SP',24,'C',2,8)},
}
def read_origin(y,a):
 lines=[' '.join(x.split()) for x in _archive_lines(a)]
 if y==1994:
  start=lines.index('Table',lines.index('Qualify (Repescagem)'))
  end=lines.index('Quarter-Finals',start)
 else:
  start=lines.index('Final Table')
  end=lines.index('Participants of the Supercopa could not participate in the Copa Conmebol',start)
 return lines[start+1:end]
def read_destination(b):
 lines=[' '.join(x.split()) for x in _archive_lines(b)]
 return lines[lines.index('First Phase'):lines.index('Second Phase')]
def rows_from(y,a,b):
 headline=read_origin(y,a)
 section=read_destination(b)
 re_a=r'^(\d+)\.(.*?) (\d+) (\d+) (\d+) (\d+) (\d+)-\s*(\d+) (\d+) Relegated$'
 listed=[m.groups() for x in headline if (m:=re.fullmatch(re_a,x))]
 if [x[1] for x in listed]!=list(CLUBS[y]): raise ValueError('Clube ou fase de origem diverge')
 result=[]
 for p,name,j,w,d,l,gf,ga,pts in listed:
  cid,uf,pos,grp,bpos,bgames=CLUBS[y][name]
  if not (int(p)==pos and (int(j)==(14 if y==1994 else 23)) and int(w)+int(d)+int(l)==int(j)):
   raise ValueError('Posição, fase ou número de jogos diverge')
  if int(pts)!=(2 if y==1994 else 3)*int(w)+int(d): raise ValueError('Regra de pontos da fase diverge')
  hits=[];group=None
  for line in section:
   if re.fullmatch(r'Group [A-E]',line):group=line[-1]
   if re.match(rf'^\d+\.{re.escape(name)} {bgames} ',line):
    hits.append((group,line))
  if not (len(hits)==1 and hits[0][0]==grp and hits[0][1].startswith(f'{bpos}.')):
   raise ValueError('Presença no grupo da Série B diverge')
  result.append(dict(club_id=cid,uf=uf,name=name,origin_rank=pos,origin_stats=list(map(int,[pts,j,w,d,l,gf,ga])),next_group=grp,next_row=hits[0][1]))
 return result


def archive_id(y):
    return f"serie-a-descenso-{y}-fato-documental"

def reconcile(packet,a,b,catalogue):
    y=packet["year"]
    url,article,phase=RULE[y]; r=packet["regulation"]
    if (packet["phase"],r["report"],r["article"],r["original_directly_read"],packet["outcome"])!=(phase,url,article,False,PROOF[y]):
        raise ValueError("Regra, fase ou abrangência divergente")
    if not re.fullmatch(r"[a-f0-9]{64}",r["sha256"]):
        raise ValueError("Hash da fonte contemporânea inválido")
    if (packet["archive_a"],packet["archive_b"])!=(
       {"url":f"{RS}{y}.htm","sha256":sha256(a).hexdigest()},
       {"url":f"{RS}{y+1}l2.htm","sha256":sha256(b).hexdigest()}
    ):
        raise ValueError("Acervos de origem e destino divergentes")
    if not all("You are free to copy this document" in " ".join(_archive_lines(x)) for x in (a,b)):
        raise ValueError("Atribuição/licença do acervo ausente")
    result=rows_from(y,a,b)
    if packet["rows"]!=result or any(catalogue.get(row["club_id"])!=row["uf"] for row in result):
        raise ValueError("Posição ou ficha do descenso divergente")
    return [row["club_id"] for row in result]

def load_accepted_a_b_1994_1995(root=ROOT):
    root=Path(root); payload=(root/RECEIPT).read_bytes()
    if sha256(payload).hexdigest()!=RECEIPT_DIGEST:
        raise ValueError("Recibo alterado")
    doc=json.loads(payload); c={x["id"]:x["state"] for x in json.loads((root/"config/observatory.json").read_text())["clubs"]}
    if doc["status"]!="observed_not_accepted" or doc["scope"]!="effective_relegation_only" or [r["year"] for r in doc["seasons"]]!=[1994,1995]:
        raise ValueError("Escopo de aceite não reconhecido")
    accepted=[]
    with ZipFile(root/ARCHIVE) as ar, TemporaryDirectory(prefix="igfb-descenso-1994-1995-") as out:
        for packet in doc["seasons"]:
            y=packet["year"]; aid=archive_id(y); eid=f"relegation_a_b:{y}"
            a=ar.read(f"br{y}.bin")
            b=(root/f"docs/evidence/rsssf-serie-b-{y+1}-original.bin").read_bytes()
            ids=reconcile(packet,a,b,c)
            base=Path(out)
            (base/f"{aid}.bin").write_bytes(a)
            evidence=Evidence(aid,packet["archive_a"]["url"],packet["archive_a"]["sha256"],"historical_archive")
            ed=Edition(eid,"relegation_a_b",y,"CBF","BR")
            ds=[Decision(f"serie-a-descenso-{y}-{cid}-fato-v1",eid,cid,"relegated",aid,"igfb:validacao-documental-v1",
                         "2026-12-12T19:00:00Z","Classificação da fase aplicável e presença seguinte corroboradas, sem extrapolar regras nem pontuar ranking.")
                for cid in ids]
            accepted.extend(materialize_approved(ds,[ed],[evidence],archive_root=base))
    return tuple(accepted)
