"""Accept four completed sporting transitions per season, not placement in Série B."""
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

RECEIPT = "docs/evidence/serie-a-descensos-2014-2017-recibos.json"
YEARS = range(2014, 2018)
RULES = {2014:(12,6),2015:(12,11),2016:(12,11),2017:(13,10)}
CLUBS = {
    2014: {"vitoria":("Vitória","BA","20018","Vitória"),"bahia":("Bahia","BA","20006","Esporte Clube Bahia"),
           "botafogo":("Botafogo","RJ","20004","Botafogo de Futebol E Regatas"),"criciuma":("Criciúma","SC","20019","Criciúma")},
    2015: {"avai":("Avaí","SC","20058","Avaí"),"vasco":("Vasco da Gama","RJ","20012","Vasco da Gama"),
           "goias":("Goiás","GO","20028","Goiás"),"joinville":("Joinville","SC","20076","Joinville")},
    2016: {"internacional":("Internacional","RS","20011","Internacional"),"figueirense":("Figueirense","SC","53853","Figueirense"),
           "santa_cruz":("Santa Cruz","PE","20039","Santa Cruz"),"america_mg":("América","MG","20047","America")},
    2017: {"coritiba":("Coritiba/PR","PR","20025","Coritiba"),"avai":("Avaí/SC","SC","20058","Avaí"),
           "ponte_preta":("Ponte Preta/SP","SP","20037","Ponte Preta"),"atletico_go":("Atlético/GO","GO","20093","Atlético")},
}
AUTHORITIES = {
    2014: ("FGF","https://www.fgf.esp.br/pt/noticias/view.php?q=23715"),
    2015: ("CBF","https://www.cbf.com.br/futebol-brasileiro/noticias/campeonato-brasileiro/a/campeoes-e-rebaixados-do-brasileiro-em-2015"),
    2016: ("FGF","https://www.fgf.esp.br/pt/noticias/view.php?q=17984"),
    2017: ("CBF","https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-b/2018"),
}


def reconcile(rec, tables, pilots, catalogue):
    editions = rec["editions"]
    if rec["scope"] != "factual_transitions_no_points" or [e["year"] for e in editions] != list(YEARS):
        raise ValueError("O lote deve conter exatamente as quatro edições")
    for e in editions:
        y=e["year"]; tgt=y+1; source=tables[y]; candidate=pilots[y]
        reg=e["rule"]; quality=candidate["regulation"]; corroboration=e["corroboration"]
        if ((reg["article"],reg["page"]) != RULES[y] or reg["article"] != quality["article"]
                or reg["url"] != quality["document_url"] or quality["primary_text_verified"] is not True
                or reg["provenance"] != ("official_original" if y in (2014,2017) else "scan_of_cbf_document_from_mirror")
                or e["destination_year"] != tgt or candidate["next_serie_b_year"] != tgt):
            raise ValueError(f"{y}: regulamento ou destino não sustentado")
        if (e["mode"] != "same_clubs_not_destination_rank" or source["approved"] is not False
                or source["source_kind"] != "archived_rsssf" or e["archive_sha256"] != source["sha256"]
                or source["rows"][-4:] != e["original_rows"]):
            raise ValueError(f"{y}: recibo não coincide com o arquivo bruto")
        by_id={r["id"]:r for r in e["clubs"]}; pilot={r["club_id_candidate"]:r for r in candidate["rows"]}
        if (len(e["clubs"]) != 4 or set(by_id) != set(pilot) or set(by_id) != set(CLUBS[y])
                or corroboration["clubs"] != sorted(by_id)
                or (corroboration["publisher"],corroboration["url"]) != AUTHORITIES[y]
                or corroboration["kind"] != ("official_2018_serie_b_table" if y==2017 else "authority_names_four_descents")
                or any(not re.fullmatch(r"[0-9a-f]{64}",o["sha256"]) for o in [reg,corroboration,*e["clubs"]])):
            raise ValueError(f"{y}: quatro clubes e fontes institucionais são obrigatórios")
        for cid,(raw_name,uf,code,label) in CLUBS[y].items():
            dst=by_id[cid]; ev=pilot[cid]
            orig=next((r for r in e["original_rows"] if r["source_club"]==raw_name),None)
            if (orig is None or catalogue.get(cid)!=uf or (dst["cbf_id"],dst["label"])!=(code,label)
                    or (orig["position"],orig["points"],orig["played"])!=(ev["serie_a_position"],ev["serie_a_points"],38)
                    or ev["approved"] is not False or dst["position_confirmed"] is not None
                    or ev["next_serie_b_observed_position"] is not None):
                raise ValueError(f"{y}: identidade, posição na origem ou escopo discordante")
            if y==2017:
                correct=(dst["source_kind"]=="cbf_table_and_profile"
                         and dst["url"]==f"https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-b/2018/{code}"
                         and dst["sha256"]==corroboration["sha256"])
            else:
                correct=dst["source_kind"]=="cbf_fixture" and dst["url"]==ev["next_serie_b_participation_evidence_url"]
            if not correct:
                raise ValueError(f"{y}: presença na Série B não comprovada para {cid}")
        yield y,source,tuple(by_id)


def load_accepted_a_b_2014_2017(root=ROOT):
    root=Path(root)
    receipt=(root/RECEIPT).read_bytes()
    if sha256(receipt).hexdigest()!=RECEIPT_DIGEST:
        raise ValueError("Recibo A→B de 2014–2017 foi alterado")
    tables={t["year"]:t for t in build_review(root)["tables"] if t["year"] in YEARS}
    pilots={p["year"]:p for p in build_descent_pilot(root)["editions"] if p["year"] in YEARS}
    catalogue={c["id"]:c["state"] for c in json.loads((root/"config/observatory.json").read_text())["clubs"]}
    decisions,editions,sources=[],[],[]
    with ZipFile(root/ARCHIVE) as arc, TemporaryDirectory(prefix="igfb-descensos-2014-2017-") as folder:
        originals={sha256(arc.read(f)).hexdigest():f for f in arc.namelist()}
        for y,src,ids in reconcile(json.loads(receipt),tables,pilots,catalogue):
            aid=f"serie-a-descenso-original-{y}"; eid=f"relegation_a_b:{y}"
            (Path(folder)/f"{aid}.bin").write_bytes(arc.read(originals[src["sha256"]]))
            editions.append(Edition(eid,"relegation_a_b",y,"CBF","BR"))
            sources.append(Evidence(aid,src["source_url"],src["sha256"],"historical_archive"))
            for cid in ids:
                decisions.append(Decision(f"serie-a-descenso-{y}-{cid}-v1",eid,cid,"relegated",aid,
                                          "igfb:validacao-documental-v1","2026-12-12T17:00:00Z",
                                          "Transição esportiva corroborada; não homologa posição de destino ou juízo administrativo."))
        return materialize_approved(decisions,editions,sources,archive_root=folder)

RECEIPT_DIGEST = "899f034e70222f45cb794e72a36a852afd38ec688049d7827ef8ed1112b1cb78"
