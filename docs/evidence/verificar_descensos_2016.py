"""Verificação documental B/C 2016; nenhum registro é homologado por este script."""
from collections import Counter
from pathlib import Path
from html import unescape
import hashlib
import json
import re
import subprocess
import sys

SOURCES = {
"fgf-b2016.html": ("https://www.fgf.esp.br/pt/noticias/view.php?q=18263","fefbbd040eb8bb6c6b18c627923adca24b9c74e955b85b62465a27d3a0b26927"),
"rec-b2016.pdf": ("https://www.srgoool.com.br/downloads.php?id_anexo=1188","bdeaa90868dd56b09a73c4115aa51f7a4acdd90e1fea97c0e3c7905ec922d1b6"),
"rec-c2016.pdf": ("https://www.srgoool.com.br/downloads.php?id_anexo=1190","371ee24158dd8b7cd876ef9b20ead2f5d7b3002687c02dec42e86f9ada6930cb"),
"rec-c2017.pdf": ("https://www.srgoool.com.br/downloads.php?id_anexo=1237","08c5d085da957a10f93ae7fd90ee730be315ddee6d2adac15e97207bf28b90f3"),
"rec-d2017.pdf": ("https://www.srgoool.com.br/downloads.php?id_anexo=1241","5f4ba7a705642d3975359b83b09e0e14229aad17e015477d5e1600e06673f205"),
"rsssf-b2016.html": ("https://rsssf.github.io/tables/braz2016.html","669f0a6a8b639131ff1376f5bd0de9e343d81caa7c53edd406f597d180d91ad5"),
"rsssf-c2016.html": ("https://rsssfbrasil.com/tablesae/br2016l3.htm","a58ce88c4ff8c5f85e323a427a0242b52a8bb7de27bb0977168ee4f69430af47"),
"rsssf-c2017.html": ("https://rsssfbrasil.com/tablesae/br2017l3.htm","0b27904b4e286d6bb80d649f9ccd2895fda89bf53f976671bec65f0a9a479a18"),
"rsssf-d2017.html": ("https://rsssfbrasil.com/tablesae/br2017l4.htm","019da1980261d561fc66d3956b9224841fadbbf8e57c70b174214ee26e72968d"),
"bola-b2016.html": ("https://www.bolanaarea.com/serie_b_2016.htm","0663dd5334dec1a06035ea4ce9d7603c544b2445b80fa3cf690b53479bb043c5"),
"bola-c2016a.html": ("https://www.bolanaarea.com/serie_c_2016_fase1-a.htm","424bd4f6a69d9a009fdf00877ce3244aa404d4c5e5bd98ea9362b367aba35e15"),
"bola-c2016b.html": ("https://www.bolanaarea.com/serie_c_2016_fase1-b.htm","9a520f2617f2d5bcec1ddfadc8bd1b216e2deac91688b2d7840b4677c3b2c94b"),
"fpf-guaratingueta.pdf": ("https://futebolpaulista.com.br/Repositorio/Competicao/Regulamento/116/116_636487584946601832.pdf","922d85e670d17bd7e4cbb7a747736f5d9a2de8369839821609b037269c8b0900"),
"ffp-river.html": ("https://www.ffp-pi.com.br/noticias/view.php?id=527","39b54d5a5832904eb4791a167795e5e1636512f8d970f376f621e8c1b8d16d15"),
}
B = [
("Joinville","SC","Joinville","JOINVILLE (SC)","Joinville Esporte Clube","joinville"),
("Tupi","MG","Tupi","TUPI (MG)","Tupi Football Club","tupi_mg"),
("Bragantino","SP","Bragantino","BRAGANTINO (SP)","Clube Atlético Bragantino","bragantino"),
("Sampaio Corrêa","MA","Sampaio Correa","SAMPAIO CORRÊA (MA)","Sampaio Corrêa Futebol Clube","sampaio_correa_ma"),
]
C = [
("A",9,"América/RN","AMÉRICA (RN)","América Futebol Clube","america_rn"),
("A",10,"River/PI","RÍVER (PI)","River Atlético Clube",None),
("B",9,"Portuguesa/SP","PORTUGUESA (SP)","Associação Portuguesa de Desportos","portuguesa"),
("B",10,"Guaratinguetá/SP","GUARATINGUETÁ (SP)","Guaratinguetá Futebol Ltda",None),
]
GROUPS = {
"A": "ABC/RN|América/RN|ASA/AL|Botafogo/PB|Confiança/SE|Cuiabá/MT|Fortaleza/CE|Remo/PA|River/PI|Salgueiro/PE".split("|"),
"B": "Boa Esporte/MG|Botafogo/SP|Guarani/SP|Guaratinguetá/SP|Juventude/RS|Macaé/RJ|Mogi Mirim/SP|Portuguesa/SP|Tombense/MG|Ypiranga/RS".split("|"),
}
# numbers: points, games, wins, draws, losses, goals for, against, goal difference
EXPECTED_B = [[40,38,9,13,16,32,42,-10],[33,38,8,9,21,40,56,-16],
              [32,38,8,8,22,30,54,-24],[27,38,5,12,21,29,57,-28]]
