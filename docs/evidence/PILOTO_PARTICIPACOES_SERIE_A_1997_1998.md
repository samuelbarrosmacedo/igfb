# Piloto documental de participações da Série A de 1997 e 1998

| Edição | Clubes | Jogos na etapa inicial | Por clube | IDs existentes / nulos |
| --- | ---: | ---: | ---: | ---: |
| 1997 | 26 | 325 | 25 | 21 / 5 |
| 1998 | 24 | 276 | 23 | 19 / 5 |

No arquivo de 1997, a lista `Teams (City)`, duas tabelas com os mesmos
clubes e todos os pares de jogos numéricos comprovam a cobertura. Os 25
cabeçalhos impressos delimitam blocos com volumes desiguais; não
recolocamos jogos em rodadas presumidas. A coluna histórica de títulos e
as notas sobre sanções não alimentam o relatório. O corte é `Second Stage:`.

Em 1998 não há lista de clubes independente: duas tabelas iguais quanto
aos clubes e ao total de jogos, mais todos os pares numéricos, bastam para
a presença candidata. O arquivo tem 22 cabeçalhos numerados (2 a 23);
o bloco inicial e os jogos deslocados não ganham número por inferência.
`America/MG` e `America-MG` permanecem distintos de `America/RN` e
`America-RN`. Em 1997, o rótulo curto `America` é vínculo restrito à
própria edição, onde a lista registra Natal e a tabela `América/RN`.
Em 1998 a variante literal `Brangantino` designa o Bragantino na única
linha assim grafada, com o mesmo conjunto de pares e tabela.

Não imputamos datas pelas janelas em cabeçalhos de rodada (205 jogos
sem data explícita em 1997 e 43 em 1998) nem origem de clubes em 1998.
Somente candidatos, sem novos IDs, julgamentos, aprovações ou ranking.

Executar: `python -m igfb_agent.serie_a_participation_1997_1998 1997`
ou trocar o ano por `1998`.

- br1997.bin: `889fa65d3ca0741d74f08858b671c077feb82f3c1a5419d6af86442b1f176ece`.
- br1998.bin: `8eca7b274694553701d50473792f5e26a248c2faad04bd75dfce8df249fb0cb1`.
