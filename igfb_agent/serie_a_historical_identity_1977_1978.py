"""Propostas de identidade para 1977–1978 sem edição da fonte ou do catálogo."""
from collections import Counter, defaultdict
import json

from .serie_a_historical_identity_completion import build_review as prior_review
from .serie_a_historical_identity_1975_1976 import apply_institutional_anchor
from .serie_a_participation_1977_1978 import ROOT, build_review as participation_review

from .serie_a_historical_identity_1979_1986 import SOURCES as IDENTITY_SOURCES

FINAL_IDENTITY_SOURCES = {
    **IDENTITY_SOURCES,
    "america_rio_preto": "https://futebolpaulista.com.br/Repositorio/Noticia/16850/16850_1.pdf#page=18",
    "flamengo_pi": "https://www.ffp-pi.com.br/assets/uploads/157364817384.pdf#page=1",
    "vitoria_es": "https://www.futebolcapixaba.com/arquivo/vitoria-lanca-novo-site-2/",
    "sport": "https://www.cbf.com.br/futebol-brasileiro/noticias/campeonato-brasileiro-serie-b/a/sport-completa-119-anos-de-historia",
}

KEYS = ("source_name", "source_location", "source_uf")
PROVENANCE = ("year", "edition_id", "evidence_id", "source_url", "archived_sha256")


# Os mesmos nomes, localidades, UFs e rótulos já têm âncoras
# institucionais no lote seguinte. As coordenadas são fixas por edição.
CONTINUITY = {
    ("Botafogo FC", "João Pessoa-PB", "PB", "Botafogo-PB"): ("botafogo_pb", "B", "B"),
    ("Americano FC", "Campos-RJ", "RJ", "Americano"): ("americano_campos", "D", "F"),
    ("Sampaio Corrêa FC", "São Luís-MA", "MA", "Sampaio Corrêa"): ("sampaio_correa", "C", "E"),
    ("Nacional Fast Clube", "Manaus-AM", "AM", "Fast"): ("fast_am", "F", "F"),
    ("Treze FC", "Campina Grande-PB", "PB", "Treze"): ("treze", "B", None),
    ("Goytacaz FC", "Campos-RJ", "RJ", "Goytacaz"): ("goytacaz", "D", None),
    ("AD Confiança", "Aracaju-SE", "SE", "Confiança"): ("confianca", "E", None),
    ("Fluminense FC", "Feira de Santana-BA", "BA", "Fluminense-BA"): ("fluminense_feira", "E", None),
    ("Grêmio de Esp. Maringá", "Maringá-PR", "PR", "Grêmio Maringá"): ("gremio_maringa", None, "A"),
    ("Colorado EC", "Curitiba-PR", "PR", "Colorado"): ("colorado_curitiba", None, "A"),
    ("Villa Nova AC", "Nova Lima-MG", "MG", "Villa Nova-MG"): ("villa_nova_mg", None, "B"),
    ("Campinense Clube", "Campina Grande-PB", "PB", "Campinense"): ("campinense", None, "B"),
    ("Brasília EC", "Brasília-DF", "DF", "Brasília"): ("brasilia_ec", None, "C"),
    ("Vila Nova FC", "Goiânia-GO", "GO", "Vila Nova-GO"): ("vila_nova_go", None, "C"),
    ("Moto Clube", "São Luís-MA", "MA", "Moto Clube"): ("moto_club", None, "E"),
    ("River AC", "Teresina-PI", "PI", "River"): ("river_pi", None, "E"),
    ("Rio Branco AC", "Cariacica-ES", "ES", "Rio Branco"): ("rio_branco_es", None, "C"),
    ("Itabuna AC", "Itabuna-BA", "BA", "Itabuna"): ("itabuna_ec", None, "D"),
    ("Nacional Futebol Clube", "Manaus-AM", "AM", "Nacional"): ("nacional_am", None, "F"),
    ("Operário FC", "Campo Grande-MT", "MT", "Operário/CG-MT"): ("operario_campo_grande", None, "C"),
    ("América FC", "São José do Rio Preto-SP", "SP", "América-SP"): ("america_rio_preto", None, "E"),
    ("EC Flamengo", "Teresina-PI", "PI", "Flamengo-PI"): ("flamengo_pi", None, "E"),
}

