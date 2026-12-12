"""Contexto factual 1999–2001: tabela, módulos e presença não são equivalências."""
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from .copa_joao_havelange_2000_review import build_review as review_2000
from .serie_a_historical_placement_1997_1999 import ARCHIVE, ROOT, _archive_lines
from .serie_a_participation_2001_2002 import build_review as review_2001

RECEIPT = "docs/evidence/serie-a-modulos-1999-2001-recibo.json"
RECEIPT_SHA = "ae71e109179cc88c8c159f5568970a3d242df05f1c5e571b80cae8df4d6fcbf8"
YELLOW_PAIR = "Botafogo FC (Ribeirão Preto-SP) Paraná Clube (Curitiba-PR)"
OUTCOME_NAMES = {
    "Botafogo/SP": ("Amarelo", "Botafogo FC (Ribeirão Preto-SP)"),
    "Paraná": ("Amarelo", "Paraná Clube (Curitiba-PR)"),
    "Gama": ("Azul", "SE Gama (Brasília-DF)"),
    "Juventude": ("Azul", "EC Juventude (Caxias do Sul-RS)"),
}
SOURCES = {
    "report_marks_1999": "https://www1.folha.uol.com.br/fsp/esporte/fk1111199901.htm",
    "report_module_decision_2000": "https://www1.folha.uol.com.br/fsp/esporte/fk2207200021.htm",
    "report_yellow_module_announced": "https://www1.folha.uol.com.br/folha/esporte/ult92u1504.shtml",
}
YEARS = (1999, 2000, 2001)


def reconcile(packet, raw, blue_review, a_2001_review):
    if packet["source_sha256"] != {str(y): sha256(raw[y]).hexdigest() for y in YEARS}:
        raise ValueError("Acervos de 1999–2001 divergentes")
    if (packet["status"] != "documentation_only" or packet["ordinary_a_b_equivalence_inferred"] is not False
            or packet["sources"] != SOURCES):
        raise ValueError("Escopo documental ou fontes divergentes")
    lines = {y: [" ".join(x.split()) for x in _archive_lines(raw[y])] for y in YEARS}
    start = lines[1999].index("Médias de rebaixamento:")
    pattern = re.compile(r"\d+\.(.*?) - (\d,\d\d) Relegated")
    marked = [m.groups() for r in lines[1999][start+1:start+11] if (m := pattern.fullmatch(r))]
    if [name for name, _ in marked] != ["Botafogo/SP", "Juventude", "Paraná", "Gama"]:
        raise ValueError("Rótulos da tabela de 1999 divergentes")
    if blue_review.get("ordinary_participation_rollup_authorized") is not False:
        raise ValueError("O módulo de 2000 não pertence ao recorte ordinário")
    blue = {r["match_name"]: r["played_witness"]["source_fixture"] for r in blue_review["blue_phase_candidates"]}
    if not {"Gama", "Juventude"} <= blue.keys() or {"Botafogo-SP", "Paraná"} & blue.keys():
        raise ValueError("Composição efetiva do Módulo Azul diverge")
    yellow = lines[2000][lines[2000].index("Yellow Module"):]
    group = yellow[yellow.index("Participants")+1:yellow.index("[Aug 8]")]
    if group.count(YELLOW_PAIR) != 1:
        raise ValueError("Identidade do Botafogo-SP ou Paraná no Amarelo diverge")
    yellow_phase = yellow[:yellow.index("Second Phase")]
    yellow_witness = {
        "Botafogo/SP": next((x for x in yellow_phase if x == "Botafogo-SP 1-1 União São João"), None),
        "Paraná": next((x for x in yellow_phase if re.search(r"^Paraná \d+-\d+ ", x)), None),
    }
    if not all(yellow_witness.values()):
        raise ValueError("Sem partida documentada no Módulo Amarelo")
    played = {r["source_roster"]: r["played_witness"]["source_fixture"] for r in a_2001_review["participants"]}
    observed = {}
    for club, average in marked:
        module, roster = OUTCOME_NAMES[club]
        if roster not in played:
            raise ValueError("Presença comprovada na Série A de 2001 diverge")
        fixture = blue[club] if module == "Azul" else yellow_witness[club]
        observed[club] = dict(average_1999_as_archived=average, assigned_module_2000=module, played_a_2001=True,
                              module_fixture_as_archived=fixture, a_2001_fixture_as_archived=played[roster])
    if packet["records"] != observed:
        raise ValueError("Recibo troca módulo, participação ou natureza documental")
    return dict(status="documentation_only", ordinary_a_b_equivalence_inferred=False, records=observed)


def build_context(root=ROOT):
    root = Path(root)
    payload = (root / RECEIPT).read_bytes()
    if sha256(payload).hexdigest() != RECEIPT_SHA:
        raise ValueError("Recibo de 1999–2001 alterado")
    with ZipFile(root / ARCHIVE) as ar:
        raw = {y: ar.read(f"br{y}.bin") for y in YEARS}
    return reconcile(json.loads(payload), raw, review_2000(root=root), review_2001(2001, root=root))
