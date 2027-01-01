# IGFB — Série C 2017 → D 2018 e complemento da B 2017

## Recuperação verificável da evidência de origem

O manifesto anterior da C 2017 (SHA-256 `fc7f4d9fa7e88ffe8fe4955cf085c6ba370bd2a4635b6a740ddd59a4ef89eecc`) foi reutilizado, não reconstruído sem referência. Foram consultadas novamente as 18 respostas públicas da API CBF, competição 12396, fase 1149, uma por rodada (URLs e hashes no recibo; [exemplo, rodada 14](https://www.cbf.com.br/api/cbf/jogos/campeonato/12396/rodada/14/fase/1149)). Todas as respostas foram recuperadas. Os hashes dos corpos mudaram, portanto não são cópias byte a byte; os **180 registros reduzidos a ID, número, rodada, grupo, data, IDs de clubes e placar coincidiram integralmente** com o manifesto anterior, após normalização apenas do espaço da data. O SHA-256 normalizado é `7f3d0f6ad88ab279e2948d611ab661be23135871014d7bb8f2778b014dad8b57`. Informações individuais de jogadores não compõem o recibo.

O [REC CBF 2017, art. 18, p.9](https://www.srgoool.com.br/downloads.php?id_anexo=1237#page=9) define o descenso dos dois últimos de cada grupo na primeira fase. A grade completa de 90 jogos por grupo e 18 registros por clube foi verificada. Os sete campos e as posições das 20 campanhas reconstituídas coincidem com [RSSSF Brazil](https://rsssfbrasil.com/tablesae/br2017l3.htm) e [UOL](https://www.uol.com.br/esporte/futebol/campeonatos/serie-c/2017/jogos/). O cálculo usa pontos, vitórias, saldo e gols pró; nenhuma igualdade resta após esses critérios do art.14.

**Exceção administrativa — não atribuir um jogo em campo fictício:** 179 placares numéricos do RSSSF coincidem com a API, e a 180ª linha é Mogi Mirim 0–W.O. Ypiranga. A [ficha CBF 809397](https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-d/2017/mogi-mirim-x-ypiranga/809397) identifica internamente Série C, rodada 14, 12/08, placar 0–3. A [reportagem contemporânea](https://ge.globo.com/sp/campinas-e-regiao/futebol/brasileirao-serie-c/noticia/mogi-cumpre-ameaca-nao-entra-em-campo-e-perde-para-o-ypiranga-por-wo.ghtml) confirma W.O. e resultado administrativo. A [ficha CBF 809654](https://www.cbf.com.br/futebol-brasileiro/jogos/undefined/joinville-x-mogi-mirim/809654) confirma Joinville 8–1 Mogi na última rodada; não adotar a notícia que informou 9–1. 180 resultados computáveis, 179 linhas de placar numérico nesse arquivo e um W.O. declarado separadamente.

| Grupo/posição | Clube (UF) | P | J | V | E | D | GP | GC | ID CBF |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A9 | Moto Club-MA | 20 | 18 | 5 | 5 | 8 | 18 | 20 | 20029 |
| A10 | ASA-AL | 13 | 18 | 2 | 7 | 9 | 11 | 23 | 20108 |
| B9 | Macaé-RJ | 19 | 18 | 5 | 4 | 9 | 16 | 28 | 20804 |
| B10 | Mogi Mirim-SP | 13 | 18 | 3 | 4 | 11 | 15 | 34 | 20221 |

O [REC D 2018, Anexo A, pp. 18–20](https://www.srgoool.com.br/downloads.php?id_anexo=1287#page=18) indica as quatro origens C 2017. O [arquivo de D 2018](https://rsssfbrasil.com/tablesae/br2018l4.htm) confirma seis partidas de primeira fase para cada clube. Todos os quatro ainda precisam de vínculo canônico no catálogo público do commit base; Macaé e Mogi têm fontes regionais já registradas no PR #297. [FAF: ASA](https://futeboldealagoas.net/pt/clubes/view.php?q=5) e [CBF: Moto Club](https://www.cbf.com.br/futebol-brasileiro/noticias/detalhes/competicoes-campeonato-brasileiro-serie-d/moto-club-celebra-87-anos-de-historia) corroboram identidade nominal; nenhum ID interno foi inventado.

## Complemento da B 2017

Não refazer o manifesto da B já preservado: 380 resultados, 38 rodadas, SHA-256 `73fc4c1b20232cf928cd307af4e42f399d62e36a2ba86abd64df4409b07e4d12`. O [Anexo A da C 2018, p.15](https://www.srgoool.com.br/downloads.php?id_anexo=1284#page=15) identifica nominalmente Luverdense-MT, Santa Cruz-PE, ABC-RN e Náutico-PE como vindos da B 2017; os quatro IDs internos já existem. Essa nova evidência complementa sem substituir a tabela de destino e o cálculo anterior. Não confundir origem indicada no anexo com classificação publicada da origem.

## Gate e reprodução

O precedente de 2018 exige a classificação original publicada pela CBF. A nova coleta confirma os placares oficiais e sua reconstrução independente, não recupera essa classificação original; os endpoints de tabela de 2017 não retornaram a edição esperada na consulta web. A cobertura factual é verificável, mas não há novo aceite ou marcação de pontuação. Não alterar política para homologar dados, nem publicar ranking. O recibo inclui somente campos esportivos normalizados e hashes de fontes, sem republicar os originais. O verificador executou o replay contra o manifesto recuperado e as fontes externas; oito testes locais sobre o recibo e controles negativos passaram. `python docs/evidence/verificar_descensos_2017.py <diretório-fontes> <manifesto-anterior>`.
