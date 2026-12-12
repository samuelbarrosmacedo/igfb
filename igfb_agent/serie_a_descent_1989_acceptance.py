"""Verifica fatos esportivos de 1989 e conserva a natureza administrativa da queda do Coritiba."""
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .serie_a_historical_placement_1997_1999 import ARCHIVE, ROOT, _archive_lines

RECEIPT = "docs/evidence/serie-a-descensos-1989-recibo.json"
RECEIPT_SHA = "3dbf27869ba729617d1aa835ebaa93d7c30ea339560bc1f37026cbd3d354ea8f"
SOURCE = "https://www.rsssfbrasil.com/tablesae/br1989.htm"
AID_SPORTING = "serie-a-descenso-1989-pentagonal"
AID_ADMINISTRATIVE = "serie-a-descenso-1989-administrativo-coritiba"
PROOF = [
    "https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22527.pdf#page=43",
    "https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22508.pdf#page=19",
    "https://archive.coritiba.com.br/arq/sanfonas/lt/content/1981.html",
]
CASES = {
    "Atlético-PR": ("athletico_pr", "PR", "Clube ATLÉTICO Paranaense (Curitiba-PR)", "A"),
    "Guarani": ("guarani", "SP", "GUARANI Futebol Clube (Campinas-SP)", "B"),
    "Sport": ("sport", "PE", "SPORT Club do RECIFE (Recife-PE)", "D"),
    "Coritiba": ("coritiba", "PR", "CORITIBA Football Club (Curitiba-PR)", "A"),
}
SURVIVORS = {"Vitória": (1, 10), "Bahia": (2, 10)}


def lines(data):
    return [" ".join(s.split()) for s in _archive_lines(data)]


def replay(a, b):
    src, dest = map(lines, (a, b))
    if not all(any("You are free to copy this document" in row for row in rows) for rows in (src, dest)):
        raise ValueError("Licença do acervo ausente")
    playoff = src[src.index("Relegation Tournament"):src.index("Final")]
    table = playoff[playoff.index("Table")+1:]
    matches = [m.groups() for x in table if (m:=re.fullmatch(
        r"(\d+)-(.*?) (\d+) (\d+) (\d+) (\d+) (\d+)-\s*(\d+) (\d+)( Relegated)?", x))]
    if [x[1] for x in matches] != ["Vitória", "Bahia", "Atlético-PR", "Guarani", "Sport"]:
        raise ValueError("Composição do pentagonal divergente")
    accepted = []
    for expected_pos, match in enumerate(matches, 1):
        pos, name, played, wins, draw, loss, _gf, _ga, pts, mark = match
        pos, played, wins, draw, loss, pts = map(int, (pos, played, wins, draw, loss, pts))
        if pos != expected_pos or wins + draw + loss != 8 or played != 8 or 2 * wins + draw != pts:
            raise ValueError("Campanha da fase de descenso divergente")
        if name in SURVIVORS:
            if mark or (pos, pts) != SURVIVORS[name]:
                raise ValueError("Posição de clube que permaneceu divergente")
            continue
        if not mark or pos not in {3, 4, 5}:
            raise ValueError("Resultado do pentagonal divergente")
        accepted.append(dict(name=name,kind="sporting_pentagonal",position_in_group=pos,points_in_group=pts))
    # O clube não integra a fase de descenso. A tabela final de origem, a imprensa de dezembro
    # e a história institucional corroboram o desfecho administrativo, sem aceitar a sanção inicial.
    final=src[src.index("Final Table"):]
    if not any(re.fullmatch(r"22-Coritiba \d.* \d+\*",x) for x in final):
        raise ValueError("Caso Coritiba fora da tabela de origem")
    accepted.append(dict(name="Coritiba",kind="administrative",position_in_group=None,points_in_group=None))
    first = dest[dest.index("First Phase"):dest.index("Second Phase")]
    for row in accepted:
        cid, uf, member, expected = CASES[row["name"]]
        at = [i for i,line in enumerate(first) if line==member]
        if len(at)!=1:
            raise ValueError("Identidade não localizada de forma única na divisão seguinte")
        group=next((x[-1] for x in reversed(first[:at[0]]) if re.fullmatch(r"Group [A-D]",x)),None)
        if group!=expected:
            raise ValueError("Grupo da divisão seguinte diverge")
        row.update(club_id=cid,state=uf,b_1990_group=group,b_member=member)
    return accepted


def admissible_evidence(club, aid):
    if club == "coritiba":
        return aid == AID_ADMINISTRATIVE
    return club in {"athletico_pr", "guarani", "sport"} and aid == AID_SPORTING


def reconcile(packet, a, b, catalogue):
    if packet["status"] != "candidate_only" or packet["corroboration"] != PROOF:
        raise ValueError("Escopo ou fonte de 1989 divergente")
    if packet["source_sha256"] != {"a_1989": sha256(a).hexdigest(), "b_1990": sha256(b).hexdigest()}:
        raise ValueError("Acervos de 1989–1990 divergentes")
    observed = replay(a, b)
    if packet["observed"] != observed:
        raise ValueError("Recibo altera o pentagonal ou o caso administrativo")
    if any(catalogue.get(row["club_id"]) != row["state"] for row in observed):
        raise ValueError("Identidade estadual do clube diverge")
    return observed


def load_accepted_a_b_1989(root=ROOT):
    root = Path(root)
    blob = (root / RECEIPT).read_bytes()
    if sha256(blob).hexdigest() != RECEIPT_SHA:
        raise ValueError("Recibo de 1989 alterado")
    packet = json.loads(blob)
    catalogue = {c["id"]: c["state"] for c in json.loads((root / "config/observatory.json").read_text())["clubs"]}
    with ZipFile(root / ARCHIVE) as ar:
        a = ar.read("br1989.bin")
    b = (root / "docs/evidence/rsssf-serie-b-1990-original.bin").read_bytes()
    rows = reconcile(packet, a, b, catalogue)
    eid = "relegation_a_b:1989"
    event = Edition(eid, "relegation_a_b", 1989, "CBF", "BR")
    evidence_ids = (AID_SPORTING, AID_ADMINISTRATIVE)
    evidence = [Evidence(aid, SOURCE, packet["source_sha256"]["a_1989"], "historical_archive")
                for aid in evidence_ids]
    decisions = []
    for row in rows:
        club = row["club_id"]
        admin = row["kind"] == "administrative"
        aid = AID_ADMINISTRATIVE if admin else AID_SPORTING
        if not admissible_evidence(club, aid):
            raise ValueError("Mecanismo de descenso não corresponde ao clube")
        reason = ("Descenso administrativo corroborado e presença na Série B de 1990; não participou do pentagonal."
                  if admin else "Um dos três últimos no pentagonal e presença na Série B de 1990 corroborada.")
        decisions.append(Decision(f"serie-a-descenso-1989-{club}-fato-v1", eid, club, "relegated", aid,
                                  "igfb:validacao-documental-v1", "2026-12-12T19:33:00Z", reason))
    with TemporaryDirectory(prefix="igfb-descenso-1989-") as temp:
        archive_root = Path(temp)
        for aid in evidence_ids:
            (archive_root / f"{aid}.bin").write_bytes(a)
        return tuple(materialize_approved(decisions, [event], evidence, archive_root=archive_root))