# As fontes da partida são distintas das âncoras institucionais.
DRAW_1978 = "https://hemeroteca-pdf.bn.gov.br/829587/per829587_1978_00101.pdf#page=2"
DRAW_ANCHORS = {"brasil_pelotas", "xv_piracicaba", "nacional_am", "operario_campo_grande",
                "america_rio_preto", "flamengo_pi"}
# Identidade cotejada com a lista contemporânea e com a tabela/jogos.
# Não simular campos de elenco para preencher omissões do arquivo.
MATCH_ONLY_1978 = {"Santa Cruz": "santa_cruz", "Sport": "sport"}
SPFC_1977 = "https://www.saopaulofc.net/campeao-brasileiro-de-1977/"
SPFC_COORDINATES_1977 = {
    ("Clube Náutico Capibaribe", "Recife-PE", "PE", "Náutico", "Náutico", "B"): "nautico",
    ("Santa Cruz FC", "PE", "PE", "Santa Cruz", "Santa Cruz", "B"): "santa_cruz",
    ("EC XV de Novembro", "Piracicaba-SP", "SP", "XV de Novembro", "XV/Novembro (P)", "B"):
        "xv_piracicaba",
    ("Brasília EC", "DF", "DF", "Brasília", "Brasília", "D"): "brasilia_ec",
}
CBD_DRAW_1977 = "https://hemeroteca.ciasc.sc.gov.br/oestadofpolis/1977/EST197718832.pdf#page=8"
NATIONAL_FIXTURES_1977 = "https://hemeroteca.ciasc.sc.gov.br/oestadofpolis/1977/EST197718854.pdf#page=3"
FIRST_ROUND_1977 = "https://hemeroteca.ciasc.sc.gov.br/oestadofpolis/1977/EST197718849.pdf#page=8"
SECOND_PHASE_1977 = "https://hemeroteca.ciasc.sc.gov.br/oestadofpolis/1977/EST197718905.pdf#page=15"
PRESS_COORDINATES_1977 = {
    ("Goiânia EC", "GO", "GO", "Goiânia", "Goiânia", "D"): ("goiania", FIRST_ROUND_1977),
    ("Vila Nova FC", "Goiânia-GO", "GO", "Vila Nova", "Vila Nova", "D"):
        ("vila_nova_go", FIRST_ROUND_1977),
    ("Vitória FC", "ES", "ES", "Vitória-ES", "Vitória-ES", "E"):
        ("vitoria_es", SECOND_PHASE_1977),
    ("Nacional Futebol Clube", "Manaus-AM", "AM", "Nacional", "Nacional", "F"):
        ("nacional_am", FIRST_ROUND_1977),
    ("Uberaba SC", "MG", "MG", "Uberaba", "Uberaba", "F"): ("uberaba", FIRST_ROUND_1977),
    ("Grêmio de Esportes Maringá", "PR", "PR", "Grêmio Maringá", "Grêmio Maringá", "A"):
        ("gremio_maringa", CBD_DRAW_1977),
    ("Joinville EC", "SC", "SC", "Joinville", "Joinville", "A"):
        ("joinville", CBD_DRAW_1977),
    ("Ríver AC", "Teresina-PI", "PI", "Ríver", "Ríver", "C"):
        ("river_pi", NATIONAL_FIXTURES_1977),
    ("EC Flamengo", "Teresina-PI", "PI", "Flamengo-PI", "Flamengo-PI", "C"):
        ("flamengo_pi", NATIONAL_FIXTURES_1977),
}
SPLIT_LABELS_1978 = {
    ("GE Brasil", "Pelotas-RS", "RS", "Brasil", "Brasil (Pelotas)", "A"): "brasil_pelotas",
    ("EC XV de Novembro", "Piracicaba-SP", "SP", "XV de Novembro", "XV de Novembro (Pir.)", "F"):
        "xv_piracicaba",
}
FIXTURE_ANCHORS = {
    (1978, "rio_branco_es"): "https://hemeroteca-pdf.bn.gov.br/829587/per829587_1978_00104.pdf#page=2",
    (1978, "itabuna_ec"): "https://jornaisdesergipe.ufs.br/bitstream/123456789/45755/1/Jornal%20da%20Cidade%201978.05.14.pdf#page=12",
}


