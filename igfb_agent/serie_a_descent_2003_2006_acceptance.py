"""Verifica os descensos de 2003–2006, sem inferir causas administrativas."""
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .serie_a_descent_pilot import build_descent_pilot
from .serie_a_standings_review import ARCHIVE, ROOT, build_review

RECEIPT = "docs/evidence/serie-a-descensos-2003-2006-recibos.json"
YEARS = range(2003, 2007)
# Article, PDF page, league count, matches per club and the regulation's actual number of descents.
RULES = {2003:(15,4,24,46,2),2004:(18,5,24,46,4),2005:(14,4,22,42,4),2006:(14,5,20,38,4)}
CLUBS = {
    2003: {"fortaleza":("Fortaleza","CE"),"bahia":("Bahia","BA")},
    2004: {"criciuma":("Criciúma","SC"),"guarani":("Guarani","SP"),"vitoria":("Vitória","BA"),"gremio":("Grêmio","RS")},
    2005: {"coritiba":("Coritiba","PR"),"atletico_mg":("Atlético-MG","MG"),"paysandu":("Paysandu","PA"),"brasiliense":("Brasiliense","DF")},
    2006: {"ponte_preta":("Ponte Preta","SP"),"fortaleza":("Fortaleza","CE"),"sao_caetano":("São Caetano","SP"),"santa_cruz":("Santa Cruz","PE")},
}
FGF = {2003:"https://www.fgf.esp.br/pt/noticias/view.php?q=23715",2004:"https://www.fgf.esp.br/pt/noticias/view.php?q=23715",
       2005:"https://www.fgf.esp.br/pt/noticias/view.php?q=22746",2006:"https://fgf.esp.br/pt/noticias/view.php?q=14857"}
FGF_B_2005 = "https://fgf.esp.br/pt/noticias/view.php?q=23609"
WITNESS = {
    2003: {"fortaleza":("Fortaleza","club_account"),"bahia":("Fortaleza","club_account")},
    2004: {"criciuma":("FGF","fgf_retro_br_b_2005"),"guarani":("Guarani","club_account"),
           "vitoria":("FGF","fgf_retro_br_b_2005"),"gremio":("Guarani","club_account")},
    2005: {"coritiba":("Ceará","club_account"),"atletico_mg":("Atlético","club_account"),
           "paysandu":("CBF","organizer_retro"),"brasiliense":("Diário Oficial da União","indexed_notice")},
    2006: {cid:("CBF","fixture") for cid in CLUBS[2006]},
}
CBF_2007 = {
    "ponte_preta":("20037","Ponte Preta"),"fortaleza":("20048","Fortaleza Esporte Clube"),
    "sao_caetano":("20127","São Caetano"),"santa_cruz":("20039","Santa Cruz"),
}


