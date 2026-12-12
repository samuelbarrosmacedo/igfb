"""Documentary 2019–2025 pilot; no catalog linkage, scoring, or public export."""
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


_CBF_C_2024 = CBF + "tabelas/campeonato-brasileiro/serie-c/2024/1783"
_CBF_D_2024 = CBF + "tabelas/campeonato-brasileiro/serie-d/2024/1785"
EDITION_2023 = {
    "B": dict(destination="C", phase="classificação final", article=5, page=5,
              table=CBF + "tabelas/campeonato-brasileiro/serie-b/2023",
              regulation="https://conteudo.cbf.com.br/cdn/202302/20230215213731_66.pdf#page=5",
              regulation_sha256="51d38fc205638906365202661c6aff943eed3bd4b1f225aa3608e5a080e5c3f3"),
    "C": dict(destination="D", phase="primeira fase", article=6, page=5,
              table=CBF + "tabelas/campeonato-brasileiro/serie-c/2023/1673",
              regulation="https://stcbfsiteprdimgbrs.blob.core.windows.net/img-site/cdn/202303/20230303171001_906.pdf#page=5",
              regulation_sha256="4383264e47d4fc59048fbcab1e4e8958e4d455204cdf1eae2c3ecf75328bbafa"),
}
ROWS_2023 = {
    "B": [
        (17, "Sampaio Corrêa", "MA", 39, _CBF_C_2024),
        (18, "Tombense", "MG", 37, _CBF_C_2024),
        (19, "Londrina", "PR", 31, _CBF_C_2024),
        (20, "ABC", "RN", 28, _CBF_C_2024),
    ],
    "C": [
        (17, "Manaus", "AM", 20, _CBF_D_2024),
        (18, "América", "RN", 19, _CBF_D_2024),
        (19, "Altos", "PI", 13, _CBF_D_2024),
        (20, "Pouso Alegre", "MG", 12, _CBF_D_2024),
    ],
}
# These are source-specific registration numbers, never IGFB IDs.
_CBF_2023_REGISTRATIONS = {
    ("B", 17): ("20056", "20056"), ("B", 18): ("34027", "34027"),
    ("B", 19): ("20069", "62726"), ("B", 20): ("20042", "20042"),
    ("C", 17): ("52844", "52844"), ("C", 18): ("20030", "62025"),
    ("C", 19): ("53914", "53914"), ("C", 20): ("34519", "34519"),
}
_2023_SAF_TRANSITIONS = {
    ("B", 19): "https://www.londrinaesporteclube.com.br/materiais/transparencia/Auditoria-Demonstracoes%20Financeiras%202024.pdf#page=16",
    ("C", 18): "https://fnf.org.br/america-comunica-transferencia-do-controle-acionario-da-saf-para-hi-pe",
}


_CBF_C_2023 = CBF + "tabelas/campeonato-brasileiro/serie-c/2023/1673"
_CBF_D_2023 = CBF + "tabelas/campeonato-brasileiro/serie-d/2023/1674"
_REC_2022 = "https://stcbfsiteprdimgbrs.blob.core.windows.net/img-site/cdn/202202/"
EDITION_2022 = {
    "B": dict(destination="C", phase="classificação final", article=5, page=5,
              table=CBF + "tabelas/campeonato-brasileiro/serie-b/2022",
              regulation=_REC_2022 + "20220211103838_651.pdf#page=5",
              regulation_sha256="e8e13eec82b2c46a49a166bb23d19b04a4fbc88080eff9b256338403d79962d3"),
    "C": dict(destination="D", phase="primeira fase", article=6, page=5,
              table=CBF + "tabelas/campeonato-brasileiro/serie-c/2022/1566",
              regulation=_REC_2022 + "20220210190227_421.pdf#page=5",
              regulation_sha256="ab07d9b73a133622a4f0328c9348c8fc0edf3daf7c927214bc3e09f2d481c1e1"),
}
ROWS_2022 = {
    "B": [
        (17, "CSA", "AL", 42, _CBF_C_2023),
        (18, "Brusque", "SC", 34, _CBF_C_2023),
        (19, "Operário Ferroviário", "PR", 34, _CBF_C_2023),
        (20, "Náutico", "PE", 30, _CBF_C_2023),
    ],
    "C": [
        (17, "Atlético Cearense", "CE", 19, _CBF_D_2023),
        (18, "Brasil de Pelotas", "RS", 17, _CBF_D_2023),
        (19, "Ferroviário", "CE", 16, _CBF_D_2023),
        (20, "Campinense", "PB", 16, _CBF_D_2023),
    ],
}
_CBF_2022_REGISTRATIONS = {
    ("B", 17): "20045", ("B", 18): "20233", ("B", 19): "20106", ("B", 20): "20023",
    ("C", 17): "35316", ("C", 18): "20090", ("C", 19): "20091", ("C", 20): "20060",
}


