"""Aceite dos descensos de 1993, sem inferir a duração da sanção do América-MG."""
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .serie_a_historical_placement_1997_1999 import ARCHIVE, ROOT, _archive_lines
from .serie_a_participation_1993 import build_review as review_a_1993
from .serie_a_participation_1994 import build_review as review_a_1994

RECEIPT = "docs/evidence/serie-a-descensos-1993-recibo.json"
RECEIPT_SHA = "81d14527e10e06bcbef1a18eeff6f13ba815a89e5a0279448c0e6ac5a8cda008"
AID = "serie-a-descenso-1993-fato-documental"
RS = "https://www.rsssfbrasil.com/tablesae/br"
# Nome de origem, lote da A, posição do grupo, identidade, UF, membro na B, grupo na B seguinte.
CASES = {
    "Ceará": ("C", 5, "ceara", "CE", "Ceará SC (Fortaleza-CE)", "A"),
    "Santa Cruz": ("C", 6, "santa_cruz", "PE", "Santa Cruz FC (Recife-PE)", "B"),
    "Goiás": ("C", 7, "goias", "GO", "Goiás EC (Goiânia-GO)", "C"),
    "Fortaleza": ("C", 8, "fortaleza", "CE", "Fortaleza EC (CE)", "A"),
    "América-MG": ("D", 5, "america_mg", "MG", "América Futebol Clube (Belo Horizonte-MG)", None),
    "Coritiba": ("D", 6, "coritiba", "PR", "Coritiba FC (Curitiba-PR)", "D"),
    "Atlético-PR": ("D", 7, "athletico_pr", "PR", "Clube Atlético Paranaense (Curitiba-PR)", "C"),
    "Desportiva": ("D", 8, "desportiva_es", "ES", "Associação Desportiva FVRD (Cariacica-ES)", "B"),
}
PROOF = {
    "placement_guidance_from_contemporary_publication": "https://placar.com.br/revista/edicao-1087/pagina/3/",
    "protected_groups_contemporary_report": "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1993/08/DIARIO_DA_MANHA_1993_08_25.pdf#page=17",
    "america_suspension_1994_1995_report": "https://ge.globo.com/futebol/times/america-mg/noticia/2015/08/1000-vezes-coelho-mancini-marca-milesimo-gol-do-clube-em-brasileiros.html",
}
MARKED = re.compile(r"(\d+)-(.*?) \d.* Relegated")


def _lines(data):
    return [" ".join(s.split()) for s in _archive_lines(data)]


def reconcile(packet, a_1993, a_1994, b_1994, b_1996, roster_1993, roster_1994, catalogue):
    files = {"a_1993": a_1993, "a_1994": a_1994, "b_1994": b_1994, "b_1996": b_1996}
    if packet["source_sha256"] != {k: sha256(v).hexdigest() for k, v in files.items()}:
        raise ValueError("Acervo de 1993–1996 diverge do recibo")
    if packet["status"] != "candidate_only" or packet["corroboration"] != PROOF:
        raise ValueError("Escopo ou fontes contemporâneas divergentes")
    source, next_b, back_b = map(_lines, (a_1993, b_1994, b_1996))
    if not all(any("You are free to copy this document" in x for x in doc) for doc in (source, next_b, back_b)):
        raise ValueError("Licença e atribuição do acervo ausentes")

    def identity(row):
        return row["match_name"], row["source_uf"]

    old = {identity(x) for x in roster_1993}
    new = {identity(x) for x in roster_1994}
    protected = {identity(x) for x in roster_1993 if x["source_group"] in {"A", "B"}}
    absent = {("América" if name == "América-MG" else name, v[3]) for name, v in CASES.items()}
    if (len(old), len(new), len(protected)) != (32, 24, 16) or new != old - absent or not protected <= new:
        raise ValueError("Os oito descensos não reproduzem o elenco da Série A de 1994")
    if (packet["retained_a_1994"], packet["protected_stayed"]) != (24, 16):
        raise ValueError("O recibo alterou a permanência ou os grupos protegidos")

    window = source[source.index("First Phase"):source.index("Groups C and D - Playoff")]
    b_phase = next_b[next_b.index("First Phase"):next_b.index("Second Phase")]
    table, group = {}, None
    for line in window:
        if re.fullmatch(r"Group [A-D]", line):
            group = line[-1]
        if m := MARKED.fullmatch(line):
            if m[2] in table:
                raise ValueError("Rebaixado duplicado no arquivo")
            table[m[2]] = (group, int(m[1]))
    if set(table) != set(CASES):
        raise ValueError("Grupos e rebaixados divergem do recorte")

    observed, clubs = [], []
    for name, (g, pos, cid, uf, member, target) in CASES.items():
        if table[name] != (g, pos) or catalogue.get(cid) != uf:
            raise ValueError("Posição ou identidade divergente")
        hits = [i for i, line in enumerate(b_phase) if line == member]
        if target is None:
            # O rótulo de ausência não é uma presença inventada, nem um segundo descenso.
            if name != "América-MG" or hits or back_b.count(member) != 1:
                raise ValueError("Exceção do América-MG na Série B diverge")
        else:
            if len(hits) != 1:
                raise ValueError("Presença seguinte na Série B não é única")
            labels = [x for x in b_phase[:hits[0]] if re.fullmatch(r"Group [A-D]", x)]
            if not labels or labels[-1][-1] != target:
                raise ValueError("Grupo na Série B seguinte diverge")
        observed.append(dict(group_1993=g, position=pos, club=name, b_1994_group=target,
                             member_name=member, b_1996_confirmed=(target is None)))
        clubs.append(cid)
    if observed != packet["observed"]:
        raise ValueError("Recibo altera presença ou exceção documental")
    return tuple(clubs)


def load_accepted_a_b_1993(root=ROOT):
    root = Path(root)
    blob = (root / RECEIPT).read_bytes()
    if sha256(blob).hexdigest() != RECEIPT_SHA:
        raise ValueError("Recibo de 1993 alterado")
    packet = json.loads(blob)
    catalogue = {c["id"]: c["state"] for c in json.loads((root / "config/observatory.json").read_text())["clubs"]}
    with ZipFile(root / ARCHIVE) as ar:
        a93, a94 = (ar.read(f"br{year}.bin") for year in (1993, 1994))
    b94, b96 = ((root / f"docs/evidence/rsssf-serie-b-{year}-original.bin").read_bytes() for year in (1994, 1996))
    ids = reconcile(packet, a93, a94, b94, b96, review_a_1993(root=root)["participants"],
                    review_a_1994(root=root)["participants"], catalogue)
    eid = "relegation_a_b:1993"
    event = Edition(eid, "relegation_a_b", 1993, "CBF", "BR")
    ev = Evidence(AID, f"{RS}1993.htm", packet["source_sha256"]["a_1993"], "historical_archive")
    decisions = [
        Decision(f"serie-a-descenso-1993-{cid}-fato-v1", eid, cid, "relegated", AID,
                 "igfb:validacao-documental-v1", "2026-12-12T19:30:00Z",
                 "Rebaixado em 1993; ausência nacional em 1994 e 1995 separada da queda. Sem duração jurídica inferida."
                 if cid == "america_mg" else "Rebaixamento por grupo e presença na Série B de 1994 corroborados.")
        for cid in ids
    ]
    with TemporaryDirectory(prefix="igfb-descenso-1993-") as temp:
        archive_root = Path(temp)
        (archive_root / f"{AID}.bin").write_bytes(a93)
        return tuple(materialize_approved(decisions, [event], [ev], archive_root=archive_root))