def _coordinates(row, match_label):
    return tuple(row.get(key) for key in KEYS) + (match_label,)


def apply_overlay(prior, current):
    if (prior["proposed_count"], prior["approved_results"], prior["ranking_authorized"],
            current["participation_candidates"], current["approved_results"], current["ranking_authorized"]
            ) != (50, 0, False, 136, 0, False):
        raise ValueError("Bases documentais divergentes")
    refs = defaultdict(list)
    for row in prior["rows"]:
        label = row.get("match_name") or row.get("game_label")
        key = _coordinates(row, label)
        if (all(key) and row["club_id"] is None and row["club_id_candidate"]
                and row["approved"] is False and row.get("roster_listed", True) is True):
            refs[key].append(row)
    counts, rows = Counter(), []
    for edition in current["editions"]:
        for raw in edition["participants"]:
            if raw["approved"] is not False:
                raise ValueError("A participação deve continuar candidata")
            row = {**raw, **{k: edition[k] for k in PROVENANCE}, "club_id_candidate": None,
                   "identity_method": None, "identity_precedents": [], "identity_anchor_url": None}
            label = row["match_name"]
            if row["club_id"] is None and row["roster_listed"] is True and label == row["source_table_name"]:
                hits = refs.get(_coordinates(row, label), [])
                ids = {h["club_id_candidate"] for h in hits}
                if len(ids) > 1:
                    raise ValueError("Identidades propostas conflitantes")
                if hits:
                    row["club_id_candidate"] = next(iter(ids))
                    row["identity_method"] = "exact_roster_place_uf_and_match_label_continuity"
                    row["identity_precedents"] = [
                        {k: hit[k] for k in (*PROVENANCE, "identity_evidence_url")} for hit in hits
                    ]
                    if any(not (h["identity_evidence_url"] or "").startswith("https://")
                           for h in row["identity_precedents"]):
                        raise ValueError("Precedente sem URL de identidade")
                    counts[row["year"]] += 1
                if apply_institutional_anchor(row, _coordinates(row, label)):
                    counts[row["year"]] += 1
                slot = CONTINUITY.get(_coordinates(row, label))
                if slot and slot[row["year"] - 1976] is not None and row["source_group"] == slot[row["year"] - 1976]:
                    cid = slot[0]
                    if row["club_id_candidate"] is not None:
                        raise ValueError("Identidade histórica já proposta")
                    row.update(club_id_candidate=cid,
                               identity_method="exact_roster_place_uf_and_institutional_anchor",
                               identity_anchor_url=FINAL_IDENTITY_SOURCES[cid])
                    if fixture := FIXTURE_ANCHORS.get((row["year"], cid)):
                        row["identity_fixture_url"] = fixture
                    if (row["year"], cid) == (1978, "itabuna_ec"):
                        row["identity_edition_guide_url"] = "https://placar.com.br/revista/edicao-413/"
                    if row["year"] == 1978 and cid in DRAW_ANCHORS:
                        row["identity_draw_url"] = DRAW_1978
                    counts[row["year"]] += 1
            if row["year"] == 1978 and row["roster_listed"] is True and row["club_id"] is None:
                cid = SPLIT_LABELS_1978.get((*_coordinates(row, label), row["source_table_name"],
                                              row["source_group"]))
                if cid:
                    if row["club_id_candidate"] is not None:
                        raise ValueError("Identidade histórica já proposta")
                    row.update(club_id_candidate=cid,
                               identity_method="exact_split_labels_and_institutional_anchor",
                               identity_anchor_url=FINAL_IDENTITY_SOURCES[cid], identity_draw_url=DRAW_1978)
                    counts[1978] += 1
            # A ficha arquivada usa rótulos distintos na tabela e nos jogos.
            # Fixe ambos, bem como o grupo, para não aproximar homônimos.
            if (row["year"], *_coordinates(row, label), row["source_table_name"],
                    row["source_group"], row["roster_listed"], row["club_id"]) == (
                    1977, "Operário FC", "Campo Grande-MT", "MT", "Operário",
                    "Operário/CG", "A", True, None):
                row.update(club_id_candidate="operario_campo_grande",
                           identity_method="exact_roster_place_uf_and_institutional_anchor",
                           identity_anchor_url="https://www.saopaulofc.net/campeao-brasileiro-de-1977/")
                counts[1977] += 1
            if (row["year"], *_coordinates(row, label)[:3], row["source_group"],
                    row["roster_listed"], row["club_id"]) == (1978, None, None, None, "B", False, None):
                cid = MATCH_ONLY_1978.get(label) if label == row["source_table_name"] else None
                if cid:
                    row.update(club_id_candidate=cid, identity_method="exact_group_and_match_sheet_no_roster",
                               identity_anchor_url=FINAL_IDENTITY_SOURCES[cid], identity_draw_url=DRAW_1978)
                    counts[1978] += 1
            if row["year"] == 1977 and row["roster_listed"] is True and row["club_id"] is None:
                cid = SPFC_COORDINATES_1977.get((*_coordinates(row, label), row["source_table_name"],
                                                      row["source_group"]))
                if cid:
                    if row["club_id_candidate"] is not None:
                        raise ValueError("Identidade histórica já proposta")
                    row.update(club_id_candidate=cid, identity_method="archived_roster_and_opponent_match",
                               identity_anchor_url=FINAL_IDENTITY_SOURCES[cid], identity_fixture_url=SPFC_1977)
                    counts[1977] += 1
            if row["year"] == 1977 and row["roster_listed"] is True and row["club_id"] is None:
                hit = PRESS_COORDINATES_1977.get((*_coordinates(row, label), row["source_table_name"],
                                                 row["source_group"]))
                if hit:
                    if row["club_id_candidate"] is not None:
                        raise ValueError("Identidade histórica já proposta")
                    cid, source = hit
                    row.update(club_id_candidate=cid, identity_method="archived_roster_and_contemporary_press",
                               identity_anchor_url=FINAL_IDENTITY_SOURCES[cid], identity_fixture_url=source)
                    counts[1977] += 1
            rows.append(row)
    canonical = [(r["edition_id"], r["club_id"]) for r in rows if r["club_id"] is not None]
    proposals = [r for r in rows if r["club_id_candidate"] is not None]
    if (len(rows) != 136 or len(canonical) != 43 or counts != {1977: 40, 1978: 53}
            or set(canonical) & {(r["edition_id"], r["club_id_candidate"]) for r in proposals}
            or {cid for _, cid in canonical} & {r["club_id_candidate"] for r in proposals} != {"sport"}
            or len({(r["edition_id"], r["club_id_candidate"]) for r in proposals}) != len(proposals)):
        raise ValueError("Cobertura ou segregação divergente")
    return {"schema_version": 1, "scope": "historical_identity_overlay_1977_1978", "rows": rows,
            "canonical_count": 43, "base_null_count": 93, "proposed_count": len(proposals),
            "remaining_unproposed_count": 93 - len(proposals), "proposed_by_year": dict(counts),
            "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    return apply_overlay(prior_review(root=root), participation_review(root=root))


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