_CBF_C_2022 = CBF + "tabelas/campeonato-brasileiro/serie-c/2022/1566?documento=Ouvidoria"
_EDITION_2021 = {
    "B": dict(destination="C", phase="classificação final", article=5, page=5,
              table=CBF + "tabelas/campeonato-brasileiro/serie-b/2021",
              regulation=_REC_MIRROR + "1394#page=5",
              regulation_sha256="3ef90b581c51bec4b406342979b72cd6b960d4d16909df1fe76ff81ed7a42fd7"),
    "C": dict(destination="D", phase="primeira fase", article=6, page=5,
              table=CBF + "tabelas/campeonato-brasileiro/serie-c/2021/1453",
              regulation=_REC_MIRROR + "1393#page=5",
              regulation_sha256="390cdfc86f005190fbff2f72e73d0db88fb40f4b1322de0ec7e0712fbdcc3acc"),
}
# 2021 C has two regional groups. The positions are group ranks, not an overall 17–20.
ROWS_2021 = {
    "B": [
        (17, "Remo", "PA", 43, _CBF_C_2022),
        (18, "Vitória", "BA", 40, _CBF_C_2022),
        (19, "Confiança", "SE", 37, _CBF_C_2022),
        (20, "Brasil de Pelotas", "RS", 23, _CBF_C_2022),
    ],
    "C": [
        (("A", 9), "Jacuipense", "BA", 18, CBF + "jogos/campeonato-brasileiro/serie-d/2022/384126/sergipe-x-jacuipense/822418?view=escalacao"),
        (("A", 10), "Santa Cruz", "PE", 12, CBF + "jogos/campeonato-brasileiro/serie-d/2022/340808/santa-cruz-x-asa/822032?view=escalacao"),
        (("B", 9), "Paraná", "PR", 16, CBF + "jogos/campeonato-brasileiro/serie-d/2022/524563/parana-x-fc-cascavel/823139"),
        (("B", 10), "Oeste", "SP", 7, CBF + "jogos/undefined/oeste-x-leao-do-vale-cianorte/822076?view=documentos"),
    ],
}


_CBF_C_2021 = CBF + "tabelas/campeonato-brasileiro/serie-c/2021/1453"
_EDITION_2020 = {
    "B": dict(destination="C", phase="classificação final", article=5, page=6,
              table=CBF + "tabelas/campeonato-brasileiro/serie-b/2020",
              regulation=_REC_MIRROR + "1361#page=6",
              regulation_sha256="c4fb231bbc351522e308356463adff0f88ad27986e470531ee104006a6df2b1b"),
    "C": dict(destination="D", phase="primeira fase", article=6, page=5,
              table=CBF + "tabelas/campeonato-brasileiro/serie-c/2020/1372",
              regulation=_REC_MIRROR + "1362#page=5",
              regulation_sha256="1960383725ddffe9b1d11e376320e35b9943282edd5566441dc7812e290dc5fb"),
}
ROWS_2020 = {
    "B": [
        (17, "Figueirense", "SC", 39, _CBF_C_2021),
        (18, "Paraná", "PR", 37, _CBF_C_2021),
        (19, "Botafogo", "SP", 34, _CBF_C_2021),
        (20, "Oeste", "SP", 29, _CBF_C_2021),
    ],
    "C": [
        (("A", 9), "Treze", "PB", 19, CBF + "jogos/undefined/treze-x-sousa/818858"),
        (("A", 10), "Imperatriz", "MA", 1, CBF + "times/campeonato-brasileiro/serie-d/2021/1452/20372?tab=historico-de-partidas"),
        (("B", 9), "São Bento", "SP", 17, CBF + "jogos/campeonato-brasileiro/serie-d/2021/306499/inter-de-limeira-x-sao-bento/819117?view=escala-de-arbitros"),
        (("B", 10), "Boa Esporte", "MG", 15, CBF + "jogos/campeonato-brasileiro/serie-d/2021/boa-x-caldense/819024"),
    ],
}



