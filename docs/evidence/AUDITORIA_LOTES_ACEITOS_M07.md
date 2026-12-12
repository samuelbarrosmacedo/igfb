# M07 | Conciliação dos lotes que já têm aceite

Uma execução conjunta reutiliza os carregadores que verificam os lotes históricos de campeões da Série A, vices da Série A, finais da Libertadores e finais da Copa do Brasil. Detecta duplicidades mesmo com fontes diferentes, conflitos de colocação na mesma edição e clubes sem ficha. Também compara os campeões já publicados com a exportação do site.

| Trilha | Resultados conciliados |
| --- | ---: |
| Série A: campeões já homologados e publicados | 54 |
| Série A: vices com aceite só interno | 54 |
| Libertadores: resultados brasileiros de finais com aceite só interno | 41 |
| Copa do Brasil: resultados de finais com os dois IDs e aceite só interno | 62 |
| **Total canônico auditado, em 119 edições** | **211** |

As **seis finais históricas restantes da Copa do Brasil** continuam na trilha isolada, 12 resultados no total, porque uma identidade da dupla ainda não usa ID canônico para essa validação. Fichas editoriais não substituem essa etapa. Os **oito títulos mundiais** estão no dossiê documental, não como linhas do registro auditado: o carregador atual revalida as capturas brutas apenas quando recebe o diretório das fontes. Os contextos separados de 1987 não entram no lote da Série A.

Reprodução: `python -m igfb_agent.m07_accepted_results_audit`. O comando só relata contagens; não promove candidatos nem calcula classificação ou pesos. Os 157 resultados internos não entram na publicação. Novas aprovações: zero. Ranking: não autorizado.
