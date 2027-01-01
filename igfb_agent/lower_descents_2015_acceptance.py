"""Narrow documentary acceptance of the two complete 2015 descent lots."""
from hashlib import sha256
import html
import json
from pathlib import Path
import re
import unicodedata

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence

ROOT = Path(__file__).resolve().parents[1]
AID_B = "rsssf-serie-b-2015-original"
AID_C = "rsssf-serie-c-2015-original"
ARCHIVE = {
    AID_B: ("https://www.rsssfbrasil.com/tablesae/br2015l2.htm", "27185f7f51d2d26810069ce62ff6fa82ad91fef2949b0142e1f3261e3e7498a6"),
    AID_C: ("https://rsssfbrasil.com/tablesae/br2015l3.htm", "3a45b1257aeb492fd56b1d97890c79a3f2512a78653953ac69daaadc3ba6cc52"),
}
RECEIPTS = {
    "classificacoes-cbf-2015-2017-recibo.json": "0d966c5ec69df5468cbb264e32892275a25907c8debd65fa2c7d5211b9137b17",
    "descensos-b-c-c-d-2015-candidatos.json": "4416f5a39e8c2907b379c04b90d12fb47a7cb946f139143c441e92231cff7fe1",
    "descensos-2015-destino-2016-identidades-candidatas.json": "d71a8e1df306b0ea4d2331fa9e227386a05e4f291787b3f085e2947f625cb55e",
    "descensos-2015-identidades-federacoes.json": "4073ec2b657fb1075509fdfcc712a774194f8e5208efde0c13c63cb7a1a81665",
}
# Each identity is limited to this historical event: no global alias inference.
CLUBS = (
    ("b", None, 17, "Macaé", "Macaé", "RJ", "macae_efc", 20804),
    ("b", None, 18, "ABC", "ABC", "RN", "abc_rn", 20042),
    ("b", None, 19, "Boa", "Boa", "MG", "boa_esporte", 21926),
    ("b", None, 20, "Mogi Mirim", "Mogi Mirim", "SP", "mogi_mirim", 20221),
    ("c", "A", 9, "Águia", "Águia de Marabá", "PA", "aguia_de_maraba", 20782),
    ("c", "A", 10, "Icasa", "Icasa", "CE", "icasa", 20253),
    ("c", "B", 9, "Madureira", "Madureira", "RJ", "madureira", 20249),
    ("c", "B", 10, "Caxias", "Caxias", "RS", "caxias", 20062),
)
NEW = {"macae_efc", "mogi_mirim", "aguia_de_maraba", "icasa", "caxias"}
NAMES = {
    "macae_efc": "Macaé Esporte Futebol Clube", "mogi_mirim": "Mogi Mirim Esporte Clube",
    "aguia_de_maraba": "Águia de Marabá Futebol Clube", "icasa": "Associação Desportiva Recreativa Cultural Icasa",
    "caxias": "Sociedade Esportiva e Recreativa Caxias do Sul",
}
BC_2015_IDS = frozenset(r[6] for r in CLUBS if r[0] == "b")
CD_2015_IDS = frozenset(r[6] for r in CLUBS if r[0] == "c")

def require(condition, message):
    if not condition:
        raise ValueError(message)

def norm(value):
    return " ".join("".join(c for c in unicodedata.normalize("NFD", value) if unicodedata.category(c) != "Mn").casefold().replace("*", "").split())

def archive_text(raw, key):
    require(sha256(raw).hexdigest() == ARCHIVE[key][1], "Hash RSSSF divergente")
    text = raw.decode("latin-1")
    require("Author: RSSSF Brazil" in text and "You are free to copy" in text, "Atribuição RSSSF ausente")
    return html.unescape(re.sub("<[^>]+>", " ", text))

def rsssf_values(text, group, position, label):
    if group == "A":
        text = text.split("Group A", 1)[1].split("Group B", 1)[0]
    elif group == "B":
        text = text.split("Group B", 1)[1]
    rows = re.findall(rf"^\s*{position}\.{re.escape(label)}\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-(\d+)\s+(\d+)\s+Relegated", text, re.M)
    distinct = set(tuple(map(int, r)) for r in rows)
    require(len(distinct) == 1, "Linha RSSSF faltante ou conflitante")
    j,v,e,d,gf,ga,p = next(iter(distinct)); return [p,j,v,e,d,gf,ga]

