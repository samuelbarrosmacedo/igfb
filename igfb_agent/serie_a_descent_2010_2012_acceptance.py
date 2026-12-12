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

RECEIPT = "docs/evidence/serie-a-descensos-2010-2012-recibos.json"
YEARS = range(2010, 2013)
RULES = {2010:(14,5),2011:(12,5),2012:(12,5)}
CLUBS = {
    2010: {'vitoria': ('Vitória', 'BA', '20018', 'Vitória'), 'guarani': ('Guarani', 'SP', '20024', 'Guarani'), 'goias': ('Goiás', 'GO', '20028', 'Goiás'), 'gremio_barueri': ('Grêmio Prudente', 'SP', '21925', 'Grêmio Barueri')},
    2011: {'athletico_pr': ('Atlético-PR', 'PR', '20052', 'Athletico Paranaense'), 'ceara': ('Ceará', 'CE', '20031', 'Ceará'), 'america_mg': ('América', 'MG', '20047', 'America'), 'avai': ('Avaí', 'SC', '20058', 'Avaí')},
    2012: {'sport': ('Sport', 'PE', '20010', 'Sport Recife'), 'palmeiras': ('Palmeiras', 'SP', '20002', 'Palmeiras'), 'atletico_go': ('Atlético/GO', 'GO', '20093', 'Atlético'), 'figueirense': ('Figueirense', 'SC', '20040', 'Figueirense')},
}
AUTHORITIES = {
    2010: ('FGF', 'https://www.fgf.esp.br/pt/noticias/view.php?q=17212', 'authority_names_four_descents'),
    2011: ('CBF', 'https://web.archive.org/web/20260618050124id_/https://www.campeoesdofutebol.com.br/anexos/regulamento_serieb_2012.pdf#page=8', 'official_roster_records_origin'),
    2012: ('FGF', 'https://www.fgf.esp.br/pt/noticias/view.php?q=13226', 'authority_names_four_descents'),
}
FPF = "https://futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=15175"
FIG_CORRECT = ("https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/"
               "serie-a/2013/figueirense-x-atletico/801019")
REC_2012 = ("https://web.archive.org/web/20250421164231id_/https://www.campeoesdofutebol.com.br/"
            "anexos/regulamento_seriea_2012.pdf#page=5")


