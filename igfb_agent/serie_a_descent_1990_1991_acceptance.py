"""Registra somente descensos efetivos; não aceita placares, posições nem pontos."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json
import re

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .serie_a_historical_placement_1997_1999 import ARCHIVE, _archive_lines

ROOT = Path(__file__).resolve().parents[1]
RECEIPT = "docs/evidence/serie-a-descensos-1990-1991-recibos.json"
RECEIPT_DIGEST = "4ceed998c51b399190e156bf128ad955654ff41183ec38fb6d6ebbb37e3a6007"
CASES = {
    1990: {
        'São José': ('SÃO JOSÉ Esporte Clube (São José dos Campos-SP)', 'Group 7', 'sao_jose_sp', 'SP'),
        'Internacional-SP': ('Associação Atlética INTERNACIONAL (Limeira-SP)', 'Group 6', 'inter_limeira', 'SP'),
    },
    1991: {
        'Grêmio': ('GRÊMIO Foot-ball Porto Alegrense (Porto Alegre-RS)', 'Group IV', 'gremio', 'RS'),
        'Vitória': ('Esporte Clube VITÓRIA (Salvador-BA)', 'Group II', 'vitoria', 'BA'),
    },
}
PROOF = {
    1990: {
        "https://www.meon.com.br/noticias/meon/esporte/regional/derrota-na-ultima-rodada-e-rebaixamento-do-tapetao-fecham-especial-sobre-o-sao-jose",
        "https://www1.folha.uol.com.br/fsp/esporte/fk1412200305.htm",
    },
    1991: {
        "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1991/05/DIARIO_DA_MANHA_1991_05_26.pdf#page=11",
        "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1991/05/DIARIO_DA_MANHA_1991_05_14.pdf#page=11",
    },
}
RELEGATED = re.compile(r'\d+-(.*?) (\d+) (\d+) (\d+) (\d+) \d+-\d+ (\d+) Relegated')


def archive_id(year):
    return f"serie-a-descenso-{year}-fato-documental"


def _lines(payload):
    return [' '.join(x.split()) for x in _archive_lines(payload)]


def reconcile(packet, a, b, catalogue):
    year = packet["year"]
    bh = "www.rsssfbrasil.com" if year == 1990 else "rsssfbrasil.com"
    if (
        packet["archive_a"] != sha256(a).hexdigest()
        or packet["archive_b"] != sha256(b).hexdigest()
        or packet["archive_a_url"] != f"https://www.rsssfbrasil.com/tablesae/br{year}.htm"
        or packet["archive_b_url"] != f"https://{bh}/tablesae/br{year+1}l2.htm"
    ):
        raise ValueError("Acervos de origem e destino divergentes")
    proof = packet["corroboration"]
    if set(proof) != PROOF[year] or not all(re.fullmatch(r"[a-f0-9]{64}", h) for h in proof.values()):
        raise ValueError("Fonte de corroboração do descenso divergente")
    source, destination = _lines(a), _lines(b)
    if not all(any('You are free to copy this document' in line for line in doc) for doc in (source, destination)):
        raise ValueError("Atribuição do acervo ausente")
    rows = [m.groups() for line in source if (m := RELEGATED.fullmatch(line))]
    if len(rows) != 2 or {r[0] for r in rows} != set(CASES[year]):
        raise ValueError("Descensos da Série A divergentes")
    result = []
    for name, *numbers in rows:
        played, wins, draws, losses, points = map(int, numbers)
        if played != 19 or wins + draws + losses != played or 2 * wins + draws != points:
            raise ValueError("Campanha da Série A diverge")
        participant, group, club_id, state = CASES[year][name]
        hits = [i for i, line in enumerate(destination) if line == participant]
        if len(hits) != 1:
            raise ValueError("Presença na Série B seguinte não é única")
        labels = [line for line in destination[:hits[0]] if line.startswith("Group ")]
        if not labels or labels[-1] != group or catalogue.get(club_id) != state:
            raise ValueError("Grupo de destino ou identidade do clube diverge")
        result.append(dict(source_name=name, next_group=group, next_participant=participant,
                           points=points, matches=played, wins=wins, draws=draws, losses=losses, club_id=club_id))
    if packet["observed"] != result:
        raise ValueError("Recibo de presença da Série B diverge")
    return [row["club_id"] for row in result]


def load_accepted_a_b_1990_1991(root=ROOT):
    root = Path(root)
    payload = (root / RECEIPT).read_bytes()
    if sha256(payload).hexdigest() != RECEIPT_DIGEST:
        raise ValueError("Recibo alterado")
    doc = json.loads(payload)
    if (
        doc["status"] != "documental_candidate" or doc["scope"] != "effective_relegation_only"
        or [p["year"] for p in doc["seasons"]] != [1990, 1991]
    ):
        raise ValueError("Escopo de aceite não reconhecido")
    clubs = {c["id"]: c["state"] for c in json.loads((root / "config/observatory.json").read_text())["clubs"]}
    accepted = []
    with ZipFile(root / ARCHIVE) as ar, TemporaryDirectory(prefix="igfb-descenso-1990-1991-") as temp:
        for packet in doc["seasons"]:
            year = packet["year"]
            aid = archive_id(year)
            eid = f"relegation_a_b:{year}"
            a = ar.read(f"br{year}.bin")
            b = (root / f"docs/evidence/rsssf-serie-b-{year+1}-original.bin").read_bytes()
            ids = reconcile(packet, a, b, clubs)
            archive_root = Path(temp)
            (archive_root / f"{aid}.bin").write_bytes(a)
            edition = Edition(eid, "relegation_a_b", year, "CBF", "BR")
            evidence = Evidence(aid, packet["archive_a_url"], packet["archive_a"], "historical_archive")
            decisions = [Decision(f"serie-a-descenso-{year}-{club}-fato-v1", eid, club, "relegated", aid,
                                  "igfb:validacao-documental-v1", "2026-12-12T19:16:00Z",
                                  "Descenso efetivo corroborado e presença na divisão seguinte, sem posição ou pontuação.")
                         for club in ids]
            accepted.extend(materialize_approved(decisions, [edition], [evidence], archive_root=archive_root))
    return tuple(accepted)
