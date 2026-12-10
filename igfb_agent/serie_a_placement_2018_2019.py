"""Document third/fourth from the final Série A table, not sporting eligibility."""
from hashlib import sha256
import re
from pathlib import Path
from zipfile import ZipFile

from .serie_a_documentary_crosscheck import FIELDS
from .serie_a_identity_review import build_identity_review
from .serie_a_runner_up_packet import SUPPLEMENT, verified_supplement_final_section
from .serie_a_standings_review import CBF_FINAL_URL, ROOT, build_review

# CBF final group 2018, positions 3 and 4; transcribed facts, not publisher bytes.
# Field order: position, points, played, wins, draws, losses, goals for, goals against.
CBF_2018 = ((3, 69, 38, 19, 12, 7, 51, 29), (4, 66, 38, 18, 12, 8, 48, 27))
NAMES = {
    2018: ((3, "Internacional/RS", "internacional"), (4, "Grêmio/RS", "gremio")),
    2019: ((3, "Palmeiras", "palmeiras"), (4, "Grêmio", "gremio")),
}
ROW = re.compile(r"^\s*([34])\.([^\n]+?)\s{2,}(38)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)-(\d+)\s+(\d+)(?:\s|$)", re.M)


def _supplement_positions(raw):
    body = verified_supplement_final_section(2019, raw)
    result = []
    for m in ROW.finditer(body):
        pos, club, played, wins, draws, losses, gf, ga, points = m.groups()
        result.append((club.strip(), tuple(map(int, (pos, points, played, wins, draws, losses, gf, ga)))))
    if [facts[0] for _, facts in result] != [3, 4]:
        raise ValueError("Terceiro/quarto ausentes ou duplicados na tabela final da Série A")
    return result


def build_placement_review(root=ROOT):
    root = Path(root)
    tables = {t["year"]: t for t in build_review(root)["tables"] if t["year"] in NAMES}
    ids = [r for r in build_identity_review(root)["rows"] if r["year"] in NAMES and r["position"] in (3, 4)]
    if len(ids) != 4 or any(r["status"] != "catalog_candidate" or r["approved"] is not False for r in ids):
        raise ValueError("Identidades de 2018–2019 não resolvidas")
    with ZipFile(root / SUPPLEMENT) as z:
        raw_2019 = z.read("braz2019.html")
    editions = []
    for year, expected in NAMES.items():
        t = tables[year]
        if t["approved"] is not False:
            raise ValueError("Tabela factual não pode vir homologada")
        base = [(r["source_club"], tuple(r[f] for f in FIELDS)) for r in t["rows"][2:4]]
        rsssf = base if year == 2018 else _supplement_positions(raw_2019)
        cbf = CBF_2018 if year == 2018 else tuple(facts for _, facts in base)
        if t["source_kind"] != ("archived_rsssf" if year == 2018 else "cbf_normalized_final_table"):
            raise ValueError("Procedência divergente")
        if (tuple(facts for _, facts in rsssf) != cbf
                or (year == 2019 and base != rsssf)
                or tuple((facts[0], name) for name, facts in rsssf) != tuple((p, n) for p, n, _ in expected)
                or [(r["position"], r["club_id_candidate"]) for r in ids if r["year"] == year]
                != [(p, c) for p, _, c in expected]):
            raise ValueError("Posições, números ou identidades divergem entre fontes")
        editions.append({
            "year": year, "edition_id": t["edition_id"],
            "third_club_id": expected[0][2], "fourth_club_id": expected[1][2],
            "cbf_url": CBF_FINAL_URL.format(year),
            "rsssf_url": t["source_url"] if year == 2018 else "https://www.rsssf.org/tablesb/braz2019.html",
            "rsssf_original_sha256": t["sha256"] if year == 2018 else sha256(raw_2019).hexdigest(),
        })
    return {"editions": editions, "positions_documented": 2 * len(editions),
            "approved_results": 0, "ranking_authorized": False}
