# Piloto de participações da Série A em 1971 e 1972

O piloto identifica **46 participações candidatas**, por edição e clube. Elas não autorizam classificação, descenso ou pontuação. Não inclui competições anteriores a 1971.

| Edição | Nomes no bloco Participants | Jogos do bloco inicial | Clubes desses jogos presentes no roster | IDs canônicos mapeados |
| ---: | ---: | ---: | ---: | ---: |
| 1971 | 20 | 10 | 20 | 17 |
| 1972 | 26 | 13 | 26 | 17 |

O inventário existente vincula os membros `br1971.bin` e `br1972.bin` a `rsssf-a-1971` e `rsssf-a-1972`. A rotina confere os bytes e o SHA-256 de cada membro antes de interpretar as duas colunas de `Participants`. Depois, exige que os clubes dos jogos do bloco inicial sejam exatamente os do roster, uma vez cada. São a seção de 7 de agosto em 1971 e o bloco editorial `Round 1` em 1972. Nesse último bloco, o [original da edição](https://www.rsssfbrasil.com/tablesae/br1972.htm) registra Internacional 5–1 Portuguesa sob 21 de novembro; o piloto preserva a data como publicada e não presume simultaneidade da rodada.

A [retrospectiva institucional do Palmeiras](https://palmeiras.com.br/noticias/40-anos-da-temporada-perfeita-de-1972-segunda-academia-2/) consultada em 5 de dezembro de 2026 confirma os totais de 20 e 26 participantes. Não é usada como verificação dos 46 nomes nem para resolver divergências de descrição de formato. Roster e jogos são dois blocos dos mesmos originais do RSSSF Brasil, não duas fontes independentes.

Nomes e localidades permanecem grafados conforme o roster. O código histórico de UF `GB` não é substituído por `RJ`. `América FC (Belo Horizonte-MG)` e `América FC (Rio de Janeiro-GB)` mantêm registros separados, associados somente aos nomes de jogo América-MG e América-GB. Ambos ficam sem ID canônico neste lote, e nenhum é associado ao América-RN. As **12 participações sem vínculo canônico** permanecem candidatas documentais, sem criar clubes no catálogo.

Reproduzir: `python -m igfb_agent.serie_a_participation_1971_1972`. A saída identifica edições, evidências, participantes e jogos que confirmam presença, sem publicar nada no site. A atribuição e condições de cópia do arquivo existente permanecem no inventário do IGFB.
