"""Reproduz o aceite interno de terceiros e quartos de 2003–2025."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from .decisions import Decision, materialize_approved
from .registry import Edition, Evidence
from .serie_a_documentary_crosscheck import FIELDS, RSSSF_2021
from .serie_a_modern_placement_ledger import ROOT, verify_ledger
from .serie_a_placement_2018_2019 import _supplement_positions
from .serie_a_runner_up_packet import SUPPLEMENT
from .serie_a_standings_review import ARCHIVE, build_review, parse_table

ORIGINAL_2021 = "docs/evidence/rsssf-serie-a-2021-original.bin"
DIGEST_2021 = "e358b1201e44a7573b42f0482c982dfbb233e7aa33d517d51a1c552b5a97afb2"


def read_complete_2021(raw):
    if sha256(raw).hexdigest() != DIGEST_2021:
        raise ValueError("O arquivo original da RSSSF de 2021 diverge")
    a, b = b'<a name="sa">', b'<a name="cb">'
    if raw.count(a) != 1 or raw.count(b) != 1 or raw.index(a) >= raw.index(b):
        raise ValueError("Limites da seção Série A de 2021 divergentes")
    return parse_table(raw[raw.index(a):raw.index(b)], 2021)


def load_accepted_modern_placements(root=ROOT):
    root = Path(root)
    official = {t["year"]: t["rows"] for t in build_review(root)["tables"]}
    report = verify_ledger(root)
    if report["approved_results"] != 0 or report["ranking_authorized"] is not False:
        raise ValueError("O dossiê documental não é uma fonte de pontos")
    archive_members = {}
    for path in (root / ARCHIVE, root / SUPPLEMENT):
        with ZipFile(path) as archive:
            for member in archive.namelist():
                payload = archive.read(member)
                archive_members[sha256(payload).hexdigest()] = payload
    archive_2021 = (root / ORIGINAL_2021).read_bytes()
    decisions, editions, evidence = [], [], []
    with TemporaryDirectory(prefix="igfb-evidence-placements-") as tmp:
        for ed in report["editions"]:
            y, eid = ed["year"], ed["edition_id"]
            sources = [s for s in ed["sources"] if s["digest_scope"] == "archived_original_bytes"]
            if y == 2021:
                if sources:
                    raise ValueError("O lote de 2021 está referenciando outro original")
                digest, url, payload = DIGEST_2021, RSSSF_2021, archive_2021
                parsed = read_complete_2021(payload)
                if (len(parsed) != 20 or len(official[y]) != 20
                        or [(x.position, x.source_club) for x in parsed[2:4]] != [(3, "Palmeiras"), (4, "Fortaleza")]
                        or any(tuple(getattr(a, f) for f in FIELDS) != tuple(b[f] for f in FIELDS)
                               for a, b in zip(parsed, official[y], strict=True))):
                    raise ValueError("Classificação de 2021 diverge entre original e tabela CBF")
            else:
                if len(sources) != 1 or sources[0]["sha256"] not in archive_members:
                    raise ValueError(f"Original não localizado no acervo de {y}")
                digest, url = sources[0]["sha256"], sources[0]["url"]
                payload = archive_members[digest]
                if y == 2019:
                    stats = [facts for _, facts in _supplement_positions(payload)]
                else:
                    stats = [tuple(getattr(x, f) for f in FIELDS) for x in parse_table(payload, y)[2:4]]
                if stats != [tuple(b[f] for f in FIELDS) for b in official[y][2:4]]:
                    raise ValueError(f"Terceira e quarta posições divergem do acervo de {y}")
            if bool(ed.get("administrative_difference")) != (y == 2016):
                raise ValueError("Ressalva administrativa de 2016 não preservada")
            if [r["position"] for r in ed["positions"]] != [3, 4]:
                raise ValueError("O lote precisa de terceiro e quarto distintos")
            aid = f"serie-a-final-original-{y}"
            (Path(tmp) / f"{aid}.bin").write_bytes(payload)
            editions.append(Edition(eid, "brasileirao", y, "CBF", "BR"))
            evidence.append(Evidence(aid, url, digest, "historical_archive"))
            corroboration = next(s["url"] for s in ed["sources"] if s["url"] != url)
            for r, role in zip(ed["positions"], ("third", "fourth"), strict=True):
                rationale = f"Posição da tabela final cruzada com {corroboration}."
                if y == 2016 and role == "fourth":
                    rationale += " A posição é igual, mas os totais da FGF e RSSSF divergem pelo tratamento do jogo não disputado."
                decisions.append(Decision(f"serie-a-{y}-{role}-documental-v1", eid, r["club_id"], role,
                                          aid, "igfb:validacao-documental-v1", "2026-12-12T16:00:00Z", rationale))
        if len(editions) != 23 or len(decisions) != 46:
            raise ValueError("Escopo de 23 edições e 46 posições não reproduzido")
        return materialize_approved(decisions, editions, evidence, archive_root=tmp)
