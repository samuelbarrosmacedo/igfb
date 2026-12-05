# Série A 2013: placares, sanções e divisão em 2014

Este é um confronto documental de pesquisa. Não determina quem deve receber
penalidade de descenso no IGFB e não cria uma classificação alternativa oficial.

## Reconstituição dos placares

O membro `br2013.bin` do ZIP RSSSF guardado no projeto tem SHA-256
`d7631d3a9ab62bd27d96772e8d56f35875a372cfe1b51be7f1ab646548d1a9de`.
O relatório exige as 38 rodadas, 380 jogos únicos em mandos alternados e
20 clubes, com cada clube uma vez por rodada.

Na rodada 13, o arquivo registra Fluminense 3–2 Flamengo. O [jogo oficial
122 da CBF](https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-b/2013/fluminense-x-flamengo/800433)
registra Fluminense 2–3 Flamengo, em 11 de agosto de 2013. Embora o endereço
tenha o segmento `serie-b`, a ficha identifica a Série A e a rodada 13. A
recontagem ajusta só uma ocorrência exata em memória, após conferir o hash.
O arquivo original permanece intacto. Sem o ajuste, somente Flamengo e
Fluminense divergem nos totais. Com ele, jogos, vitórias, empates, derrotas e
gols pró e contra coincidem com a tabela arquivada nos 20 clubes.

| Clube | Pontos pelos placares | Pontos na tabela final arquivada | Diferença |
| --- | ---: | ---: | ---: |
| Flamengo | 49 | 45 | −4 |
| Portuguesa | 48 | 44 | −4 |
| Fluminense | 46 | 46 | 0 |

## Efeito administrativo observado

O [Tema 794 do STJ](https://processo.stj.jus.br/repetitivos/temas_repetitivos/pesquisa.jsp?cod_tema_final=794&cod_tema_inicial=794&novaConsulta=true&tipo_pesquisa=T)
trata da competência judicial. Seu contexto registra a sanção do STJD à
Portuguesa e o efeito sobre a divisão de 2014. A [retrospectiva institucional
do STJ](https://www.stj.jus.br/sites/portalp/Paginas/Comunicacao/Noticias-antigas/2018/2018-06-10_06-57_Dos-campos-aos-tribunais-o-futebol-sob-a-otica-do-STJ.aspx)
registra as deduções de quatro pontos de Portuguesa e Flamengo. Fichas da CBF
demonstram [Portuguesa na Série B de 2014](https://www.cbf.com.br/futebol-brasileiro/jogos/undefined/portuguesa-x-vasco-da-gama/802807)
e [Fluminense na Série A de 2014](https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-a/2014/fluminense-x-figueirense/802137?view=escala-de-arbitros).

Pontos pelos placares, resultado com sanções e divisão efetivamente disputada
são evidências diferentes. O relatório não calcula posição contrafactual,
não atribui descenso esportivo e não alimenta catálogo, homologações ou ranking.

Reprodução: `python -m igfb_agent.serie_a_admin_2013`.