EXPECTED_C = [[20,18,5,5,8,17,23,-6],[13,18,2,7,9,13,26,-13],
              [14,18,4,2,12,13,26,-13],[4,18,1,1,16,13,55,-42]]

def require(x,msg):
    if not x: raise ValueError(msg)

def clean(t): return " ".join(unescape(re.sub(r"<[^>]*>"," ",t)).split())
def extract_rows(t):
    for m in re.finditer(r"<tr[^>]*>(.*?)</tr>",t,re.I|re.S):
        cells=[clean(x) for x in re.findall(r"<td[^>]*>(.*?)</td>",m.group(1),re.I|re.S)]
        if cells: yield cells

def bola(t, name, pos):
    rows=[r for r in extract_rows(t) if len(r)==10 and r[:2]==[f"{pos}º",name]]
    require(len(rows)==1,f"Bola na Área: linha ausente/duplicada {name}")
    return list(map(int,rows[0][2:]))

def first_phase_matches(t, end):
    section=t.split("First Phase",1)[1].split(end,1)[0]
    pat=r"^\s*([^\n\[\]<]+?/[^\s]+)\s+(\d+)\s*-\s*(\d+)\s+([^\n\[\]<]+?/[^\s]+)\s*$"
    return [[a.strip(),int(gf),int(ga),b.strip()] for a,gf,ga,b in re.findall(pat,section,re.M)]

def total(rows, club):
    n=Counter()
    for a,gf,ga,b in rows:
        if club not in (a,b):continue
        if b==club:gf,ga=ga,gf
        n.update({"j":1,"v":int(gf>ga),"e":int(gf==ga),"d":int(gf<ga),"gf":gf,"ga":ga})
    return [3*n["v"]+n["e"],n["j"],n["v"],n["e"],n["d"],n["gf"],n["ga"],n["gf"]-n["ga"]]