def reconcile(data, tables, pilot, catalogue):
    if data["status"]!="observed_not_accepted" or [e["year"] for e in data["seasons"]]!=list(YEARS):
        raise ValueError("O lote deve conter exatamente as quatro edições, sem aceite na origem")
    for e in data["seasons"]:
        y=e["year"]; ruling=pilot[y]["regulation"]; source=tables[y]; a,page,total,played,n=RULES[y]
        if (e["relegation_count"]!=n or e["article"]!=a or ruling["article"]!=a
                or ruling["primary_text_verified"] is not True or ruling["document_url"]!=e["rule_url"]
                or not e["rule_url"].endswith(f"#page={page}")
                or not re.fullmatch(r"[0-9a-f]{64}",e["facsimile_sha256"])):
            raise ValueError(f"{y}: regulamento não sustenta a quantidade correta de descensos")
        last=e["last_rows"]; refs=e["presence"]
        if (e["classification_state"]!="archive_positions_factual_descents_only"
                or source["source_kind"]!="archived_rsssf" or source["approved"] is not False
                or source["sha256"]!=e["source_sha256"] or len(source["rows"])!=total
                or source["rows"][-n:]!=last or [k["position"] for k in last]!=list(range(total-n+1,total+1))
                or any(k["played"]!=played for k in last) or e["named_retrospective_fgf"]!=FGF[y]):
            raise ValueError(f"{y}: classificação ou corroboração não coincide com a fonte")
        previous={r["club_id_candidate"]:r for r in pilot[y]["rows"]}
        if len(refs)!=n or {r["id"] for r in refs}!=set(CLUBS[y]) or set(previous)!=set(CLUBS[y]):
            raise ValueError(f"{y}: registros de destino incompletos")
        for row in refs:
            cid=row["id"]; raw_name,uf=CLUBS[y][cid]; old=previous[cid]
            placed=next((r for r in last if r["source_club"]==raw_name),None)
            expected_url=FGF_B_2005 if (y,cid) in {(2004,"criciuma"),(2004,"vitoria")} else old["next_serie_b_participation_evidence_url"]
            if (placed is None or (placed["position"],placed["points"])!=(old["serie_a_position"],old["serie_a_points"])
                    or catalogue.get(cid)!=uf or old["approved"] is not False or old["next_serie_b_observed_position"] is not None
                    or (row["publisher"],row["kind"])!=WITNESS[y][cid] or row["url"]!=expected_url or row["destination_year"]!=y+1):
                raise ValueError(f"{y}: identidade ou presença não confirmada para {cid}")
            fixture=row["fixture"]
            if y==2006:
                code,label=CBF_2007[cid]
                if (not fixture or "Série B ㆍ 2007" not in fixture["title"] or fixture["teams"].get(code)!=label
                        or not re.fullmatch(r"[0-9a-f]{64}",fixture["sha256"])):
                    raise ValueError(f"2006: ficha CBF não prova a Série B de 2007 para {cid}")
            elif fixture is not None:
                raise ValueError(f"{y}: natureza da evidência de destino modificada")
        yield y,source,tuple(r["id"] for r in refs)


def load_accepted_a_b_2003_2006(root=ROOT):
    root=Path(root)
    raw=(root/RECEIPT).read_bytes()
    if sha256(raw).hexdigest()!=RECEIPT_DIGEST:
        raise ValueError("Recibo A→B de 2003–2006 foi alterado")
    tables={t["year"]:t for t in build_review(root)["tables"] if t["year"] in YEARS}
    pilots={p["year"]:p for p in build_descent_pilot(root)["editions"] if p["year"] in YEARS}
    catalogue={c["id"]:c["state"] for c in json.loads((root/"config/observatory.json").read_text())["clubs"]}
    decisions,editions,sources=[],[],[]
    with ZipFile(root/ARCHIVE) as arc, TemporaryDirectory(prefix="igfb-descensos-2003-2006-") as folder:
        originals={sha256(arc.read(f)).hexdigest():f for f in arc.namelist()}
        for y,src,ids in reconcile(json.loads(raw),tables,pilots,catalogue):
            aid=f"serie-a-descenso-original-{y}"; eid=f"relegation_a_b:{y}"
            (Path(folder)/f"{aid}.bin").write_bytes(arc.read(originals[src["sha256"]]))
            editions.append(Edition(eid,"relegation_a_b",y,"CBF","BR"))
            sources.append(Evidence(aid,src["source_url"],src["sha256"],"historical_archive"))
            for cid in ids:
                decisions.append(Decision(f"serie-a-descenso-{y}-{cid}-v1",eid,cid,"relegated",aid,
                                          "igfb:validacao-documental-v1","2026-12-12T17:30:00Z",
                                          "Fato da transição e destino comprovados; não reinterpreta classificação ou sanção."))
        return materialize_approved(decisions,editions,sources,archive_root=folder)

RECEIPT_DIGEST = "e40213536fb3872e3837e498a1afe99e767475bf14c61dc51dfd5b578c2a5e4f"
