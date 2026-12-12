# Copa CONMEBOL e Copa Mercosul | Aceite interno

O verificador confere, nos originais, clube campeão, vice, placar de cada partida e pênaltis das 12 finais. Produz 14 resultados brasileiros: sete de cada copa. A final da Copa CONMEBOL de 1996 (Lanús–Independiente Santa Fe) é conferida, mas não gera resultado brasileiro.

- Originais de Karel Stokkermans para a RSSSF: [Copa CONMEBOL](https://www.rsssf.org/sacups/conmebol.html), SHA-256 `1dfd4c6f2dbd6e07c229c49ffe25c15a8c4bf1a90a648aae78bfebafb6f3189b`; [Copa Mercosul](https://www.rsssf.org/sacups/mercosur.html), SHA-256 `3ddb28b61fd228d9308bd5e64f79b86ce288ad999107c5be3940b768a022e9e5`. Ambas as páginas permitem cópia mediante atribuição. Arquivos preservados sem normalizar os bytes.
- Em 1998 e 1999 as duas copas continuam com IDs de edição distintos, apesar de usarem a mesma família de pesos. Em 2001, o [San Lorenzo](https://sanlorenzo.com.ar/futbol-profesional/titulos/mercosur-2001) confirma que a volta contra o Flamengo foi jogada em janeiro de 2002: a taça pertence à edição de 2001.
- Em 1999, o [Talleres](https://www.clubtalleres.com.ar/a-23-anos-de-talleres-campeon-de-la-copa-conmebol-99/) registra o adversário sob o nome abreviado em espanhol; a [Federação Alagoana de Futebol](https://www.futeboldealagoas.net/novo//clube/csa) confirma o vice e a identidade Centro Sportivo Alagoano.
- A decisão da Mercosul de 1998 e a de 2000 incluíram terceiro jogo após vitórias alternadas. Aquelas partidas não são uma disputa por pênaltis nem rodadas distintas.

Reprodução: `python -m unittest tests.test_conmebol_mercosul_final_acceptance tests.test_m07_accepted_results_audit`. O aceite não altera a publicação, os pesos ou o ranking.
