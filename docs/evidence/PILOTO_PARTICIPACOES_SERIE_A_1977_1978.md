# Piloto de participações: Brasileiro de 1977 e 1978

O comando `python -m igfb_agent.serie_a_participation_1977_1978` valida os SHA-256 de `br1977.bin` e `br1978.bin` conforme o inventário e confere roster, tabela e confrontos de todos os grupos da primeira fase. Não soma as fases posteriores. A competição chamada Copa Brasil no cabeçalho é o Campeonato Brasileiro, confirmado pelo [São Paulo, em 1977](https://www.saopaulofc.net/campeao-brasileiro-de-1977/) e pelo [Guarani, em 1978](https://guaranifc.com.br/destaque/unico-campeao-brasileiro-do-interior-guarani-celebra-43-anos-da-conquista/).

| Edição | Confrontos únicos da primeira fase | Participantes | Com linha válida no roster | IDs canônicos existentes |
| --- | ---: | ---: | ---: | ---: |
| 1977 | 290 | 62 | 62 | 22 |
| 1978 | 420 | 74 | 72 | 21 |

- **1977:** dois cabeçalhos digitados `Particpants` são tratados somente nos grupos C/F. Caxias–Grêmio (A) e CRB–Treze (B) têm notas de interrupção que dizem que os resultados foram mantidos; os confrontos entram apenas para atestar participação.
- **1978:** Santa Cruz e Sport não têm linha no roster do Grupo B, mas são corroborados pelos respectivos jogos e pela tabela. Mantemos metadados de roster e IDs nulos nessas duas linhas. Botafogo-PB e Villa Nova-MG aparecem também no roster do E, mas efetivamente disputaram o Grupo B; as duplicatas brutas não contam de novo. O Grupo A tem a grafia `Chapecoenses` em uma única partida identificada, corrigida somente para cruzar os conjuntos. Uma nota de gols do Grupo B ocupa duas linhas e não é tratada como partida.
- Identidades distintas como Nacional e Nacional Fast, Flamengo/RJ e PI, Botafogo/PB, SP e RJ, Comercial/MT e SP e Operário de Campo Grande não são unificadas por nome aproximado. UF histórica e grafia originais ficam preservadas.

São 136 ocorrências candidatas, 43 com ID canônico já existente e 93 sem ID. Zero homologações; nenhuma mudança nas fontes, catálogo, ranking, pontuação ou exportação.
