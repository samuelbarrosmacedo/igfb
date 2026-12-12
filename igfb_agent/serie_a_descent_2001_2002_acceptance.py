"""Descensos efetivos da Série A de 2001 e 2002, sem pesos ou pontos."""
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
RECEIPT="docs/evidence/serie-a-descensos-2001-2002-recibos.json"
RECEIPT_DIGEST="c5e128563d9c2d37e0332c04569ba1e25a6b155171a69667adffe13621350724"
A_PREFIX='https://www.rsssfbrasil.com/tablesae/br'
FOLHA={
 2001:'https://www1.folha.uol.com.br/folha/esporte/2001-campeonato_brasileiro-classificacao.shtml',
 2002:'https://www1.folha.uol.com.br/folha/especial/2002/campeonatobrasileiro/classificacao.shtml',
}
REC={
 2001:('https://www.uol.com.br/esporte/futebol/brasileiro/2001/regulamento.htm','rec-2001-uol.html',None,'imprensa_contemporanea'),
 2002:('https://www.netvasco.com.br/futebol/brasileiro2002/regulamento.html','rec-2002-netvasco.html',15,'reproducao_do_regulamento_disponibilizado_pela_fpf'),
}
CASES={
 2001:{
  'Santa Cruz':('santa_cruz','PE','Santa Cruz','Santa Cruz',25,4),
  'América-MG':('america_mg','MG','América-MG','América-MG',26,6),
  'Botafogo-SP':('botafogo_sp','SP','Botafogo-SP','Botafogo-SP',27,22),
  'Sport Recife':('sport','PE','Sport Recife','Sport',28,2),
 },
 2002:{
  'Portuguesa':('portuguesa','SP','Portuguesa','Lusa',23,13),
  'Palmeiras':('palmeiras','SP','Palmeiras','Palmeiras',24,1),
  'Gama':('gama_df','DF','Gama','Gama',25,23),
  'Botafogo':('botafogo','RJ','Botafogo','Botafogo',26,2),
 },
}
def read_initial(raw):
 l=[' '.join(x.split()) for x in _archive_lines(raw)]
 start=l.index('Table',l.index('First Phase'))+1
 output={}
 for row in l[start:]:
  if row.startswith(('Round 1','(1)')):
   break
  m=re.fullmatch(r'(\d+)\.(.*?) (\d+) (\d+) (\d+) (\d+) (\d+)-(\d+) (\d+)(?: (.*))?',row)
  if m:
   p,n,j,w,d,lost,gf,ga,pts,qual=m.groups()
   if n in output:
    raise ValueError("Nome duplicado na primeira fase")
   output[n]=dict(rank=int(p),winners=int(w),draws=int(d),losers=int(lost),games=int(j),goals_for=int(gf),goals_against=int(ga),points=int(pts),status=qual)
 return output

def archive_id(y):
    return f"serie-a-original-{y}-descenso-documental"

def check(yes,message):
    if not yes:
        raise ValueError(message)

def reconcile(y,packet,a,b,catalogue):
    hint=CASES[y]; r=packet["regulation"]; source=packet["press"]
    check(packet["year"]==y and source["url"]==FOLHA[y],"Ano ou imprensa de origem incorretos")
    url,_,article,scope=REC[y]
    check((r["url"],r["article"],r["scope"])==(url,article,scope),"Norma ou tipo de fonte divergente")
    check(all(re.fullmatch("[0-9a-f]{64}",v) for v in (r["sha256"],source["sha256"])),"Hashes das fontes impressas inválidos")
    check((packet["origin_archive"],packet["destination_archive"])==(
        {"url":f"{A_PREFIX}{y}.htm","sha256":sha256(a).hexdigest()},
        {"url":f"{A_PREFIX}{y+1}l2.htm","sha256":sha256(b).hexdigest()}
    ),"Arquivos esportivos de origem/destino divergentes")
    check(all("You are free to copy this document" in " ".join(_archive_lines(p)) for p in (a,b)),"Atribuição de arquivo ausente")
    ra,rb=read_initial(a),read_initial(b)
    check(len(ra)==(28 if y==2001 else 26) and len(rb)==(26 if y==2001 else 24),"Primeiras fases incompletas")
    check(len(packet["rows"])==4,"O lote exige quatro clubes por edição")
    seen=[]
    for source_name,h,row in zip(hint.keys(),hint.values(),packet["rows"],strict=True):
        cid,uf,bname,_,a_rank,b_rank=h
        old,new=ra[source_name],rb[bname]
        diff={"goals_for":[31,33]} if (y,cid)==(2001,"santa_cruz") else {}
        corrected_gd=old["goals_for"]-old["goals_against"]+(2 if diff else 0)
        check(old["status"]=="Relegated" and old["rank"]==a_rank and new["rank"]==b_rank
              and catalogue.get(cid)==uf and row==dict(origin_name=source_name,destination_name=bname,club_id=cid,state=uf,
                    a=old,b=new,folha_goal_difference=corrected_gd,other_differences=diff),
              f"Resultado, identidade ou divergência não sustentados: {source_name}")
        seen.append(cid)
    return seen

def load_accepted_a_b_2001_2002(root=ROOT):
    root=Path(root); payload=(root/RECEIPT).read_bytes()
    check(sha256(payload).hexdigest()==RECEIPT_DIGEST,"Recibo alterado")
    doc=json.loads(payload);catalogue={r["id"]:r["state"] for r in json.loads((root/"config/observatory.json").read_text())["clubs"]}
    check(doc["status"]=="observed_not_accepted" and doc["scope"]=="effective_first_phase_relegation_only"
          and [r["year"] for r in doc["seasons"]]==list(CASES),"Conjunto de edições incorreto")
    out=[]
    with ZipFile(root/ARCHIVE) as z, TemporaryDirectory(prefix="igfb-descensos-2001-2002-") as d:
        p=Path(d)
        for row in doc["seasons"]:
            y=row["year"]; a=z.read(f"br{y}.bin"); b=(root/f"docs/evidence/rsssf-serie-b-{y+1}-original.bin").read_bytes()
            ids=reconcile(y,row,a,b,catalogue)
            aid=archive_id(y); eid=f"relegation_a_b:{y}"
            (p/f"{aid}.bin").write_bytes(a)
            src=Evidence(aid,row["origin_archive"]["url"],row["origin_archive"]["sha256"],"historical_archive")
            ed=Edition(eid,"relegation_a_b",y,"CBF","BR")
            ds=[Decision(f"serie-a-descenso-{y}-{cid}-documental-v1",eid,cid,"relegated",aid,"igfb:validacao-documental-v1",
                         "2026-12-12T19:00:00Z","Fato da transição efetiva, não homologa os números divergentes da campanha ou pontuação do IGFB.")
                for cid in ids]
            out.extend(materialize_approved(ds,[ed],[src],archive_root=p))
    return tuple(out)
