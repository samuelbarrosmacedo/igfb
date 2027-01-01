# IGFB — complemento documental da Série A de 1994–1995

Escopo: revisar a lacuna de `AUDITORIA_TERCEIRO_QUARTO_SERIE_A_1994_1996.md` sem alterar o original, os resultados homologados, o ranking, os pesos ou a produção.

## 1994 — novas fontes institucionais

- O [Guarani FC, nota institucional](https://guaranifc.com.br/futebol-profissional/com-presenca-de-idolos-e-dirigentes-guarani-se-despede-de-carlos-alberto-silva/) identifica a terceira colocação de 1994; sua [memória da década de 1990](https://guaranifc.com.br/destaque/108-anos-decada-90/) confirma a semifinal.
- O [Centro Atleticano de Memória](https://centroatleticanodememoria.com.br/enciclopedia/Campeonato_Brasileiro_1994) lista Guarani 3º e Atlético-MG 4º e apresenta as partidas e o regulamento resumido. Não contar a cópia Galo Digital como confirmação independente.
- O [Guia Placar 2007, p.101](https://www.spfcpedia.com.br/ebooks/site/placar_1305a_guia-do-brasileiro-2007.pdf#page=18) apresenta a mesma ordem.
- [Diário da Manhã de 06/12/1994, p.14](https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1994/12/DIARIO_DA_MANHA_1994_12_06.pdf#page=14) reproduz critérios atribuídos ao regulamento da semifinal; não equivale à regra de classificação final. A edição de [08/12, p.19](https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1994/12/DIARIO_DA_MANHA_1994_12_08.pdf#page=19) informa Guarani com 41 pontos antes da semifinal, enquanto a tabela retrospectiva tem 40 ao fim. A bonificação da primeira fase é uma hipótese para a diferença, não correção confirmada.

Posições corroboradas por evidência institucional e editorial; falta classificação original do organizador. Sem novo aceite.

## 1995 — reconstituição da campanha, não correção presumida

A tabela final RSSSF preservada atribui ao Cruzeiro 25 jogos, 12 vitórias, 5 empates e **9 derrotas** (inconsistente: soma 26). O novo verificador lê as partidas individuais nas fases do arquivo original, não a tabela final, exige SHA-256 e identidades, rejeita duplicações, valida os totais por fase e preserva as datas tais como aparecem na fonte.

| Clube | Fase | J | V | E | D | GP | GC | Pontos |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Cruzeiro-MG | 1º turno | 11 | 8 | 1 | 2 | 23 | 11 | 25 |
| Cruzeiro-MG | 2º turno | 12 | 4 | 2 | 6 | 17 | 15 | 14 |
| Cruzeiro-MG | Semifinal | 2 | 0 | 2 | 0 | 1 | 1 | 2 |
| **Cruzeiro-MG** | Total | **25** | **12** | **5** | **8** | **41** | **27** | **41** |
| Fluminense-RJ | 1º turno | 11 | 6 | 3 | 2 | 10 | 4 | 21 |
| Fluminense-RJ | 2º turno | 12 | 2 | 7 | 3 | 9 | 12 | 13 |
| Fluminense-RJ | Semifinal | 2 | 1 | 0 | 1 | 6 | 6 | 3 |
| **Fluminense-RJ** | Total | **25** | **9** | **10** | **6** | **25** | **22** | **37** |

50 ocorrências de clube-partida, 49 jogos únicos (confronto direto aparece uma vez). O [Raio-X do Brasileirão, iG](https://esporte.ig.com.br/futebol/raio-x-brasileirao/index.html), [Galo Digital](https://www.galodigital.com.br/enciclopedia/Campeonato_Brasileiro_1995) e [Bola na Área](https://www.bolanaarea.com/brasileirao_1995.htm) publicam 8 derrotas do Cruzeiro e a ordem candidata Cruzeiro 3º/Fluminense 4º. A [Folha de 05/12/1995](https://www1.folha.uol.com.br/fsp/1995/12/05/esporte/2.html) confirma semifinalistas, Cruzeiro 39 pontos e Fluminense 19–16 gols em 23 jogos antes da fase final. O [Diário da Manhã de 04/12/1995, p.11](https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1995/12/DIARIO_DA_MANHA_1995_12_04.pdf#page=11) documenta Botafogo 1–1 Fluminense no fim da primeira fase, embora a fonte RSSSF tenha linha de data Nov 3 fora de ordem. As datas não foram normalizadas por inferência.

O Almanaque 2017, p.45, reproduz 9 derrotas, portanto não conta como confirmação da correção. A classificação original CBF continua pendente. A reconstituição resolve a discrepância aritmética de derrotas no conjunto de partidas, mas não homologa a colocação nem o calendário individual.

Reprodução: `python docs/evidence/verificar_totais_1995.py docs/evidence/rsssf-serie-a-1971-2025.zip`. O recibo guarda o hash, os jogos e os totais. Nenhum resultado foi inserido na base ativa.
