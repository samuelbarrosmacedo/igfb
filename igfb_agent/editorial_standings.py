"""Gera as tabelas da consulta pública. Não alimenta homologação nem pontuação."""
import json


from .serie_a_identity_review import COPA_FINAL_CATALOG_ONLY, resolve_rows
from .serie_a_standings_review import ROOT, build_review

CBF_2026 = "https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2026?doc=Tabela+Detalhada"
# Classificação final com 38 jogos; preservar ordem e desempates da CBF.
TABLE_2026_RECEIPT = "docs/evidence/serie-a-2026-classificacao-final-cbf.json"
DISPLAY_2026 = {
    "flamengo": "Flamengo",
    "palmeiras": "Palmeiras",
    "cruzeiro": "Cruzeiro",
    "fluminense": "Fluminense",
    "bahia": "Bahia",
    "athletico_pr": "Athletico-PR",
    "santos": "Santos",
    "bragantino": "Red Bull Bragantino",
    "vasco": "Vasco",
    "atletico_mg": "Atlético-MG",
    "sao_paulo": "São Paulo",
    "corinthians": "Corinthians",
    "coritiba": "Coritiba",
    "vitoria": "Vitória",
    "mirassol": "Mirassol",
    "gremio": "Grêmio",
    "botafogo": "Botafogo",
    "internacional": "Internacional",
    "remo": "Remo",
    "chapecoense": "Chapecoense",
}

def load_table_2026(root=ROOT):
    packet = json.loads((root / TABLE_2026_RECEIPT).read_text())
    if (packet["edition"], packet["source_url"], packet["published_cutoff"], packet["editorial_only"]) != (
        "brasileirao:2026", CBF_2026, 2025, True
    ):
        raise ValueError("Consulta de 2026 fora do escopo")
    raw = packet["rows"]
    if [r["position"] for r in raw] != list(range(1, 21)) or len({r["club_id"] for r in raw}) != 20 or len({r["cbf_id"] for r in raw}) != 20:
        raise ValueError("A Série A 2026 exige 20 cadastros distintos na ordem da fonte")
    if any(r["games"] != 38 or r["wins"] + r["draws"] + r["losses"] != r["games"]
           or 3*r["wins"]+r["draws"] != r["points"]
           or r["goals_for"]-r["goals_against"] != r["goal_difference"] for r in raw):
        raise ValueError("Os totais de uma linha da CBF divergem")
    sums={k: sum(r[k] for r in raw) for k in ("games","wins","draws","losses","goals_for","goals_against")}
    if sums != packet["totals"] or sums["games"] != 760 or sums["wins"] != sums["losses"] or sums["goals_for"] != sums["goals_against"]:
        raise ValueError("A tabela não concilia os totais do campeonato")
    return [[r["position"], DISPLAY_2026[r["club_id"]], r["club_id"], r["points"], r["games"], r["goal_difference"]]
            for r in raw]


# Fichas de Copa que também podem abrir nessas linhas exatas da Série A.
# Não muda o resolver esportivo nem cria um alias global.
COPA_CARDS_IN_SERIE_A = {
    (2003, 11, "Figueirense"): "figueirense",
    (2004, 11, "Figueirense"): "figueirense",
    (2005, 16, "Figueirense"): "figueirense",
    (2005, 22, "Brasiliense"): "brasiliense",
    (2006, 7, "Figueirense"): "figueirense",
    (2007, 13, "Figueirense"): "figueirense",
    (2008, 17, "Figueirense"): "figueirense",
    (2009, 18, "Santo André"): "santo_andre",
    (2011, 7, "Figueirense"): "figueirense",
    (2012, 20, "Figueirense"): "figueirense",
    (2014, 13, "Figueirense"): "figueirense",
    (2015, 16, "Figueirense"): "figueirense",
    (2016, 18, "Figueirense"): "figueirense",
}


def build_standings():
    clubs = {r["id"]: r["name"] for r in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
    tables = build_review()["tables"]
    links = {(r["year"], r["position"]): r for r in resolve_rows(tables, set(clubs))}
    result = []
    linked_copa = set()
    for table in tables:
        assert table["approved"] is False
        year = table["year"]
        items = []
        for row in table["rows"]:
            i = row["position"]
            ref = links[year, i]
            assert ref["source_club"] == row["source_club"] and ref["approved"] is False
            cid = ref["club_id_candidate"]
            # A ficha deve existir para abrir na consulta. Isso não muda
            # o estado do candidato usado na revisão esportiva.
            if cid in COPA_FINAL_CATALOG_ONLY:
                row_key = (year, i, row["source_club"])
                if table["source_kind"] == "archived_rsssf" and COPA_CARDS_IN_SERIE_A.get(row_key) == cid and cid in clubs:
                    linked_copa.add(row_key)
                else:
                    cid = None
            else:
                cid = cid if cid in clubs else None
            name = clubs[cid] if cid and cid != "gremio_barueri" else row["source_club"]
            items.append([i, name, cid, row["points"], row["played"], row["goals_for"] - row["goals_against"]])
        assert [r[0] for r in items] == list(range(1, len(items) + 1))
        result.append(dict(year=year, source=table["source_url"],
                           publisher="CBF" if table["source_kind"]=="cbf_normalized_final_table" else "RSSSF Brasil",
                           rows=items))
    if linked_copa != COPA_CARDS_IN_SERIE_A.keys():
        raise ValueError("A tabela já não corresponde aos vínculos editoriais revisados")
    table_2026 = load_table_2026()
    assert all(r[2] in clubs for r in table_2026)
    result.append(dict(year=2026,source=CBF_2026,publisher="CBF",rows=table_2026))
    assert [x["year"] for x in result] == list(range(2003, 2027))
    return result


if __name__ == "__main__":
    dest = ROOT / "web/src/data/editorial-standings.json"
    dest.write_text("[\n" + ",\n".join(json.dumps(t, ensure_ascii=False, separators=(",", ":"))
                                       for t in build_standings()) + "\n]\n", encoding="utf-8")
