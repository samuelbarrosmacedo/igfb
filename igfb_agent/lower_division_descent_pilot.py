"""Documentary 2025 pilot; no catalog linkage, scoring, or public export."""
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


def build_pilot():
    results = []
    seen = set()
    for origin, rule in EDITION.items():
        rows = ROWS[origin]
        if [r[0] for r in rows] != list(range(17, 21)):
            raise ValueError(f"Série {origin}: posições 17–20 esperadas, sem repetição")
        for position, club, uf, points, presence in rows:
            label = (club, uf)
            if label in seen or not club or len(uf) != 2 or points < 0 or not presence.startswith(CBF):
                raise ValueError(f"Registro documental inconsistente: {label!r}")
            seen.add(label)
            results.append(dict(origin=origin, event_year=2025, destination_year=2026,
                                position=position, club=club, uf=uf, points=points,
                                presence=presence, regulation=REC.format(origin, rule["page"]), **rule))
    return results


def render_pilot(rows):
    lines = [
        "# IGFB | Piloto documental de descensos B→C e C→D (2025)",
        "",
        "O descenso é da edição de **2025**. A participação em **2026** só corrobora o destino.",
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
            f"[CBF 2026]({r['presence']}) |"
        )
    lines += [
        "",
        "Regulamento, tabela e presença são evidências distintas da mesma instituição, não confirmações independentes.",
        "Rótulos com UF são identificações documentais, sem vincular IDs canônicos neste piloto.",
        "Sem inferência por mera ausência, generalização para outros anos, homologação pública ou efeito no ranking.",
        "",
        "Reprodução: `python -m igfb_agent.lower_division_descent_pilot`.",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(render_pilot(build_pilot()), end="")