# A documented relegation does not imply participation the following year.
_EDITION_2019 = {
    "B": dict(destination="C", phase="classificação final", article=5, page=6,
              table=CBF + "tabelas/campeonato-brasileiro/serie-b/2019",
              regulation=_REC_MIRROR + "1328#page=6",
              regulation_sha256="70b9c871b63efb1fcf14fe2cd7ccb672eab4e6bf66937260ad36f43dd20e0860"),
    "C": dict(destination="D", phase="primeira fase", article=5, page=5,
              table=CBF + "tabelas/campeonato-brasileiro/serie-c/2019/1277?documento=Regulamento",
              regulation="https://conteudo.cbf.com.br/cdn/201903/20190319165949_951.pdf#page=5",
              regulation_sha256="9046efb9121900622abbc7ef8c97e403fbf1ed3af007f587d640d19ca9e0047f"),
}
_CBF_D_2020 = CBF + "tabelas/campeonato-brasileiro/serie-d/2020/1373?documento=Tabela+Detalhada"
_WITHDRAWAL_2020 = "https://ge.globo.com/pi/futebol/brasileirao-serie-d/noticia/serie-d-cbf-confirma-desistencia-de-tres-times-escolhe-substitutos-e-agenda-fase-preliminar-confira.ghtml"
_CBF_C_2020 = CBF + "tabelas/campeonato-brasileiro/serie-c/2020/1372"
ROWS_2019 = {"B": [
    (17, "Londrina", "PR", 39, _CBF_C_2020),
    (18, "São Bento", "SP", 39, _CBF_C_2020),
    (19, "Criciúma", "SC", 39, _CBF_C_2020),
    (20, "Vila Nova", "GO", 39, _CBF_C_2020),
],
    "C": [
        (("A", 9), "ABC", "RN", 18, _CBF_D_2020),
        (("A", 10), "Globo", "RN", 16, _CBF_D_2020),
        (("B", 9), "Luverdense", "MT", 13, None),
        (("B", 10), "Atlético Acreano", "AC", 11, _CBF_D_2020),
    ],
}


