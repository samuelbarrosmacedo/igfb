"""Documentary 2024–2025 pilot; no catalog linkage, scoring, or public export."""
CBF = "https://www.cbf.com.br/futebol-brasileiro/"
REC = ("https://stcbfsiteprdimgbrs.blob.core.windows.net/img-site/cdn/"
       "REC%20-%20Brasileiro%20S%C3%A9rie%20{}%202025.pdf#page={}")
TABLE = CBF + "tabelas/campeonato-brasileiro/serie-{}/2025"
MATCH = CBF + "jogos/campeonato-brasileiro/serie-{}/2026/"
SECOND_C = CBF + "noticias/campeonato-brasileiro/serie-c/a/veja-detalhes-da-segunda-fase-da-serie-c"
FIFTH_D = (CBF + "noticias/campeonato-brasileiro/campeonato-brasileiro-serie-d/"
           "cbf-divulga-tabela-detalhada-da-5-fase-da-serie-d")

EDITION = {
    "B": dict(destination="C", phase="classificação final", article=5, page=6, table=TABLE.format("b")),
    "C": dict(destination="D", phase="primeira fase", article=6, page=5, table=TABLE.format("c") + "/1899?documento=IMT"),
}

# Rank comes from the corresponding CBF table, not from sorting tied points.
ROWS = {
    "B": [
        (17, "Ferroviária", "SP", 40, SECOND_C),
        (18, "Amazonas SAF", "AM", 36, MATCH.format("c") + "amazonas-saf-x-ypiranga/835056?view=alteracoes"),
        (19, "Volta Redonda", "RJ", 36, MATCH.format("c") + "inter-de-limeira-x-voltaco/835013"),
        (20, "Paysandu", "PA", 28, SECOND_C),
    ],
    "C": [
        (17, "CSA", "AL", 22, FIFTH_D),
        (18, "ABC", "RN", 18, FIFTH_D),
        (19, "Retrô", "PE", 14, MATCH.format("d") + "retro-x-sergipe/833987"),
        (20, "Tombense", "MG", 14, MATCH.format("d") + "tombense-x-ec-democrata/834239"),
    ],
}


_CBF_C_2025 = CBF + "tabelas/campeonato-brasileiro/serie-c/2025/1899"
_CBF_D_2025 = (CBF + "noticias/copa-do-brasil/sub-20/"
              "cbf-divulga-tabela-detalhada-da-segunda-fase-da-serie-d-do-campeonato-brasileiro")
_REC_MIRROR = "https://www.srgoool.com.br/downloads.php?id_anexo="
EDITION_2024 = {
    "B": dict(destination="C", phase="classificação final", article=5, page=6,
              table=CBF + "tabelas/campeonato-brasileiro/serie-b/2024?doc=Documentos+Gerais",
              regulation=_REC_MIRROR + "1497#page=6"),
    "C": dict(destination="D", phase="primeira fase", article=6, page=5,
              table=CBF + "tabelas/campeonato-brasileiro/serie-c/2024/1783",
              regulation=_REC_MIRROR + "1498#page=5"),
}
ROWS_2024 = {
    "B": [
        (17, "Ponte Preta", "SP", 38, _CBF_C_2025),
        (18, "Ituano", "SP", 37, _CBF_C_2025),
        (19, "Brusque", "SC", 36, _CBF_C_2025),
        (20, "Guarani", "SP", 33, _CBF_C_2025),
    ],
    "C": [
        (17, "Sampaio Corrêa", "MA", 19, _CBF_D_2025),
        (18, "Aparecidense", "GO", 16, _CBF_D_2025),
        (19, "Ferroviário", "CE", 15, _CBF_D_2025),
        (20, "São José", "RS", 11, _CBF_D_2025),
    ],
}


def build_pilot(year=2025):
    results = []
    seen = set()
    if year == 2025:
        rules, by_series = EDITION, ROWS
    elif year == 2024:
        rules, by_series = EDITION_2024, ROWS_2024
    else:
        raise ValueError(f"Edição sem evidência consolidada: {year}")
    for origin, rule in rules.items():
        rows = by_series[origin]
        if [r[0] for r in rows] != list(range(17, 21)):
            raise ValueError(f"Série {origin}: posições 17–20 esperadas, sem repetição")
        for position, club, uf, points, presence in rows:
            label = (club, uf)
            if label in seen or not club or len(uf) != 2 or points < 0 or not presence.startswith(CBF):
                raise ValueError(f"Registro documental inconsistente: {label!r}")
            seen.add(label)
            evidence = {**rule}
            if year == 2025:
                evidence["regulation"] = REC.format(origin, rule["page"])
            results.append(dict(origin=origin, event_year=year, destination_year=year + 1,
                                position=position, club=club, uf=uf, points=points,
                                presence=presence, **evidence))
    return results


def render_pilot(rows):
    years = {r["event_year"] for r in rows}
    if len(years) != 1:
        raise ValueError("O relatório precisa de uma única edição")
    year = next(iter(years))
    lines = [
        f"# IGFB | Piloto documental de descensos B→C e C→D ({year})",
        "",
        f"O descenso é da edição de **{year}**. A participação em **{year + 1}** só corrobora o destino.",
        "A Série B usa a classificação final; a Série C usa a primeira fase.",
        "A posição segue a tabela da CBF mesmo quando os pontos empatam.",
        "",
        "| Origem → destino | Fase | Posição | Clube | Pontos | Regra e tabela de origem | Presença no destino |",
        "| --- | --- | ---: | --- | ---: | --- | --- |",
    ]
    for r in rows:
        lines.append(
            f"| {r['origin']} → {r['destination']} | {r['phase']} | {r['position']} | {r['club']}-{r['uf']} | "
            f"{r['points']} | [REC, art. {r['article']}]({r['regulation']}); [tabela CBF]({r['table']}) | "
            f"[CBF {r['destination_year']}]({r['presence']}) |"
        )
    if year == 2024:
        lines += [
            "",
            "Os RECs são cópias espelhadas de documentos da CBF. Para a Série B, a [página oficial da versão final]("
            + CBF + "noticias/campeonato-brasileiro-serie-b/a/campeonato-brasileiro-serie-b-2024-rec-versao-final"
            + ") não ofereceu bytes comparáveis; não se afirma identidade entre versões.",
            "A CBF confirmou os quatro descensos em cada divisão: [Série B]("
            + CBF + "noticias/detalhes/campeonato-brasileiro-serie-b/"
            + "sport-ceara-e-mirassol-conquistam-o-acesso-a-elite-nordeste-pode-ter-cinco-times-no-brasileirao-de-2025"
            + ") e [Série C](" + CBF + "noticias/detalhes/competicoes-campeonato-brasileiro-serie-c/"
            + "confira-como-ficaram-os-grupos-da-segunda-fase-da-serie-c).",
        ]
    command = "python -m igfb_agent.lower_division_descent_pilot" + (" --year 2024" if year == 2024 else "")
    lines += [
        "",
        "Regulamento, tabela e presença são evidências distintas da mesma instituição, não confirmações independentes.",
        "Rótulos com UF são identificações documentais, sem vincular IDs canônicos neste piloto.",
        "Sem inferência por mera ausência, generalização para outros anos, homologação pública ou efeito no ranking.",
        "",
        f"Reprodução: `{command}`.",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, choices=(2024, 2025), default=2025)
    print(render_pilot(build_pilot(parser.parse_args().year)), end="")