def reconcile(rec, tables, pilots, catalogue):
    editions = rec["editions"]
    if rec["scope"] != "factual_transitions_no_points" or [e["year"] for e in editions] != list(YEARS):
        raise ValueError("O lote deve conter exatamente as três edições")
    for e in editions:
        y=e["year"]; tgt=y+1; source=tables[y]; candidate=pilots[y]
        reg=e["rule"]; quality=candidate["regulation"]; corroboration=e["corroboration"]
        if ((reg["article"],reg["page"]) != RULES[y] or reg["article"] != quality["article"]
                or reg["pilot_url"] != quality["document_url"] or quality["primary_text_verified"] is not True
                or reg["url"] != (REC_2012 if y==2012 else quality["document_url"])
                or reg["extraction"] != ("verified_pdf_archived_mirror" if y==2012 else "ocr_p5_cbffacsimile")
                or e["destination_year"] != tgt or candidate["next_serie_b_year"] != tgt):
            raise ValueError(f"{y}: regulamento ou destino não sustentado")
        if (e["mode"] != "same_clubs_not_destination_rank" or source["approved"] is not False
                or source["source_kind"] != "archived_rsssf" or e["archive_sha256"] != source["sha256"]
                or source["rows"][-4:] != e["original_rows"]):
            raise ValueError(f"{y}: recibo não coincide com o arquivo bruto")
        by_id={r["id"]:r for r in e["clubs"]}; pilot={r["club_id_candidate"]:r for r in candidate["rows"]}
        if (len(e["clubs"]) != 4 or set(by_id) != set(pilot) or set(by_id) != set(CLUBS[y])
                or corroboration["clubs"] != sorted(by_id)
                or (corroboration["publisher"],corroboration["url"],corroboration["kind"]) != AUTHORITIES[y]
                or any(not re.fullmatch(r"[0-9a-f]{64}",o["sha256"]) for o in [reg,*e["clubs"]])
                or (not re.fullmatch(r"[0-9a-f]{64}",corroboration["sha256"] or "") if y==2011
                    else corroboration["sha256"] is not None or corroboration["observed_by"] != "web_text_primary")):
            raise ValueError(f"{y}: quatro clubes e fontes institucionais são obrigatórios")
        identity=e["identity_note"]
        if (y==2010 and (not identity or identity["source"] != FPF
                        or identity["observed_via"] != "web_text"
                        or identity["distinct_from_current_desportivo_prudente"] is not True)
                or y!=2010 and identity is not None):
            raise ValueError("Identidade esportiva Barueri/Prudente não demonstrada")
        for cid,(raw_name,uf,code,label) in CLUBS[y].items():
            dst=by_id[cid]; ev=pilot[cid]
            orig=next((r for r in e["original_rows"] if r["source_club"]==raw_name),None)
            if (orig is None or catalogue.get(cid)!=uf or (dst["cbf_id"],dst["label"])!=(code,label)
                    or (orig["position"],orig["points"],orig["played"])!=(ev["serie_a_position"],ev["serie_a_points"],38)
                    or ev["approved"] is not False or dst["position_confirmed"] is not None
                    or ev["next_serie_b_observed_position"] is not None):
                raise ValueError(f"{y}: identidade, posição na origem ou escopo discordante")
            expected=FIG_CORRECT if cid=="figueirense" and y==2012 else ev["next_serie_b_participation_evidence_url"]
            correct=(dst["source_kind"]=="cbf_fixture" and dst["url"]==expected
                     and f"Série B ㆍ {tgt}" in dst["page_title"]
                     and ((y,cid)!=(2011,"america_mg") or dst.get("venue")=="Independência - Belo Horizonte - MG"))
            if not correct:
                raise ValueError(f"{y}: presença na Série B não comprovada para {cid}")
        yield y,source,tuple(by_id)


def load_accepted_a_b_2010_2012(root=ROOT):
    root=Path(root)
    receipt=(root/RECEIPT).read_bytes()
    if sha256(receipt).hexdigest()!=RECEIPT_DIGEST:
        raise ValueError("Recibo A→B de 2010–2012 foi alterado")
    tables={t["year"]:t for t in build_review(root)["tables"] if t["year"] in YEARS}
    pilots={p["year"]:p for p in build_descent_pilot(root)["editions"] if p["year"] in YEARS}
    catalogue={c["id"]:c["state"] for c in json.loads((root/"config/observatory.json").read_text())["clubs"]}
    decisions,editions,sources=[],[],[]
    with ZipFile(root/ARCHIVE) as arc, TemporaryDirectory(prefix="igfb-descensos-2010-2012-") as folder:
        originals={sha256(arc.read(f)).hexdigest():f for f in arc.namelist()}
        for y,src,ids in reconcile(json.loads(receipt),tables,pilots,catalogue):
            aid=f"serie-a-descenso-original-{y}"; eid=f"relegation_a_b:{y}"
            (Path(folder)/f"{aid}.bin").write_bytes(arc.read(originals[src["sha256"]]))
            editions.append(Edition(eid,"relegation_a_b",y,"CBF","BR"))
            sources.append(Evidence(aid,src["source_url"],src["sha256"],"historical_archive"))
            for cid in ids:
                decisions.append(Decision(f"serie-a-descenso-{y}-{cid}-v1",eid,cid,"relegated",aid,
                                          "igfb:validacao-documental-v1","2026-12-12T17:30:00Z",
                                          "Transição esportiva corroborada; não homologa posição de destino ou juízo administrativo."))
        return materialize_approved(decisions,editions,sources,archive_root=folder)

RECEIPT_DIGEST = "98a652ffe82a38d359c5703edc674b6964e48016b4b25c86ff519105ea42a21f"
