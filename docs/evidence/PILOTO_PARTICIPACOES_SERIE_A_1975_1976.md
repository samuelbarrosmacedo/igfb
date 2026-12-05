# Piloto de participações no Campeonato Brasileiro de 1975 e 1976

São 96 ocorrências candidatas e nenhuma homologação. O cabeçalho `Copa Brasil` dos originais se refere ao Campeonato Brasileiro e não à Copa do Brasil iniciada em 1989. A [CBF](https://www.cbf.com.br/futebol-brasileiro/noticias/campeonato-brasileiro-serie-a/a/dupla-gre-nal-detem-recordes-de-titulos) confirma o contexto de Campeonato Brasileiro para os dois anos.

| Edição | Linhas no roster | Participantes | IDs canônicos | Jogos da primeira fase no arquivo |
| --- | ---: | ---: | ---: | ---: |
| 1975 | 42 | 42 | 21 | 221 (100 no bloco A/B e 121 em C/D) |
| 1976 | 56 | 54 | 21 | 216 (36 por grupo, A a F) |

`python -m igfb_agent.serie_a_participation_1975_1976` verifica SHA-256 pelo inventário antes de ler `br1975.bin` e `br1976.bin`. Exige o mesmo conjunto de clubes em roster, jogos e tabelas da primeira fase, com duas exceções documentadas de apresentação. Em 1975, todos os confrontos encontrados cruzam os dois grupos do próprio bloco. Não se exige rodada simultânea. A repescagem pertence a etapas posteriores e não gera participantes adicionais.

- **Grupo F de 1976:** Atlético-PR e Londrina aparecem uma segunda vez, literalmente, no bloco Participants. Só jogam e constam na tabela do Grupo B. São 56 linhas brutas, mas 54 equipes únicas. Os duplicados são preservados na revisão como linhas de origem excluídas, sem novo vínculo. O arquivo junta a anotação de gols da partida anterior com `Flamengo-RJ 3–0 Sport`; o parser separa somente essa ocorrência exata, recuperando os 36 confrontos distintos do grupo.
- **Remo 1976:** o roster escreve `Belém-SP`. São preservados localização e UF literais, com `PA` apenas como informação separada de identidade vinda do [Clube do Remo](https://clubedoremo.com.br/contato). Sem ID canônico. Também se preserva `Campo Grande-MT` conforme o arquivo, inclusive quando outro campo histórico usa um rótulo diferente para Comercial.
- Flamengo/RJ e Flamengo/PI, Botafogo/RJ, SP e PB, Fluminense/RJ e BA, Desportiva e Rio Branco/ES permanecem distintos. Apenas o nome exato São Paulo FC/SP vincula o São Paulo. Não foram promovidas identidades ausentes do catálogo.

Sem alteração em arquivos históricos, aceites, pontuação, ranking ou exportação.
