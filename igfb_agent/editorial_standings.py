"""Gera as tabelas da consulta pública. Não alimenta homologação nem pontuação."""
import json


from .serie_a_identity_review import COPA_FINAL_CATALOG_ONLY, resolve_rows
from .serie_a_standings_review import ROOT, build_review

CBF_2026 = "https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2026?doc=Tabela+Detalhada"
# Classificação da CBF consultada em 05/12/2026 após 38 jogos.
# Ordem da fonte: não recalcular desempates.
# Chave de catálogo, nome se a chave não existe no catálogo, pontos e saldo.
TABLE_2026 = (
    ("flamengo", "Flamengo", 82, 43),
    ("palmeiras", "Palmeiras", 75, 35),
    ("cruzeiro", "Cruzeiro", 72, 20),
    ("fluminense", "Fluminense", 63, 14),
    ("bahia", "Bahia", 60, 6),
    ("athletico_pr", "Athletico-PR", 58, 8),
    ("santos", "Santos", 56, 6),
    ("bragantino", "Red Bull Bragantino", 53, 5),
    ("vasco", "Vasco", 53, 0),
    ("atletico_mg", "Atlético-MG", 52, 1),
    ("sao_paulo", "São Paulo", 49, 1),
    ("corinthians", "Corinthians", 47, 4),
    ("coritiba", "Coritiba", 47, -11),
    ("vitoria", "Vitória", 44, -16),
    ("mirassol", "Mirassol", 44, -8),
    ("gremio", "Grêmio", 44, -8),
    ("botafogo", "Botafogo", 43, -16),
    ("internacional", "Internacional", 41, -4),
    ("remo", "Remo", 32, -25),
    ("chapecoense", "Chapecoense", 25, -37),
)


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
    assert len(TABLE_2026) == 20 and len({name for _,name,_,_ in TABLE_2026}) == 20
    assert all(cid is None or cid in clubs for cid, *_ in TABLE_2026)
    result.append(dict(year=2026,source=CBF_2026,publisher="CBF",
                       rows=[[i, name, cid, points, 38, diff]
                             for i,(cid,name,points,diff) in enumerate(TABLE_2026,1)]))
    assert [x["year"] for x in result] == list(range(2003, 2027))
    return result


if __name__ == "__main__":
    dest = ROOT / "web/src/data/editorial-standings.json"
    dest.write_text("[\n" + ",\n".join(json.dumps(t, ensure_ascii=False, separators=(",", ":"))
                                       for t in build_standings()) + "\n]\n", encoding="utf-8")