def validate_receipt(data):
    require(data["accepted_results"]==0 and not data["organizer_origin_table_verified"],"Promoção indevida")
    require(data["missing_catalogue_ids"]==["River/PI","Guaratinguetá/SP"],"Lacuna de catálogo omitida")
    require(data["sources"]=={f:{"url":url,"sha256":sha} for f,(url,sha) in SOURCES.items()},"Manifesto divergente")
    require(len(data["b_to_c"])==4 and len(data["c_to_d"])==4,"Lote incompleto")
    matches=data["c_2016_matches"]
    require(len(matches)==180 and len({(a,b) for a,_,_,b in matches})==180,"Partidas duplicadas/ausentes")
    for g,teams in GROUPS.items():
        require(all(sum(a==c or b==c for a,_,_,b in matches)==18 for c in teams),f"Fase incompleta {g}")
        require({(a,b) for a,_,_,b in matches if a in teams}=={(a,b) for a in teams for b in teams if a!=b},"Jogos fora dos grupos")
    for i,(name,uf,_,_,full,key) in enumerate(B):
        row=data["b_to_c"][i]
        require((row["name"],row["uf"],row["position"],row["full_name"],row["catalogue_id"])==(name,uf,17+i,full,key),"Identidade B divergente")
        require(row["rsssf"]==row["bola"]==EXPECTED_B[i],"Campanha B alternativa incorreta")
        fgf=EXPECTED_B[i].copy()
        if name=="Bragantino": fgf[6:]=[52,-22]
        require(row["fgf"]==fgf,"Conflito FGF não preservado")
        require(row["destination_matches"]==18 and row["destination_designation"]=="Série B","Origem/destino B divergente")
    for i,(g,pos,club,_,full,key) in enumerate(C):
        row=data["c_to_d"][i]
        require((row["group"],row["position"],row["club"],row["full_name"],row["catalogue_id"])==(g,pos,club,full,key),"Identidade C divergente")
        require(row["rsssf"]==row["bola"]==total(matches,club)==EXPECTED_C[i],"Campanha C divergente")
        candidate_set={c for c in GROUPS[g] if total(matches,c)[0]<=total(matches,club)[0]}
        require(candidate_set <= {x[2] for x in C if x[0]==g},"Corte de grupo divergente")
        if club=="Guaratinguetá/SP":
            require(row["destination_matches"]==0 and row["replacement"]=="Ituano/SP" and row["destination_designation"]=="withdrawal_after_relegation","Substituição não é descenso")
        else:
            require(row["destination_matches"]==6 and row["replacement"] is None and row["destination_designation"]=="Série C/2016","Destino C divergente")
    require(data["replacement_matches"]==6,"Substituto sem participação")
    require(total(matches,"Mogi Mirim/SP")[0]==22 and data["mogi_points"]=={"field":22,"reported_after_penalty":18,"official_decision_verified":False},"Sanção Mogi divergente")
    return True