def reconcile(official, candidates, destination, identities, catalogue, source_ids, raw_b, raw_c):
    require(official["origin_tables_verified"] == 6 and official["accepted_results"] == 0, "Recibo de origem alterado")
    require(official["standings"]["b2015a"] == official["standings"]["b2015b"], "Capturas B 2015 divergentes")
    require(len(candidates["rows"]) == len(destination["rows"]) == len(CLUBS), "Lote incompleto")
    tables = {"b": archive_text(raw_b, AID_B), "c": archive_text(raw_c, AID_C)}
    identity = {r["candidate_id"]: r for r in identities["rows"]}
    require(set(identity) == NEW, "Cinco identidades exigidas")
    ids = {"b": [], "c": []}
    for (serie, group, pos, label, club, uf, key, cbf), cand, dest in zip(CLUBS, candidates["rows"], destination["rows"], strict=True):
        require((cand["club"], cand["uf"], cand.get("group"), cand["position"], cand["origin"], cand["destination"]) == (club, uf, group, pos, 2015, 2016), "Candidato da origem divergente")
        require(cand["competition"] == ("relegation_b_c" if serie == "b" else "relegation_c_d"), "Competição divergente")
        require((dest["club"], dest["uf"], dest["cbf_registry_id_candidate"], dest["destination"]) == (club, uf, cbf, "Série C 2016" if serie == "b" else "Série D 2016"), "Identidade do destino divergente")
        require(catalogue.get(key, {}).get("state") == uf, "Clube canônico ausente ou UF divergente")
        if key in NEW:
            fed = identity[key]; curr = catalogue[key]
            require((fed["club"],fed["uf"],fed["cbf_registry_id_candidate"],fed["city"]) == (club,uf,cbf,curr.get("city")), "Identidade federativa divergente")
            require(curr.get("official_name") == NAMES[key], "Nome federativo divergente")
            sid = "federacao-descenso-2015-" + key
            require(sid in curr.get("identity_source_ids", []) and source_ids.get(sid) == fed["source_url"], "Fonte de identidade ausente")
        else:
            require(dest["catalogue_id_existing"] == key, "Identidade preexistente divergente")
        k = "b2015a" if serie == "b" else "c2015"
        selected = [r for r in official["standings"][k] if r["group"] == group and r["position"] == pos]
        require(len(selected) == 1 and norm(selected[0]["club_uf"]) == norm(club+" - "+uf), "Linha original CBF ausente")
        require(selected[0]["values"] == cand["values"] == rsssf_values(tables[serie], group, pos, label), "Sete métricas da origem divergem")
        p,j,w,d,l,gf,ga = cand["values"]
        require(j == (38 if serie == "b" else 18) == w+d+l and p == 3*w+d, "Campanha de origem inválida")
        target = norm(club+" - "+uf)
        if serie == "b":
            actual = [r for r in official["standings"]["c2016"] if norm(r["club_uf"]) == target]
            require(len(actual)==1 and actual[0]["values"][1] == 18 and cand["destination_games"] == 18, "Presença C2016 ausente")
        else:
            matches = [g for g in official["d2016_destination_matches"] if target in (norm(g["home"]), norm(g["away"]))]
            require(len(matches)==6 and len({g["number"] for g in matches})==6 and sorted(g["round"] for g in matches)==list(range(1,7)) and len({g["group"] for g in matches})==1 and cand["destination_games"]==6, "Presença D2016 ausente")
        ids[serie].append(key)
    require(len(set(ids["b"] + ids["c"])) == 8, "Descenso duplicado")
    return tuple(ids["b"]), tuple(ids["c"])

def load_accepted_lower_2015(root=ROOT):
    root = Path(root); docs = root/"docs/evidence"
    r=[]
    for name, digest in RECEIPTS.items():
        raw=(docs/name).read_bytes()
        require(sha256(raw).hexdigest()==digest, "Recibo alterado: "+name)
        r.append(json.loads(raw))
    catalog=json.loads((root/"config/observatory.json").read_text())
    ids_b,ids_c=reconcile(*r, {c["id"]:c for c in catalog["clubs"]}, {s["id"]:s["url"] for s in catalog["sources"]},
        (docs/f"{AID_B}.bin").read_bytes(), (docs/f"{AID_C}.bin").read_bytes())
    editions=[];evidence=[];decisions=[]
    for serie, ids, eid, aid in (("b",ids_b,"relegation_b_c",AID_B),("c",ids_c,"relegation_c_d",AID_C)):
        edition=eid+":2015";editions.append(Edition(edition,eid,2015,"CBF","BR"))
        url,digest=ARCHIVE[aid];evidence.append(Evidence(aid,url,digest,"historical_archive"))
        for key in ids:
            decisions.append(Decision(f"serie-{serie}-descenso-2015-{key}-v1",edition,key,"relegated",aid,"igfb:validacao-documental-v1","2027-01-01T04:43:00Z","Regra da CBF, tabela originária, RSSSF e participação no destino confrontados; identidade canônica verificada."))
    return tuple(materialize_approved(decisions,editions,evidence,archive_root=docs))

def load_accepted_b_c_2015(root=ROOT):
    return tuple(r for r in load_accepted_lower_2015(root) if r.competition=="relegation_b_c")
def load_accepted_c_d_2015(root=ROOT):
    return tuple(r for r in load_accepted_lower_2015(root) if r.competition=="relegation_c_d")
