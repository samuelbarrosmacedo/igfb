# M07 | Piloto documental de descenso, Séries A 2024 e 2025

Recorte fechado em 05/12/2026: oito linhas candidatas, zero homologadas.
A tabela de classificação, o regulamento da edição e a Série B efetivamente disputada são fontes distintas. Nem posição isolada nem ausência na Série A seguinte bastam para comprovar a transição. O piloto não reconstrói pontos em campo, não afirma ausência de sanções e não autoriza penalidade, ranking ou exportação pública.

## Edição 2024

- [Tabela CBF Série A 2024](https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2024): classificação após 38 jogos.
- [REC versão final, publicação da CBF de 17/03/2024](https://www.cbf.com.br/futebol-brasileiro/noticias/serie-a/a/campeonato-brasileiro-serie-a-2024-rec-1). O [PDF de autoria da CBF em espelho](https://www.spfcpedia.com.br/ebooks/site/regulamento-campeonato-brasileiro-2024.pdf#page=7), p. 7, art. 8º, prevê que os quatro últimos vão para a Série B de 2025. A página oficial identifica o documento; a conferência do texto usou o espelho.
- [Tabela CBF Série B 2025](https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-b/2025): os quatro aparecem nominalmente, cada qual com 38 jogos.

| Clube | Série A 2024: posição/pontos | Série B 2025: posição observada |
|---|---:|---:|
| Athletico Paranaense | 17 / 42 | 2 |
| Criciúma | 18 / 38 | 5 |
| Atlético Goianiense | 19 / 30 | 11 |
| Cuiabá | 20 / 30 | 10 |

## Edição 2025

- [Tabela CBF Série A 2025](https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2025?doc=Regulamento): classificação após 38 jogos.
- [REC CBF Série A 2025](https://objectstorage.sa-saopaulo-1.oraclecloud.com/n/grsa9ybqykir/b/portalcbf/o/REC%20-%20Brasileiro%20S%C3%A9rie%20A%202025.pdf#page=7), p. 7, art. 8º: prevê a transição dos quatro últimos para a Série B de 2026.
- [Tabela CBF Série B 2026, grupo único](https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-b/2026/2009): presença nominal dos quatro com 38 jogos. A posição informada é a dessa fase, não uma classificação posterior aos playoffs.
- [Notícia da CBF que identifica nominalmente os quatro descendentes](https://www.cbf.com.br/futebol-brasileiro/noticias/campeonato-brasileiro-serie-b/a/ceara-fortaleza-juventude-e-sport-como-estao-na-serie-b-os-quatro-times-que-cairam-da-serie-a-em-2025): confirma explicitamente a transição; a ordem na Série A vem da tabela, não do título da notícia.

| Clube | Série A 2025: posição/pontos | Série B 2026: posição observada |
|---|---:|---:|
| Ceará | 17 / 43 | 16 |
| Fortaleza | 18 / 43 | 4 |
| Juventude | 19 / 35 | 2 |
| Sport Recife | 20 / 17 | 9 |

## Verificação isolada

`build_descent_pilot()` confronta a transcrição CBF com posição, pontos e 38 jogos no arquivo de pesquisa existente, e exige o mesmo ID candidato ligado à mesma edição, posição, grafia e fonte. As linhas mantêm `approved: false`. Os testes rejeitam divergência na pontuação, na identidade, na ligação da fonte e no estado de aprovação. O piloto não está conectado ao catálogo, ao processamento público nem ao dossiê de 2013.