def build(folder):
    catalogue=json.loads((folder/"observatory.json").read_text(encoding="utf-8"))["clubs"]
    by_id={c["id"]:c for c in catalogue}
    for name,uf,_,_,_,key in B:
        require(by_id[key]["state"]==uf,"Catálogo B divergente")
    for _,_,club,_,_,key in C:
        if key: require(by_id[key]["state"]==club.split("/")[1],"Catálogo C divergente")
    require(not any("guaratinguet" in c["name"].lower() or c["name"].lower().startswith(("river","ríver")) for c in catalogue),"Revisar lacuna de catálogo")
    text={}
    for filename,(_,sha) in SOURCES.items():
        path=folder/filename
        raw=path.read_bytes()
        require(hashlib.sha256(raw).hexdigest()==sha,f"Fonte alterada: {filename}")
        if path.suffix==".pdf":
            text[filename]=subprocess.check_output(["pdftotext","-layout",str(path),"-"],text=True)
        else:
            text[filename]=raw.decode("iso-8859-1" if filename.startswith("bola-") else "utf-8")
    require("classificados da Série B de 2016 descenderão para a Série C de 2017" in clean(text["rec-b2016.pdf"]),"REC B art.10 ausente")
    require("últimos colocados de cada um dos grupos A e B, ao final da primeira fase, sofrerão decesso para a Série D em 2017" in clean(text["rec-c2016.pdf"]),"REC C art.17 ausente")
    # Recorte A/B confirmado pelo Anexo B da C2016; diferenças de grafia preservadas.
    group_lines=text["rec-c2016.pdf"].split("ANEXO B – COMPOSIÇÃO DOS GRUPOS DA PRIMEIRA FASE",1)[1]
    for name in GROUPS["A"]+GROUPS["B"]:
        alias={"Boa Esporte/MG":"Boa/MG","River/PI":"Ríver/PI"}.get(name,name)
        require(alias in group_lines,"Identidade ausente do Anexo B: "+name)
    c2016=first_phase_matches(text["rsssf-c2016.html"],"Standings")
    c2017=first_phase_matches(text["rsssf-c2017.html"],"Standings")
    d2017=first_phase_matches(text["rsssf-d2017.html"],"Second Phase")
    b_rows=[];c_rows=[]
    for i,(name,uf,fgf_name,bola_name,full,key) in enumerate(B):
        pos=17+i
        fgf_lines=[clean(x) for x in text["fgf-b2016.html"].splitlines() if f"{pos}&ordm;" in x]
        f=[re.fullmatch(rf"{pos}º\s*{re.escape(fgf_name)} \(Rebaixado à Série C/2017\) ([-+\d ]+)",l) for l in fgf_lines]
        f=[m for m in f if m]
        require(len(f)==1,"Linha FGF ausente")
        fgf=list(map(int,f[0].group(1).split()))
        m=re.search(rf"^{pos}\.\s*{re.escape(name)}\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-(\d+)\s+(\d+).*Relegated",text["rsssf-b2016.html"],re.M)
        require(m is not None,"Linha RSSSF B ausente")
        j,v,e,d,gf,ga,pts=map(int,m.groups())
        row=[pts,j,v,e,d,gf,ga,gf-ga]
        require(re.search(rf"^\s*\d+\.\s+{re.escape(name)}\s+{uf}\s+{re.escape(full)}\s+Série B\s*$",text["rec-c2017.pdf"],re.M),"Origem CBF ausente")
        b_rows.append(dict(name=name,uf=uf,position=pos,full_name=full,catalogue_id=key,fgf=fgf,rsssf=row,bola=bola(text["bola-b2016.html"],bola_name,pos),destination_designation="Série B",destination_matches=total(c2017,name+"/"+uf)[1]))
    for g,pos,club,bola_name,full,key in C:
        # RSSSF HTML table: first phase only, reject repeated row.
        section=text["rsssf-c2016.html"].split("Standings",1)[1].split("Second Phase",1)[0]
        rows=[r for r in extract_rows(section) if len(r)==14 and r[:2]==[str(pos),club]]
        require(len(rows)==1,"Linha RSSSF C ausente")
        row=list(map(int,rows[0][2:10]))
        name,uf=club.split("/")
        if name=="Guaratinguetá":
            require("O Ituano/SP substitui o Guaratinguetá/SP, rebaixado na Série C/2016" in clean(text["rec-d2017.pdf"]),"Nota de substituição ausente")
            require("Guaratinguetá Futebol Ltda - Guaratinguetá" in clean(text["fpf-guaratingueta.pdf"]),"Identidade FPF ausente")
            designation="withdrawal_after_relegation";replacement="Ituano/SP"
        else:
            require(re.search(rf"^\s*\d+\.\s+{re.escape(name)}\s+{uf}\s+{re.escape(full)}\s+Série C/2016\s*$",text["rec-d2017.pdf"],re.M),"Origem D2017 ausente")
            designation="Série C/2016";replacement=None
        c_rows.append(dict(group=g,position=pos,club=club,full_name=full,catalogue_id=key,rsssf=row,bola=bola(text[f"bola-c2016{g.lower()}.html"],bola_name,pos),destination_designation=designation,destination_matches=total(d2017,club)[1],replacement=replacement))
    require("River Atlético Clube" in clean(text["ffp-river.html"]) and "Teresina" in clean(text["ffp-river.html"]),"Identidade FFP ausente")
    receipts=dict(sources={f:{"url":url,"sha256":sha} for f,(url,sha) in SOURCES.items()},
                  b_to_c=b_rows,c_to_d=c_rows,c_2016_matches=c2016,
                  replacement_matches=total(d2017,"Ituano/SP")[1],
                  mogi_points={"field":22,"reported_after_penalty":18,"official_decision_verified":False},
                  missing_catalogue_ids=["River/PI","Guaratinguetá/SP"],organizer_origin_table_verified=False,accepted_results=0)
    validate_receipt(receipts)
    return receipts

if __name__=="__main__":
    print(json.dumps(build(Path(sys.argv[1])),ensure_ascii=False,indent=2))