def build_pilot(year=2025):
    results = []
    seen = set()
    if year == 2025:
        rules, by_series = EDITION, ROWS
    elif year == 2024:
        rules, by_series = EDITION_2024, ROWS_2024
    elif year == 2023:
        rules, by_series = EDITION_2023, ROWS_2023
    elif year == 2022:
        rules, by_series = EDITION_2022, ROWS_2022
    elif year == 2021:
        rules, by_series = _EDITION_2021, ROWS_2021
    elif year == 2020:
        rules, by_series = _EDITION_2020, ROWS_2020
    elif year == 2019:
        rules, by_series = _EDITION_2019, ROWS_2019
    else:
        raise ValueError(f"Edição sem evidência consolidada: {year}")
    for origin, rule in rules.items():
        rows = by_series[origin]
        grouped = year in (2019, 2020, 2021) and origin == "C"
        ranks = [(g, p) for g in ("A", "B") for p in (9, 10)] if grouped else list(range(17, 21))
        if [r[0] for r in rows] != ranks:
            raise ValueError(f"Série {origin}: posições regulamentares esperadas, sem repetição")
        for rank, club, uf, points, presence in rows:
            group, position = rank if grouped else (None, rank)
            label = (club, uf)
            withdrew = (year, origin, group, position, club, uf) == (2019, "C", "B", 9, "Luverdense", "MT")
            valid_presence = presence is None if withdrew else isinstance(presence, str) and presence.startswith(CBF)
            if label in seen or not club or len(uf) != 2 or points < 0 or not valid_presence:
                raise ValueError(f"Registro documental inconsistente: {label!r}")
            seen.add(label)
            evidence = {**rule}
            if withdrew:
                evidence.update(destination_status="withdrawn_before_play", replacement_club="Sinop",
                                replacement_uf="MT", replacement_presence=_CBF_D_2020,
                                withdrawal_source=_WITHDRAWAL_2020)
            if group is not None:
                evidence["group"] = group
            if year == 2025:
                evidence["regulation"] = REC.format(origin, rule["page"])
            if year == 2023:
                key = (origin, position)
                source_id, destination_id = _CBF_2023_REGISTRATIONS[key]
                transition = _2023_SAF_TRANSITIONS.get(key)
                if not source_id.isdecimal() or not destination_id.isdecimal() or bool(transition) != (source_id != destination_id):
                    raise ValueError(f"Transição registral sem evidência ou inconsistente: {key!r}")
                evidence.update(source_registration=source_id, destination_registration=destination_id,
                                sporting_continuity=transition)
            if year == 2022:
                registration = _CBF_2022_REGISTRATIONS[(origin, position)]
                if not registration.isdecimal():
                    raise ValueError(f"Cadastro CBF inconsistente: {label!r}")
                evidence.update(source_registration=registration, destination_registration=registration,
                                sporting_continuity=None)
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
    if year == 2019:
        lines[2] = f"O descenso é da edição de **{year}**. A participação ou substituição em **{year + 1}** apenas corrobora o destino."
        lines[6] = lines[6].replace("Presença no destino", "Participação ou exceção no destino")
    for r in rows:
        group = f" ({r['group']})" if "group" in r else ""
        destination_link = (f"Desistência antes de jogar; [revisão CBF reproduzida pelo ge]({r['withdrawal_source']}); "
                            f"[Sinop na tabela CBF]({r['replacement_presence']})"
                            if r.get("destination_status") == "withdrawn_before_play"
                            else f"[CBF {r['destination_year']}]({r['presence']})")
        lines.append(
            f"| {r['origin']} → {r['destination']} | {r['phase']}{group} | {r['position']} | {r['club']}-{r['uf']} | "
            f"{r['points']} | [REC, art. {r['article']}]({r['regulation']}); [tabela CBF]({r['table']}) | "
            f"{destination_link} |"
        )
    if year == 2021:
        lines += [
            "",
            "Na Série C, as posições 9 e 10 foram conferidas nos grupos A e B separadamente. Não são posições gerais de 17 a 20.",
            "[RSSSF: tabelas de 2021](https://rsssf.github.io/tables/braz2021.html#sb) corrobora clubes, posições e pontos das oito quedas.",
            "Os RECs são fac-símiles da CBF; artigos 5 e 6 na página 5. SHA-256 B: `" + _EDITION_2021["B"]["regulation_sha256"]
            + "`; C: `" + _EDITION_2021["C"]["regulation_sha256"] + "`.",
            "O portal atual exibe Osasco Sporting na ficha 822076, mas a [súmula contemporânea da CBF](https://conteudo.cbf.com.br/sumulas/2022/54291se.pdf) registra Oeste-SP na Série D de 2022. SHA-256: `98bf316b1d68859fe52e685b8c43e8f424307d3f3ffd18111a2b18636bebc876`. A [FPF](https://futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=32821) confirma os rótulos em épocas distintas.",
            "Os rótulos identificam os clubes para este dossiê; nenhum vínculo de cadastro CBF ou equivalência de pessoa jurídica foi inferido.",
        ]
    if year == 2019:
        lines += [
            "",
            "Na Série B, os quatro clubes terminaram com 39 pontos; a posição segue a tabela oficial (11, 10, 8 e 7 vitórias, respectivamente).",
            "[RSSSF: tabela de 2019](https://rsssf.github.io/tables/braz2019.html#sb) coincide com a ordem e os 39 pontos dos quatro clubes. SHA-256 da página confrontada: `ce4e22dcef0b6f01604e647f4fd361528b53035e81cf7ab18b4366cf2fa8a9b5`.",
            "O art. 5 consta na página 6 do fac-símile do REC da CBF. SHA-256: `" + _EDITION_2019["B"]["regulation_sha256"] + "`.",
            "Na Série C, o art. 5 p. 5 do REC original da CBF define as posições 9 e 10 de cada grupo. SHA-256: `" + _EDITION_2019["C"]["regulation_sha256"] + "`.",
            "[Conferência independente das quatro posições e pontos](https://ge.globo.com/pi/futebol/brasileirao-serie-c/noticia/serie-c-tem-numero-magico-para-escapar-do-rebaixamento-saiba-qual-conta-afasta-risco-de-queda.ghtml).",
            "Oito descensos de 2019 no lote, quatro na Série C. ABC, Globo e Atlético Acreano jogaram a Série D de 2020. Luverdense caiu esportivamente e desistiu antes de jogar; Sinop entrou na vaga, não é um quinto rebaixado. A substituição é sustentada pela revisão noticiada e pela tabela de 2020; não se afirma leitura direta do REC de 2020.",
        ]
    if year == 2020:
        lines += [
            "",
            "Na Série C, o REC prevê os dois últimos de cada grupo na primeira fase. Não se usam posições gerais de 17 a 20.",
            "[RSSSF: tabelas de 2020](https://rsssf.github.io/tables/braz2020.html#sb) coincide nos oito clubes, posições e pontos; as demais colunas não integram este lote. SHA-256 da página confrontada: `de3c3e8a919f10cacc946790bb513d721c4fe688d4d900f51993269a84941cd4`.",
            "Os RECs são fac-símiles da CBF: art. 5 p. 6 (B) e art. 6 p. 5 (C). SHA-256 B: `" + _EDITION_2020["B"]["regulation_sha256"]
            + "`; C: `" + _EDITION_2020["C"]["regulation_sha256"] + "`.",
            "Para Imperatriz, o histórico do Moto Club na CBF inclui o jogo 101 da Série D de 2021. Para Botafogo-SP, a CBF distingue o clube na artilharia e no Grupo B da Série C de 2021 do homônimo no Grupo A.",
        ]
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
    if year == 2022:
        lines += [
            "",
            "[RSSSF: tabela final B e primeira fase C](https://rsssf.github.io/tables/braz2022.html#sb) coincide com a CBF nos oito clubes, posições e pontos.",
            "Os RECs da CBF foram conferidos na página 5. SHA-256 B: `" + EDITION_2022["B"]["regulation_sha256"]
            + "`; C: `" + EDITION_2022["C"]["regulation_sha256"] + "`.",
            "",
            "| Clube | Cadastro CBF nas duas edições |",
            "| --- | --- |",
        ]
        for r in rows:
            lines.append(f"| {r['club']}-{r['uf']} | `{r['source_registration']}` |")
        lines += [
            "",
            "Operário Ferroviário-PR (20106), Ferroviário-CE (20091) e Ferroviária-SP são clubes distintos.",
            "Brusque e Operário empatam em 34; Ferroviário e Campinense, em 16. A posição vem do registro da CBF.",
        ]
    if year == 2023:
        lines += [
            "",
            "[RSSSF, tabela final B e primeira fase C](https://rsssf.github.io/tables/braz2023.html#sb): a trilha independente coincide nos oito clubes, posições e pontos.",
            "Os PDFs da CBF foram conferidos na página 5. SHA-256 B: `" + EDITION_2023["B"]["regulation_sha256"]
            + "`; C: `" + EDITION_2023["C"]["regulation_sha256"] + "`.",
            "",
            "| Clube | Cadastro CBF 2023 → 2024 | Continuidade esportiva |",
            "| --- | --- | --- |",
        ]
        for r in rows:
            note = ("[prova institucional da transição SAF](" + r["sporting_continuity"] + "); sem equiparar pessoas jurídicas"
                    if r["sporting_continuity"] else "mesmo número de cadastro")
            lines.append(f"| {r['club']}-{r['uf']} | `{r['source_registration']}` → `{r['destination_registration']}` | {note} |")
    command = "python -m igfb_agent.lower_division_descent_pilot" + (f" --year {year}" if year != 2025 else "")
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
    parser.add_argument("--year", type=int, choices=(2019, 2020, 2021, 2022, 2023, 2024, 2025), default=2025)
    print(render_pilot(build_pilot(parser.parse_args().year)), end="")
