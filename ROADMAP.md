# ROADMAP — IGFB

Atualizado em 2026-12-12 (integração do aceite interno da Recopa e reconciliação dos PRs #252–257). Fonte de verdade: código, configuração e evidências versionadas neste repositório. **Não confundir cobertura documental com conclusão do projeto.**

## Checkpoint de continuidade — 12/12/2026

- PRs [#254](https://github.com/samuelbarrosmacedo/igfb/pull/254), [#255](https://github.com/samuelbarrosmacedo/igfb/pull/255), [#256](https://github.com/samuelbarrosmacedo/igfb/pull/256) e [#257](https://github.com/samuelbarrosmacedo/igfb/pull/257) integrados. Recopa: merge `7b0d18f382bc0543929752e28386360b7fecce45`, 32 confrontos, 56 partidas, 13 títulos e 12 vices brasileiros em 21 edições; preservada a atribuição sem jogo de 1991, os jogos compartilhados de 1998/1999 e a exclusão da edição de 2026.
- Auditoria canônica testada no PR #257: **245 → 270 registros únicos**, dos quais **191 → 216 internos** e **54 públicos**. Composição interna: 54 vices Série A, 74 finais Copa do Brasil (resultados), 41 resultados Libertadores, 8 títulos mundiais, 14 resultados Sul-Americana e 25 Recopa. Nenhum ponto ou aprovação pública nova; ranking bloqueado.
- CI do PR [Python](https://github.com/samuelbarrosmacedo/igfb/actions/runs/48981315931) e [web](https://github.com/samuelbarrosmacedo/igfb/actions/runs/48981315929): logs conferidos, **645 testes Python, 21 Vitest e 30 Playwright aprovados**. CI pós-merge iniciou; publicação pós-merge ainda não confirmada neste registro.
- M07 e M08 continuam abertas, 8/10 metas estruturais concluídas; não há percentual global auditável. A tabela histórica abaixo conserva os demais indicadores da última consolidação de 08/12 enquanto não forem recontados. A matriz M07 anterior ainda descreve Sul-Americana e Recopa como documentais; este checkpoint registra o aceite posterior.
- Próxima ação P0: concluir a reconciliação canônica de Copa CONMEBOL/Mercosul e Supercopa do Brasil já documentadas, com identidade/edição, exceções, evidência original e testes; depois os demais resultados (semifinais, posições, presenças e descensos) conforme a matriz. Manter 1987 separado, o recorte 1971–2025 de pontuação, a consulta editorial de 2026 e o bloqueio de ranking. Não alterar pesos antes de fechar a base elegível.
- Continuidade Dots: o repositório é a fonte de verdade; não foi possível recuperar um relatório independente completo do J.A.R.V.I.S. Não atribuir a ele a autoria dos PRs sem evidência.

## Painel de métricas

| Indicador | Estado atual | Cálculo e interpretação |
|---|---:|---|
| Recorte brasileiro Série A | 55 temporadas | 1971–2025, inclusive |
| Temporadas com pistas cadastradas | 55/55 = **100%** | Anos distintos em `config/historical_source_leads.json`; não comprova resultados |
| Temporadas sem pistas | **0** | 55 menos 55 |
| Temporadas com pelo menos uma fonte institucional com conferência registrada | **55/55** | Conferência por edição; 1987 considera a resolução vigente para a atribuição oficial, sem alterar a convenção IGFB |
| Registros de fontes institucionais e históricas cadastrados | **84** | Registros de `sources` no arquivo de pistas |
| Afirmações candidatas | **121** | Soma de `claim_years`; não são registros aprovados |
| Registros canônicos únicos (PR #257) | **270** | 216 aceites internos + 54 aprovações públicas, sem novos pontos. |
| Resultados homologados | **54** | Títulos da Série A, exceto 1987. [Decisões e escopo](docs/evidence/ACEITE_CAMPEOES_SERIE_A.md) |
| Tabelas de pontos corridos extraídas para revisão | **23/23** | 2003–2025; acervo e CBF, [revisão documental](docs/evidence/REVISAO_CLASSIFICACOES_SERIE_A.md); não homologado |
| Linhas candidatas de participação | **470/470** | 24 clubes em 2003 e 2004, 22 em 2005, 20 de 2006 a 2025; não equivalem a participações homologadas |
| Presenças factuais documentadas, 2020–2025 | **120/120** | [Registro por edição e clube](docs/evidence/presencas-documentais-serie-a-2020-2025.json), sem homologação de elegibilidade ou pontuação |
| Participações históricas candidatas | **1097** | 1971–1986, 1988–1999 e 2001–2002; 580 vínculos no retrato documental, 517 propostas e nenhuma lacuna de identificação. [Dossiê M07 reproduzível](docs/evidence/DOSSIE_REVISAO_M07.md). 1987 e 2000 em contextos separados |
| Copa João Havelange 2000, em separado | **25 clubes e 300 jogos no Azul** | Oitavas: 16 clubes, 12 do Azul, três do Amarelo e um do Verde/Branco; 29 clubes distintos nos dois recortes. [Evidências](docs/evidence/PILOTO_COPA_JOAO_HAVELANGE_2000.md). Fora do agregado ordinário |
| Finais de copas documentadas | **92** | 37 da Copa do Brasil (31 com IDs de catálogo e seis finais com uma identidade proposta) e 55 da Libertadores (1971–2025); 74 resultados da Copa do Brasil validados internamente e 41 resultados brasileiros da Libertadores aceitos internamente. Não são pontos nem dados de um ranking publicado |
| Transições documentadas para a Série B | **90** | 2003–2025; 86 com REC da Série A; quatro de 2007 corroboradas pelo REC oficial da Série B de 2008, sem REC A recuperado; 90 presenças na Série B com fonte primária |
| Títulos mundiais com aceite canônico interno | **8** | PR #255 integrado; sem alteração da publicação |
| Vices confrontados para revisão | **54/54** | 52 originais e duas classificações finais CBF; 1987 separado do lote. [Fila](docs/evidence/FILA_VICES_SERIE_A.md) |
| Vices com aceite documental interno | **54/54** | [PR #85 integrado](https://github.com/samuelbarrosmacedo/igfb/pull/85); hashes, identidades e contraposição aos campeões verificados. 1987 separado; [2019/2021 integrados no PR #86](https://github.com/samuelbarrosmacedo/igfb/pull/86) com o RSSSF e confronto da CBF. Sem efeito no ranking público. |
| Evidências originais arquivadas e verificadas | **55/55 temporadas** | RSSSF Brasil: bytes e SHA-256 conferidos por edição. [Autoria e condições de cópia](docs/evidence/RSSSF_ATRIBUICAO.md) |
| Catálogo editorial de clubes | **35 clubes** | 21 com escudo no catálogo versionado; os demais permanecem com identificação textual |
| Série A de 2026, consulta editorial | **20/20 perfis; 17/20 escudos** | [Classificação e fichas](https://samuelbarrosmacedo.github.io/igfb/#/competicoes/brasileirao/edicoes/brasileirao:2026). Não estende o recorte do ranking (1971–2025) |
| Estimativa histórica de conclusão | **38% (não auditada)** | Valor legado, **não utilizar como progresso real** |
| Progresso global auditado | **indisponível** | Não há denominador nem pesos aprovados para todos os pilares |

A [matriz de fechamento M07](docs/evidence/MATRIZ_FECHAMENTO_M07.md) separa cobertura, aceite e próxima verificação das 15 famílias existentes, sem mudar pontuação. Recalcule os lotes do M07 com `python -m igfb_agent.m07_documentary_summary`. O resumo é local, cruza lotes já integrados e não alimenta a publicação. Para a cobertura de pistas, use `python -m igfb_agent.project_audit` e `python -m igfb_agent.research_backlog`. Nunca aumentar o percentual só porque houve commits. O campo `measured_progress` mede apenas a cobertura de pistas.

## Metas verificáveis

Uma tarefa só é marcada concluída quando o artefato correspondente existe e foi conferido. Marcar teste como aprovado exige execução comprovada, não apenas código de teste.

| ID | Prioridade | Meta / critério de aceite | Situação |
|---|---|---|---|
| M01 | P0 | Recorte 1971–2025 e exclusões expressas no calendário e nas regras | **Concluído — CI 47272774097** |
| M02 | P0 | Auditoria distingue cobertura medida, progresso legado e homologação | **Concluído — CI 47272774097** |
| M03 | P0 | Exportação JSON conservadora com manifesto SHA-256 e fila de pesquisa | **Concluído — CI 47272774097** |
| M04 | P0 | Suíte de testes completa com execução bem-sucedida documentada | **Concluído — 401 Python, 21 Vitest e 28 Playwright na publicação 47854737910; 408 Python no PR #84 integrado, 412 Python no PR #85** |
| M05 | P0 | Fonte oficial localizada para cada uma das 55 temporadas | **Concluído — 55/55 com fonte localizada e conferência registrada; homologação separada** |
| M06 | P0 | Evidências originais arquivadas com SHA-256 e procedência auditável | **Concluído — 55/55 documentos originais arquivados e verificados**, com atribuição por página |
| M07 | P0 | Resultados esportivos homologados por edição, sem duplicidade e com revisão | **Em andamento.** A base publicada tem 54 campeões da Série A homologados. Na base interna: 54 vices da Série A com aceite documental, 41 resultados brasileiros da Libertadores aceitos, 74 resultados de 37 finais da Copa do Brasil validados, 8 títulos mundiais, 14 resultados da Sul-Americana e 25 da Recopa (216 registros internos). Em pesquisa: 470 vínculos candidatos de 2003–2025, 90 transições à Série B e 1097 ocorrências históricas ordinárias. Não converter esses candidatos nem os contextos de 1987 e 2000 em pontos ou aceite esportivo. |
| M08 | P1 | Modelo de pesos calibrado e análise de sensibilidade com dados homologados | **Em andamento:** sensibilidade univariada reproduzida; calibração geral pendente |
| M09 | P1 | Site responsivo com metodologia, pesquisa, cobertura e estado de homologação | **Concluído — interface desktop/mobile e publicação verificadas** |
| M10 | P1 | Build e publicação verificáveis, acessibilidade e testes de ponta a ponta | **Concluído — CI e deploy 47854737910** |

**Contagem de metas integralmente concluídas e validadas: 8/10 (M01–M06, M09–M10).** Controle de aceite das dez metas existentes, não percentual global de conclusão. M07–M08 permanecem abertas. A validação da interface inclui acessibilidade automatizada; não implica auditoria universal de acessibilidade ou inspeção visual de todos os escudos.

## Edição utilizável e bloqueio de homologação

- O dossiê de 2025 oferece os quatro primeiros e os quatro descensos esportivos documentados, com classificação em campo separada do índice. Não representa a tabela integral, nem pontuação do IGFB.
- A CBF permite consulta pública, mas seus [termos de uso](https://www.cbf.com.br/termos-de-uso) restringem reprodução. O repositório referencia os originais e não publica cópias de HTML/PDF. M06 foi concluída com as páginas de edição do RSSSF Brasil, fonte já aprovada, que permitem cópia com crédito ao autor. O ZIP preserva os bytes; o inventário verifica cada SHA-256. A CBF segue como referência de confronto, sem cópia dos seus originais.
- A resolução vigente de 1987 está no dossiê ao lado da convenção provisória IGFB; nenhum dos lados foi promovido a homologação. A fila preserva a divergência e o ranking real continua fechado.

## Entrega incremental recente

- 2026-11-24: `86d9a0f2ac09aefe5669820f1f5fabfadfb9b0ce` sinaliza a referência cbf-santos-2004 como não verificada e de baixa confiança por apontar para notícia de outro clube/ano. Mantida para rastreabilidade, sem valor probatório; existe pista alternativa cbf-santos-112. Releitura confirmou 55 anos, 26 registros e 58 afirmações. Clone local bloqueado por resolução DNS; conector GitHub operacional. Testes Python e arquivamento original não realizados.


- 2026-11-24: commits `65d07d0f7d313a391147a220b346d412f648ace5` e `098a9c9416daf380862c6c813800761c3ca39b9f` integram a reconciliação de evidências à fila de pesquisa e auditoria padrão; relatórios Markdown/CSV passam a consumir a fila reconciliada. Candidatos explicitamente injetados permanecem isolados. Testes Python e CI ainda não comprovados; nenhuma evidência histórica real adicionada. Cobertura 55/55, homologações 0, metas validadas 0/10.


- 2026-11-24: `8eb7ad8fcf5feafe3091ffc68c61461f0ad7aba4` permite injetar inventário e raiz de evidências na exportação pública, preservando os padrões de produção; `7e9edf96b8e46a3cebc16d69d00f5ac890c9c8bb` isola fixtures e acrescenta teste de exportação com arquivo sintético e hash real, sem homologação. Suíte não executada nesta etapa; cobertura de pistas 55/55, arquivos históricos reais 0, homologações 0. Próxima prioridade permanece arquivamento real e execução da CI.


- 2026-11-24: commit `495144e01349496f9d33d29066dcc7321b06b806` fecha as lacunas de 1977 e 1979 com retrospectiva oficial CBF da final de 1977 e perfil de Batista (títulos do Internacional de 1975, 1976 e 1979). Releitura do JSON e validação programática: 55 anos distintos, 26 IDs únicos, 23 URLs distintas, 58 afirmações, nenhum ano fora do recorte. Cobertura de pistas 96,36% → 100%; não equivale à verificação de todos os documentos. Nenhuma homologação, arquivo original ou execução Python comprovada. M05 permanece pendente de revisão documental integral.


- 2026-11-24: commit `d0526e54d1d43fb536ef816e05c8595b3d30c364`: fontes CBF para Bahia 1988, Corinthians 1998–1999, Athletico-PR 2001 e Santos 2002; referência adicional para Santos 2004. Cobertura 48/55 → 53/55; faltam 1977 e 1979. 24 registros e 54 afirmações; sem arquivo original ou homologação. Testes Python e CI pendentes.
- Referência visual indicada pelo usuário: https://www.tiktok.com/@chilenodoscortes/video/7711333263662517522 — acesso falhou; conteúdo e conceito pendentes de inspeção antes de implementação.


- 2026-11-24: commit `c0137a492f8440566b322c88b7d948bd8ffbab09` acrescenta Coritiba 1985, Corinthians 1990 e São Paulo 1991 com textos CBF efetivamente consultados no índice. Cobertura 45/55 → 48/55 (87,27%); 20 registros, 48 afirmações, 7 lacunas: 1977, 1979, 1988, 1998, 1999, 2001 e 2002. Nenhum arquivo original arquivado ou resultado homologado; CI não comprovada.
- Localizada também a RDP 06/2011, que revoga a RDP 02/2011 e reconhece Sport como único campeão de 1987: https://www.cbf.com.br/a-cbf/por-dentro-da-cbf/juridico/a/resolucao-da-presidencia-062011 . Registrar na revisão de 1987, mantendo a convenção própria do IGFB distinta da posição institucional.


- 2026-11-24: commit `ce55a65d4939eaa9eb72283acdbd389fc6b8e4f4` acrescenta 14 temporadas com afirmações explícitas em cinco textos indexados da CBF: Flamengo (1980, 1982, 1983, 1992, 2009, 2019, 2020), Vasco (1997, 2000), Cruzeiro (2013, 2014), Botafogo (1995, 2024), Santos (2004). Excluídos anos pré-1971 e 2026.
- Recontagem JSON: 45/55 (81,82%), antes 31/55 (56,36%); 17 registros; lacunas 1977, 1979, 1985, 1988, 1990, 1991, 1998, 1999, 2001, 2002. Sem bytes originais arquivados, homologação ou execução comprovada da suíte Python.


- 2026-11-24: commit `a1bcea3551dacaac4c7d25eb039090d4a984c8c8` adiciona 11 temporadas com pistas CBF: Fluminense (1984, 2010, 2012), Vasco (1974, 1989), São Paulo (1986, 2006–2008), Guarani (1978), Cruzeiro (2003). Cinco registros novos, quatro URLs distintas novas. Conteúdo consultado via índice de pesquisa; bytes originais não arquivados.
- Recontagem programática do JSON: 31 anos distintos, 31 afirmações, 12 registros, 24 lacunas; cobertura 36,36% → 56,36%. Nenhuma homologação. Suíte Python e CI não comprovadas nesta execução.


- Inventário documental agora exige `source_id` não vazio e `retrieved_at` ISO 8601 com fuso; impede registrar documentos sem origem identificável ou data ambígua.
- Testes atualizados com três cenários negativos: fonte ausente, data inválida e data sem fuso.
- Workflow passa a publicar os relatórios Markdown, CSV e os JSON públicos verificados como artefato `igfb-audit-reports` por 14 dias **apenas após sucesso**.
- **Validação pendente:** commits confirmados, mas sem execução de CI comprovada nesta etapa; não atribuir aceite às metas M01–M04.
- Indicadores de conteúdo permanecem **20/55 (36,36%)**, 35 temporadas sem pistas, 0 arquivos reais e 0 homologações. O progresso global segue sem métrica auditada.


- Implementada reconciliação `igfb_agent/evidence_reconciliation.py` entre documentos SHA-256 verificados e pistas por `source_id`, edição e URL. Documentos não correspondentes são rejeitados.
- `public_export.py` passou a refletir a reconciliação em `coverage.json` e na fila pública de pesquisa, com `verified_archives` e `archived_candidate_count` separados de homologações.
- Cinco testes sintéticos novos e execução do reconciliador adicionada à CI. A execução real da CI ainda precisa ser confirmada.
- Métricas conferidas contra inventário vazio e 20 anos distintos de pistas: **20/55 (36,36%) → 20/55 (36,36%)**; **0 documentos arquivados**; **0 resultados homologados**. Progresso global permanece indisponível.


- Criado `igfb_agent/evidence_inventory.py`: valida arquivo local existente, SHA-256 dos bytes, URL HTTPS, ano e edição canônicos, data de coleta, IDs únicos e impede homologação automática.
- Criado `config/evidence_inventory.json` com inventário **vazio**: não representa evidências existentes.
- Adicionados sete testes de integridade e segurança e etapa de CI para conferir inventário.
- Cobertura de pistas **36,36% → 36,36%**, evidências arquivadas **0 → 0**, homologações **0 → 0**. Meta M06 continua pendente de evidências reais e de execução comprovada dos testes.


- Exportação CSV da fila de pesquisa (`python -m igfb_agent.research_report --format csv --output /tmp/igfb-research-plan.csv`), com 55 linhas, IDs das fontes e prioridades, útil para revisão em planilhas.
- Corrigido teste que exigia 36,36% fixos: agora compara com o valor recalculado e não quebra quando novas fontes forem cadastradas.
- Dois testes para CSV e geração de ambos os formatos no workflow; commits confirmados, mas execução da suíte e CI **ainda não comprovadas**.
- GitHub retornou listas vazias para status e execuções associadas ao commit anterior; isso **não comprova sucesso nem falha** da CI.


- Adicionado `igfb_agent/research_report.py`: transforma a fila de 55 temporadas em relatório Markdown ordenado por prioridade, sem inventar fontes nem aprovações.
- Adicionados testes de formato e recorte; CI configurada para gerar `/tmp/igfb-research-plan.md`.
- Pesquisa externa nesta etapa não encontrou evidência institucional nova suficientemente identificada para cadastro. **Cobertura permanece 20/55 (36,36%)**; nenhuma meta recebeu aceite sem testes executados.

## Próxima fila de execução

Ordem finita até o aceite do projeto; as metas M01–M04 e M09–M10 não devem ser reabertas sem regressão concreta.

1. **Concluído — M06:** 55 originais recuperáveis no [acervo RSSSF](docs/evidence/RSSSF_ATRIBUICAO.md), com autoria, SHA-256 e validade conferida no inventário. Não equivale a homologação.
2. **P0 — M07, revisão esportiva:** (a) reutilizar o aceite autônomo dos [PRs #85](https://github.com/samuelbarrosmacedo/igfb/pull/85) e [#86](https://github.com/samuelbarrosmacedo/igfb/pull/86) para preparar os resultados modernos já documentados, mantendo separadas as divergências administrativas, a classificação e a penalidade; regulamento original da Série A de 2007 continua pendente, embora a Série B de 2008 corrobore quatro transições; (b) auditar as 517 propostas históricas por edição antes de usá-las e conferir a elegibilidade separadamente; 1987 e 2000 permanecem contextos separados; (c) preservar o PR #84 integrado e preparar os lotes de finais da Libertadores/Copa do Brasil já documentados para aceite e cobrir semifinais e demais categorias previstas na matriz que ainda não dispõem de lotes; (d) registrar evidência e validar cada lote de forma reproduzível, sem exigir aprovação manual de dados, sem propagar a aprovação dos campeões. Preservar os 54 campeões aceitos. Para 1987, Flamengo é convenção do IGFB, Sport é o campeão oficialmente reconhecido e não há pontuação enquanto a edição está em revisão. Aceite: resultados exigidos pela matriz com identidade e evidência por edição, divergências resolvidas ou delimitadas, nenhuma duplicidade e teste reproduzível. Os pesos e a publicação final continuam em etapa separada.
3. **P1 — M08, pesos e ranking:** calibrar os pesos exclusivamente sobre dados homologados, executar análise de sensibilidade, verificar invariantes e obter aprovação da metodologia final antes de liberar ranking real. Aceite: modelo reproduzível e relatório de sensibilidade.
4. **Pendência de apresentação já existente — escudos:** concluir os treze escudos ausentes ou documentar a indisponibilidade de fontes adequadas, sem relaxar as verificações de segurança. Não bloquear pesquisa histórica por esta pendência. Aceite: fonte adequada, importação validada e arquivo presente no snapshot publicado, ou fallback explícito quando a fonte não for utilizável.
5. **Encerramento:** repetir a suíte e a conferência de publicação após alterações relevantes; revisar M01–M10 e registrar a decisão de encerramento. Não adicionar novos critérios, referências ou funcionalidades fora do escopo aprovado para prolongar a entrega.

As referências de produto aprovadas estão em [catálogo](docs/REFERENCIAS_PRODUTO_DESIGN_ANALISE.md). São insumos para melhorias pontuais de UX, não uma nova frente obrigatória de implementação e não autorizam mudanças em dados ou metodologia. Novas referências exigem aprovação do proprietário.

## Regras permanentes de continuidade

- Inspecionar o repositório e este roadmap antes de mudar código.
- Entregar pelo menos uma melhoria verificável por etapa; preferir pesquisa histórica e produto útil a microcorreções repetitivas.
- Preservar as regras de 1971–2025, a exclusão de 1937/Taça Brasil/Robertão e a convenção metodológica explícita de 1987.
- Não converter pistas em resultados homologados automaticamente.
- Atualizar tarefas, contagens e evidências após cada etapa; registrar commit e resultados dos testes.
- Não afirmar sucesso de testes, deploy ou CI sem observar a execução.


## Conferência documental — 24/11/2026

Commit `9d6868cd1aad7ee3a38717f2f39d6a8fd8db22da`: conferidos os textos indexados da CBF relativos ao Santos em 2002 e 2004; substituída a URL de baixa confiança de 2004 por retrospectiva específica de 15/08/2020. Contagem de temporadas com fonte marcada conferida: 1 → 3 de 55 (a marca anterior de 2025 não foi reconferida). Cobertura de pistas permanece 55/55. Conferência textual não equivale a arquivamento original nem homologação. Próximo lote: conferir fontes restantes e arquivar originais com hashes. Testes Python não executados nesta etapa.

### Palmeiras — conferência de 24/11/2026
Fonte CBF de 26/08/2024 conferida: 1972, 1973, 1993, 1994, 2016, 2018, 2022 e 2023. Registro textual 3/55 → 11/55; pistas 55/55. Commit 36e5a84ea3654feb3672f7e5c808304d5b073915. Sem arquivamento ou homologação; testes Python não executados.

### Flamengo — conferência de 24/11/2026
Texto CBF de 25/02/2021 conferido: 1980, 1982, 1983, 1992, 2009, 2019, 2020; 1987 identificado separadamente como Copa União, sem homologação nesta etapa. Conferência registrada 11/55 → 18/55. Commit 97a2f83a3f9de222955200a77051e1b207f373e3. Sem arquivamento original nem testes Python. Próximo lote: fontes dos campeões restantes, preservando recorte 1971–2025.

### Conferência documental — Corinthians, Cruzeiro e São Paulo (24/11/2026)
Dois textos indexados da CBF efetivamente consultados: 15/11/2017 (Corinthians e São Paulo) e 02/01/2025 (Cruzeiro). Dez temporadas adicionais, 18/55 → 28/55 marcadas conferidas. Commit cffc884245460b42d10fa761d5651f0b78630dfb. Releitura JSON confirmada; registros anteriores não revalidados, testes Python não executados, originais não arquivados. Próximo: 27 temporadas restantes.

### Conferência documental — Grêmio e Fluminense (24/11/2026)
Textos indexados da CBF consultados: Grêmio 15/09/2024 (1981, 1996), Fluminense 21/07/2025 (1984, 2010, 2012). URLs corrigidas para as versões retornadas pela busca. Marcadas 28/55 → 33/55 temporadas; originais não arquivados, registros anteriores não revalidados. Commit 8e4c0caeede38a3d08160e180a5d1060adbd37c0. A RDP 06/2011 também foi localizada e lida: https://www.cbf.com.br/a-cbf/noticias/juridico/a/resolucao-da-presidencia-062011 revoga a RDP 02/2011 e reconhece Sport como único campeão oficial de 1987; manter divergência explícita e não homologar a convenção IGFB como fato oficial. Testes Python pendentes.

### Conferência Atlético-MG e integração web — 24/11/2026
CBF 02/12/2021, texto recuperado e lido, confirma 1971 e 2021. Commit 34539f3dbef22de778b2da6d46a698fc2d5e84a7; contagem registrada 33/55 → 35/55. Originais não arquivados; registros anteriores não revalidados. Frontend já incorporado à main (comparação anterior à alteração: branch feat/observatorio-web 0 commits à frente, 3 atrás). docs/WEB_VALIDATION.md registra 150 testes Python e 14 frontend locais e oito E2E em execução anterior. A URL pública não pôde ser acessada nesta verificação; configuração IGFB_PAGES_ENABLED e deploy atual não confirmados. Próximo: verificar os checks da main, confirmar configuração Pages e terminar as 20 temporadas restantes. Testes da alteração atual não executados.

### Conferência documental — 24/11/2026
CBF: Vasco 127 anos (21/08/2025), Vasco e São Paulo já decidiram o Brasileirão de 89, e Presidente da CBF parabeniza Botafogo (08/12/2024). Textos recuperados e lidos nesta execução. Oito temporadas adicionais: 1974, 1989, 1990, 1991, 1995, 1997, 2000, 2024. Cobertura marcada 35/55 → 43/55. Commit 4ed008e0254ce2c64d9fb142623e0590845848a7. Releitura JSON confirmada; testes Python e arquivamento pendentes. Registros anteriores não reconferidos. Próximo: 12 temporadas restantes.

### Conferência documental 24/11/2026 — Internacional, Guarani, São Paulo e Corinthians
Textos indexados CBF efetivamente consultados: Batista (26/10/2016), Internacional (02/02/2016), Conselho de Craques (09/04/2019), Edílson (17/09/2024). Cobertura marcada 43/55 → 50/55; commit 6ceecf308dc4abe89a2616ed795c5a581cab7097. Releitura JSON confirmada. Originais e testes Python pendentes. Restam 1977, 1985, 1987, 1988, 2001; registros anteriores não revalidados.

### Conferência documental — 24/11/2026
Textos CBF consultados nesta execução confirmam Coritiba 1985, Bahia 1988 e Athletico-PR 2001. Cobertura registrada 50/55 → 53/55. Resoluções conflitantes de 1987 consultadas; reconhecimento conjunto revogado pela RDP 06/2011, Sport único campeão oficial; reivindicação Flamengo permanece pendente. Restam 1977 e 1987. Commit 5d6a5d25bcde782a52d28c34207c37a05a7826fc. JSON conferido por releitura; testes Python e arquivos originais pendentes; registros anteriores não revalidados.

### 25/11/2026 — revisão jurídica e critério de encerramento
RDP 06/2011 e notícia de 21/02/2011 reconsultadas: Sport único campeão oficial, reconhecimento conjunto revogado. Registro de Flamengo permanece pendente de decisão metodológica, sem promover a homologado. 1977: busca realizada, sem confirmação explícita suficiente nos resultados desta execução. Cobertura registrada permanece 53/55; não equivale à auditoria independente de todas as fontes. Encerrar conferência somente com evidência explícita de 1977 e tratamento separado de fato oficial e convenção em 1987. Próxima fase: arquivamento com hashes, homologação, calibração, deploy e auditoria final. Testes Python não executados.

### 25/11/2026 — controle de integridade documental
Inventário de evidências relido: zero entradas. As 53 temporadas marcadas como conferidas são estados declarados, não prova independente de consulta; as execuções anteriores não apresentam documentação recuperável suficiente para sustentar essa métrica como verificação efetiva. Não promover novos registros nem homologar com base nessas marcações. Preservar as pistas e o histórico, mas exigir recuperação real da fonte e registro de procedência antes de contabilizar cobertura comprovada. Critério de aceite: 55 temporadas com evidências verificáveis, 1987 com distinção entre resultado oficial e convenção. Nenhum arquivo original obtido nesta execução. Progresso documental comprovado pelo inventário: 0/55.

### 25/11/2026 — entrega pública incremental (requisitos do proprietário)
Publicação confirmada pelo proprietário: https://samuelbarrosmacedo.github.io/igfb/ ; validação independente em produção pendente. Proprietário relata ausência de dados e escudos. Prioridade P0: diagnosticar carregamento do manifesto e snapshots em produção, com teste de navegação e dados reais. P1: exibir dados históricos candidatos explicitamente não homologados, sem fabricar ranking. P1: temporada 2026 em dataset separado, com fonte oficial, data de atualização, classificação e resultados disponíveis, sem alterar o recorte histórico 1971–2025 até encerramento e homologação. P2: cadastro de escudos oficiais com procedência e permissão de uso verificadas, fallback textual e teste de carregamento. Aceite: dados visíveis em produção, 2026 identificado como em andamento, escudos rastreáveis, contratos e testes passando; preservar ranking bloqueado até homologação. Inventário relido nesta execução: zero entradas. Exportador v2 relido: crest=None, champion=None, ranking=[] intencionais; não confundir ausência de homologação com falha de rede. Nenhum dado novo ou escudo publicado nesta execução.

### 25/11/2026 — conferência secundária integral
Registro em [docs/evidence/brasileirao-crosscheck-2025.md](docs/evidence/brasileirao-crosscheck-2025.md): 55/55 anos enumerados pela ESPN, verificação estrutural de unicidade e intervalo executada. Não equivale a conferência primária, arquivo original ou homologação. CBF Flamengo e Palmeiras retornaram HTTP 500. Próximo: confrontar candidatos com a referência secundária e recuperar evidências primárias alternativas, preservando 1987 como caso separado.

### 25/11/2026 — cruzamento integral executado
Comparação programática de 28 fontes candidatas com a referência secundária registrada: 55/55 edições comparadas, 54 concordantes, uma divergência (1987: Sport na referência, Flamengo no candidato), sem anos ausentes. Resultado versionado em [brasileirao-reconciliation-2025.json](docs/evidence/brasileirao-reconciliation-2025.json), com hashes dos blobs de entrada. Commit 49d3d1169fe898cd98f0f41dbbe1b556883d616e. Não equivale a homologação nem arquivamento original. Próximo: registrar separadamente a atribuição oficial de 1987 com fonte institucional recuperada e implementar comando reproduzível de reconciliação com testes.

### 25/11/2026 — evolução estrutural do observatório

PR #2, implementação `ed11a192d479cb5cde959f05b4108a7244825c01`: contrato público v3, catálogo independente de clubes e competições, edições/temporada atual, páginas genéricas e estados esportivos separados da homologação. Escudos locais com procedência para Flamengo e Botafogo; fallback nos demais. Convenção de 1987 consumida da configuração, sem prefixo fixo na interface. Atualização diária do calendário e verificação dos hashes após deploy.

Validação confirmada no Actions 45673811691: 161 Python + 20 Vitest + 16 Playwright, schemas, relações e build aprovados. Critérios de extensibilidade e limitações em [WEB_EVOLUTION_AUDIT.md](docs/WEB_EVOLUTION_AUDIT.md); cadastro e migração em [OBSERVATORY_CATALOG.md](docs/OBSERVATORY_CATALOG.md). Homologações permanecem zero. Publicação desta evolução ainda depende da integração e verificação em produção.

### 25/11/2026 — retomada da execução
Acesso GitHub confirmado por leitura da regra de 1987. Decisão vigente: Flamengo* e Sport*, vencedores provisórios IGFB aguardando revisão, Sport oficialmente reconhecido. A ausência de commits nas interações anteriores não demonstra falha do repositório. Critério operacional: cada ciclo deve produzir alteração verificável ou registrar erro concreto de ferramenta; não repetir planejamento como entrega. Próxima ação: validar integração da regra no exportador e testes, sem homologação automática.


### Checkpoint — 25/11/2026: convenção de 1987

- Backend: `f72b6b44` e teste `6ed22100`. CI [45708087910](https://github.com/samuelbarrosmacedo/igfb/actions/runs/45708087910): 151 testes aprovados, incluindo `test_1987_dispute_remains_visible_without_candidates`; logs conferidos.
- Frontend: `5a0c8542` substitui texto obsoleto da linha do tempo pela regra do dataset metodológico. Gravação conferida; build, testes frontend e produção ainda pendentes.
- Aceite restante: validar a interface de 1987, ambos os nomes com asterisco, distinção oficial e ausência de pontuação homologada. Depois retomar reconciliação reproduzível e arquivo documental do Brasileirão.


### 25/11/2026 — publicação do catálogo extensível confirmada

PR #2 integrado em `90134764`; CI 45719719686 e deploy concluídos, dez datasets verificados por HTTP. Integração validada em 162 testes Python, 21 frontend e 16 E2E desktop/mobile. Inspeção manual em produção confirmou temporada, competições/edições, busca, perfil e escudo, 1987 e ranking bloqueado. Correção visual subsequente troca glifos ausentes por ícones SVG da biblioteca existente. Registro detalhado em docs/WEB_EVOLUTION_AUDIT.md. Frente estrutural entregue; próximos cadastros não exigem páginas React específicas. Pesquisa histórica, demais escudos e resultados atuais permanecem pendentes, sem homologação automática.

### 25/11/2026 — dados históricos passam a alimentar o site

**Diagnóstico comprovado:** `docs/evidence/brasileirao-reconciliation-2025.json` já listava 55 temporadas (1971–2025), mas `config/observatory.json` tinha 0 registros, só 1 edição e 2 escudos locais; o frontend consumia `observatory.json` do snapshot, não o relatório de pesquisa diretamente. O problema principal era a etapa ausente de transformação de dados.

**Correção implementada:** Sport cadastrado no catálogo; fontes secundárias declaradas; `igfb_agent.observatory.include_historical_results` gera 55 edições e registros provisórios a partir do cruzamento versionado, validando anos, clubes e a única divergência de 1987. São 54 registros provisórios e um contestado (Flamengo* e Sport*), sempre sem valor de pontuação e sem homologação. Arquivos de pesquisa posteriores passam pelo mesmo exportador; commits em `main` acionam o pipeline do site, que publica snapshots íntegros após testes. A linha do tempo exibe os registros e a home destaca a cobertura real. Nenhum placar, participante ou título fora do cruzamento foi inventado.

**Validação:** CI [45722334903](https://github.com/samuelbarrosmacedo/igfb/actions/runs/45722334903) aprovou 163 testes em `a938e9e8`, incluindo a nova regressão que exige 55 registros e ranking vazio. Correção do teste antigo de ordem de inserção documentada. **Aceite restante:** verificar o novo build e o deploy de `main`, os 55 registros acessíveis em produção e o escudo de cada clube. Escudos verificados: 2/18; não usar imagens sem procedência. Arquivamento de evidências/homologação histórica continua pendente (0/55), não confundir registros publicados com títulos homologados.

### 26/11/2026 — rastreabilidade dos registros públicos
Deploy anterior confirmado no workflow [45722772205](https://github.com/samuelbarrosmacedo/igfb/actions/runs/45722772205): 163 Python, 21 frontend, 16 E2E e 10 datasets publicados. Novo passo: associar as 65 afirmações candidatas de 28 fontes CBF às 55 edições e registros do cruzamento, além da referência secundária. Conferência estrutural dos arquivos versionados: 65/65 relações fonte/ano/clube válidas. Exportador rejeita relações divergentes, não promove conferência declarada a verificação nova, e usa formato desconhecido quando não documentado. Commits a7f15d54 e 57c12921; teste de regressão acrescentado, CI desta alteração ainda pendente. Próximo: verificar CI/deploy, arquivar evidência primária e revisar resultados; completar escudos e expandir competições sem pontuação prematura.

### 26/11/2026 — importação de escudos
Fontes Commons de Palmeiras e Santos revisadas em config/crest_sources.json. Importador a287abeb e integração ao build 1064fef. Execução [45863584405](https://github.com/samuelbarrosmacedo/igfb/actions/runs/45863584405) falhou em Unsafe SVG; deploy não ocorreu. Correção fc37b779 permite somente DTD SVG padrão, mantendo rejeição de entidades e validação do catálogo. Causa específica ainda não confirmada por novo CI. Aceite: download, hash, validação, build e publicação dos dois escudos; depois ampliar para 18/18. Não contabilizar fontes como imagens publicadas.

### 26/11/2026 — isolamento de falhas de escudos
Workflow 45873497907 confirmou rejeição de Santos_logo.svg (Unsafe SVG); motivo exato dentro da condição tamanho/entidades ainda indeterminado. Commits 3c5e95de e b37607c2 isolam falhas por clube, removem arquivos rejeitados e preservam validação final. Não relaxar segurança para publicar Santos. Próximo aceite: CI/deploy e confirmação de Palmeiras; obter alternativa segura para Santos, completar 18 escudos. A contagem confirmada permanece 2/18 até verificação em produção.


### 28/11/2026 — escudos e retomada após migração de conversa

- A execução [46147886820](https://github.com/samuelbarrosmacedo/igfb/actions/runs/46147886820), no commit `946c900514b47be091bc5f8b3ac8dbe7b17f71ad`, concluiu build e deploy. Logs: Palmeiras, Atlético-MG e Cruzeiro importados; Santos rejeitado como Unsafe SVG. Flamengo e Botafogo já constavam no catálogo local. 163 testes Python, 21 frontend, 16 E2E e 10 datasets publicados com verificação de integridade. Cobertura por build publicado: 3/18 → 5/18; inspeção visual individual ainda pendente.
- Este lote substitui a fonte rejeitada do Santos por variante Commons de 2022 com duas estrelas e coroa dourada (arquivo listado como 18 KB na página de descrição) e cadastra nove novas fontes: Grêmio, Fluminense, São Paulo, Internacional, Guarani de Campinas, Coritiba, Bahia, Athletico-PR e Madureira. Páginas de descrição e classificação PD-textlogo consultadas; direitos de marca podem subsistir. Nenhuma mudança no importador nem no pipeline. A fonte antiga do Santos permanece rastreável no histórico Git.
- Validação estrutural pré-commit: 13 fontes de importação, 2 escudos locais, 15 IDs distintos de clubes existentes no catálogo de 18. Procedência cadastrada: 6/18 → 15/18; escudos publicados comprovados permanecem 5/18 até o novo CI. Não afirmar que os novos arquivos foram baixados ou validados antes do build.
- Restam fontes adequadas de Corinthians, Vasco e Sport; não usar bandeiras, uniformes, escudos de homônimos ou arquivos com licença inadequada. Próximo aceite: conferir logs do novo build, escudos efetivamente importados, snapshot publicado e inspeção visual individual; depois resolver os três restantes. Manter fallback quando necessário.
- Histórico: 55/55 temporadas com pistas, 65/65 relações fonte/ano/clube estruturalmente conferidas conforme checkpoint anterior, 0/55 homologações e zero originais arquivados confirmados nos logs de auditoria da execução acima. Progresso global não auditado. Após concluir escudos, retomar evidências primárias e homologação; não alterar regras de 1971 nem gerar ranking prematuro.


### 04/12/2026 — reconciliação de aceite e diagnóstico da publicação

- Execução [47272774097](https://github.com/samuelbarrosmacedo/igfb/actions/runs/47272774097), commit `5ff42e644bafff85202d5524760703da0ab23dee`: jobs validate-build e deploy bem-sucedidos. Logs conferidos: 163 Python, 21 Vitest, 16 Playwright, 10 datasets válidos e 10 datasets efetivamente publicados com verificação de integridade. Testes de recorte, auditoria, integridade, bloqueio de ranking e acessibilidade desktop/mobile confirmados. Metas validadas registradas no painel: 0/10 (estado desatualizado) → 6/10 (reconciliação, não seis novas implementações).
- Inventário relido: zero evidências arquivadas. Logs: 65 candidatos, 55 temporadas com pistas, 24 páginas marcadas como conferidas, 28 fontes sem bytes arquivados, zero resultados aprovados. Nenhuma homologação nesta etapa.
- Escudos: 10 importações confirmadas (Palmeiras, Santos, Atlético-MG, Cruzeiro, Grêmio, São Paulo, Internacional, Bahia, Athletico-PR, Madureira), somadas a Flamengo e Botafogo locais: 12/18 presentes no build publicado, antes 5/18 no checkpoint de 28/11. Inspeção visual individual não realizada nesta etapa.
- Bloqueios exatos: Fluminense (`Unexpected SVG DTD`), Guarani e Coritiba (`SVG ativo ou com referência externa`); Corinthians, Vasco e Sport sem fonte cadastrada. Pesquisa no Commons localizou variantes raster de Fluminense e Guarani com classificação PD-textlogo, mas o importador vigente aceita somente SVG; não cadastradas. Corinthians SVG recortado está sob pedido de remoção por copyright, Vasco SVG identificado é bandeira, e `Logo Sport.svg` refere-se a jornal espanhol: descartados. Preservar a proteção do importador e não contar candidatos como escudos publicados.
- Catálogo de referências: 16 entradas aprovadas na última seleção, incluindo Brasileirão em Dados e DataFut como entradas distintas; nenhuma referência nova incorporada nesta execução.
- Diagnóstico do coletor existente: `igfb_agent/__main__.py` registra SHA-256 de texto extraído, mas não guarda os bytes originais nem alimenta o inventário. Portanto, executar a coleta experimental não resolve M06 por si só. Próxima ação prioritária: fluxo de recuperação documental controlado com validação real do inventário, respeitando direitos de uso; não homologar automaticamente.
- Nenhum código ou dataset esportivo alterado neste checkpoint; não é necessário declarar novos testes executados. A evidência de CI acima pertence ao commit anterior e foi efetivamente consultada.


### 04/12/2026 — aquisição documental local (PR #3)

- Base recuperada: main `9f6701df`, com M05 registrada como concluída, 29 fontes oficiais, 66 afirmações candidatas e 55 temporadas com pistas. CI e publicação [47451156793](https://github.com/samuelbarrosmacedo/igfb/actions/runs/47451156793) concluídas; logs confirmam 165 testes Python, 21 frontend, 10 datasets válidos e dez importações de escudos. Dois escudos locais permanecem; 12/22 identidades no build publicado. Fluminense, Guarani e Coritiba ainda rejeitados pelas verificações de segurança.
- Implementação `fd9ad4623fa903391b63e07628666196bb5e8559` em [PR #3](https://github.com/samuelbarrosmacedo/igfb/pull/3): comando `igfb_agent.acquire_evidence`, dez testes sintéticos e [instruções](docs/LOCAL_EVIDENCE_ARCHIVE.md) (arquivo disponível na branch do PR até integração). Recupera bytes HTTP de fonte CBF cadastrada, exige confirmação das condições de cópia local, mantém armazenamento fora do checkout, deduplica por hash, registra URL inicial/final, tipo, data e edições, valida inventário e preserva estado não homologado.
- CI do PR [47470691287](https://github.com/samuelbarrosmacedo/igfb/actions/runs/47470691287): logs conferidos, 175 testes Python aprovados, incluindo os dez novos; validação do calendário, inventário e exportação pública passou. Workflow web [47470691289](https://github.com/samuelbarrosmacedo/igfb/actions/runs/47470691289) ainda em execução no momento deste registro. PR aberto, integração e publicação da alteração não confirmadas.
- Limites: teste de aquisição usa bytes sintéticos, não acesso HTTP real à CBF. Clone local bloqueado por DNS; não há armazenamento privado persistente autorizado nesta execução. Nenhuma notícia copiada para repositório público. M06 continua aberta: 0/55 temporadas com originais arquivados, 0 homologações; progresso de aceite permanece 7/10.
- Próximo passo finito: confirmar a CI restante e integrar o PR; recuperar um documento real em arquivo privado após conferir permissão de cópia e disponibilidade da fonte; verificar conteúdo, procedência, hash e reconciliação; depois processar as fontes restantes sem redistribuição não autorizada. A decisão sobre armazenamento privado recuperável e acesso para revisão deve preceder a contabilização de evidências reais.


**Atualização posterior:** o acervo RSSSF desta entrega encerra M06 na main sem necessidade de arquivar os documentos da CBF. O PR #3 permanece como fluxo alternativo para casos que exijam guarda privada; o estado histórico relatado acima não descreve o inventário atual.


### 05/12/2026 — classificações da Série A de pontos corridos (PR #5)

- Base `6d681f5c42e41f47b710365fda417e4ef88fa1c5`; 54 campeões aceitos, 55 documentos arquivados e 8/10 metas concluídas, sem alteração metodológica.
- [PR #5](https://github.com/samuelbarrosmacedo/igfb/pull/5), commit validado `b19c8e54248a77482e199c97968f36101bb5c13b`: módulo `igfb_agent.serie_a_standings_review`, oito testes, documentação e geração automática do relatório de revisão JSON nos artefatos do CI.
- A primeira execução rejeitou seis edições (17/23); a segunda reconheceu a exceção documentada de 2016 (18/23); a terceira corrigiu o leitor HTML de 2018 para tags de célula/linha com fechamento implícito, confirmando 19/23. Nenhuma inconsistência foi corrigida com valores inventados.
- [CI 47479914450](https://github.com/samuelbarrosmacedo/igfb/actions/runs/47479914450): **179 testes Python aprovados**, inclusive os oito novos; exportação e artefato de revisão gerados. Saída dos originais RSSSF com hashes validados: 19 tabelas, 386 linhas de participação, 76 posições de top quatro (incluem campeões já aceitos), 62 indicações textuais de descenso, zero novos resultados homologados. As quatro lacunas são 2004, 2010, 2019 e 2021. O relatório é de candidatos, não uma classificação histórica homologada nem fonte de pontuação.
- O workflow web [47479914539](https://github.com/samuelbarrosmacedo/igfb/actions/runs/47479914539) ainda executava os testes de interface no momento do checkpoint; PR aberto, não integrado. Não contabilizar os dados como publicação de produção.
- Limites: nomes da fonte ainda precisam de resolução de identidade; marcas de descenso não esgotam as quedas reais; ausência de marca não implica permanência. 2004 apresenta divergência de jogos na fonte, 2010 exige investigação da extração, 2019/2021 têm tabelas parciais detectadas; preservar essas lacunas até obter evidência suficiente. 2013 requer revisão administrativa. A seleção de resultados segue o processo de aceite existente.
- Próxima entrega: fechar lacunas das quatro edições e revisar identidades e critérios de descenso antes de propor novo lote de homologação. M07 e M08 continuam abertas; 8/10 não é percentual global do IGFB.


### 05/12/2026 — estado consolidado da revisão esportiva

- [Vices da Série A](docs/evidence/FILA_VICES_SERIE_A.md): 54 confrontados, sem homologação; 1987 tratado separadamente.
- [Classificações modernas](docs/evidence/REVISAO_CLASSIFICACOES_SERIE_A.md) e [identidades](docs/evidence/REVISAO_IDENTIDADES_LOTE_FINAL.md): 23/23 tabelas e 470/470 vínculos candidatos de 2003 a 2025; os originais foram preservados. Não são participações ou posições homologadas.
- [Estudo de 2013](docs/evidence/REVISAO_ADMINISTRATIVA_SERIE_A_2013.md) reconcilia 380 jogos, sem atribuir descenso. O piloto de [2016–2017](docs/evidence/PILOTO_DESCENSO_2016_2017.md), [2018–2019](docs/evidence/PILOTO_DESCENSO_2018_2019.md), [2020–2021](docs/evidence/PILOTO_DESCENSO_2020_2021.md), [2022–2023](docs/evidence/PILOTO_DESCENSO_2022_2023.md) e [2024–2025](docs/evidence/PILOTO_DESCENSO_2024_2025.md) confronta 40 casos com regulamentos, tabelas e a divisão seguinte, sem decisão de pontuação.
- [Copa do Brasil](docs/evidence/FILA_FINAIS_COPA_DO_BRASIL.md): 11 finais e 22 alegações candidatas. Não inclui semifinais ou originais CBF arquivados.
- [Edições de 1971 e 1972](docs/evidence/PILOTO_PARTICIPACOES_SERIE_A_1971_1972.md): 46 participações candidatas por roster e jogos do mesmo acervo; 34 vínculos e 12 identidades ainda sem ID. A comparação não homologa participações nem resolveu os demais formatos.
- [Apresentação de 1987](config/project_rules.json) alinhada ao [registro do aceite](docs/evidence/ACEITE_CAMPEOES_SERIE_A.md), sem mudar resultados, critérios, pontos ou o bloqueio do ranking. M07 e M08 permanecem abertas; **8/10 metas** de aceite, não percentual da pesquisa.


### 05/12/2026 — consolidação após os lotes de 1975–1978

- **Homologação:** [54 campeões incontroversos](docs/evidence/ACEITE_CAMPEOES_SERIE_A.md) são os únicos resultados aceitos. Os 54 vices conferidos seguem no [lote candidato](docs/evidence/FILA_VICES_SERIE_A.md). A edição de 1987 e o ranking geral seguem fora da homologação.
- **Transições entre divisões:** 90 presenças na Série B após a participação na Série A, verificadas para 2003–2025. Em 86 casos há fonte institucional de presença e em quatro a fonte é imprensa. Confirmar o regulamento é uma verificação diferente: 64 casos têm texto primário conferido, incluindo [2013](docs/evidence/PILOTO_DESCENSO_2012_2013.md) e [2014](docs/evidence/PILOTO_DESCENSO_2014_2015.md); faltam 26 de sete edições (2003–2009). A presença não prova sozinha a causa da transição. Ver [2003–2005](docs/evidence/PILOTO_DESCENSO_2003_2005.md) e o [dossiê administrativo de 2013](docs/evidence/REVISAO_ADMINISTRATIVA_SERIE_A_2013.md).
- **Participações antigas:** de 1971 a 1978, 358 ocorrências candidatas em oito edições; 161 com ID já existente, 60 com proposta de vínculo e 137 ainda sem proposta. Os arquivos-base preservam seus campos nulos. Ver [1971–1974](docs/evidence/TERCEIRA_FILA_IDENTIDADES_SERIE_A_1971_1974.md), [1975–1976](docs/evidence/VINCULOS_HISTORICOS_1975_1976.md) e [1977–1978](docs/evidence/PILOTO_PARTICIPACOES_SERIE_A_1977_1978.md).
- **Copas:** [Copa do Brasil](config/copa_do_brasil_final_candidates.json) tem 16 finais e 32 alegações candidatas; a Libertadores tem dez finais documentadas ([2016–2020](config/libertadores_2016_2020_final_candidates.json) e [2021–2025](config/libertadores_final_candidates.json)) e 13 alegações brasileiras. Clubes estrangeiros aparecem apenas como contexto, inclusive nas duas finais sem brasileiros. Estes lotes não cobrem semifinais.
- **Validação:** 8/10 metas originais concluídas e validadas. M07 e M08 continuam abertas; não há autorização para liberar ranking ou recalibrar pesos com registros candidatos.

### 05/12/2026 — recontagem documental após o piloto de 1989

- O [resumo reproduzível](igfb_agent/m07_documentary_summary.py) reconcilia as 807 presenças candidatas de 1971–1986 e 1988–1989 sem contar propostas de identidade como novas participações. Há 344 vínculos a IDs existentes, 69 propostas e 394 sem proposta. Os [módulos de 1987](docs/evidence/PILOTO_CONTEXTO_MODULOS_1987.md) ficam fora desse total: 16 clubes com jogos no Verde e 15 no Amarelo, sem somar módulos ou contar o América-RJ apenas por estar na tabela de jogos. Em 1986 contam apenas os 44 iniciais e quatro ingressos efetivos no nível principal, não todo o torneio paralelo. Os campos de identidade dos originais continuam intactos.
- Os 90 movimentos documentados de 2003–2025 continuam em trilha separada: 64 casos com texto oficial do regulamento conferido, 26 pendentes em sete edições. Conferir a regra não confirma a causa de cada movimento. O dossiê administrativo também permanece separado de qualquer pontuação.
- As 16 finais da Copa do Brasil somam 32 alegações candidatas; as 35 finais da Libertadores somam 34 alegações brasileiras candidatas. Finais sem clubes brasileiros são contexto de cobertura, não candidatos estrangeiros. Semifinais ficam fora desses lotes.
- Os 54 campeões da Série A já aceitos são a única homologação no recorte. M07/M08 seguem abertos, 8/10 metas concluídas e ranking sem autorização de publicação.


### 07/12/2026 — conciliação de continuidade e títulos mundiais

- Main recuperada em `063894b6925a43b934ab760d14c7a4e45ccb047d`; PRs #79–83 incorporaram classificação de 2026, interface mais limpa, copas, cinco finais estaduais adicionais e resultado da Copa do Brasil de 2026. O [deploy 47854737910](https://github.com/samuelbarrosmacedo/igfb/actions/runs/47854737910) terminou com sucesso; logs: 401 Python, 21 frontend, 28 Playwright, 10 datasets válidos, doze escudos importados e dois locais. Catálogo: 27 clubes, 15 fontes de importação. Os três SVG rejeitados seguem protegidos; 14/27 presentes no build.
- O dossiê M07 versionado registra 1097 ocorrências antigas, 574 vínculos, 284 propostas e 239 sem proposta; tabela principal conciliada com esse registro, não com suposição de aprovação. Pontos corridos: 23/23 tabelas, 470/470 vínculos; vices: 54/54 para revisão; 90 transições; 92 finais nacionais/continentais documentadas. Nenhuma dessas linhas foi promovida automaticamente.
- [PR #84](https://github.com/samuelbarrosmacedo/igfb/pull/84), commit `4b0dbcc2bda58ed533970a52892fc2d47e53dd3e`: ledger, extrato validado, testes e documentação para oito títulos brasileiros mundiais candidatos no recorte 1971–2025. Pesquisa de 55 eventos realizados (32 clássicos, 20 Mundial FIFA anterior, dois Intercontinental moderna e um Mundial expandido); fontes FIFA/RSSSF consultadas por texto recuperado/índice. Separação de 2000/2025 preservada; não atribui categoria de pontuação à Intercontinental moderna. Nenhum original FIFA arquivado, nenhuma homologação ou mudança de pesos.
- [CI 47910814860](https://github.com/samuelbarrosmacedo/igfb/actions/runs/47910814860) concluída: 408 testes Python, incluindo sete novos; comando do lote, exportação e demais verificações passaram. [CI web 47910814886](https://github.com/samuelbarrosmacedo/igfb/actions/runs/47910814886) ainda em execução neste registro; integração do PR não confirmada. A fila de execução é unificada pelo repositório; o histórico interno completo do Dot não pôde ser recuperado. Não atribuir autoria específica a commits sem evidência.
- Próximo: confirmar CI web e integrar o PR; preparar aceites dos lotes documentais existentes e fechar as lacunas de critérios ainda sem evidência antes de M08. O projeto permanece 8/10 metas, 54 campeões homologados e ranking bloqueado.


### 07/12/2026 — integração mundial e pré-aceite dos vices

- PR #84: validações [Python](https://github.com/samuelbarrosmacedo/igfb/actions/runs/47910814860) e [web](https://github.com/samuelbarrosmacedo/igfb/actions/runs/47910814886) concluídas com sucesso. Integrado na main em `c840c46a08b859bf3827341a30ccc966a198a64a`. Continua sendo pesquisa sem homologação. CI Python da main 47941479667 concluída; publicação posterior ainda não conferida.
- [PR #85](https://github.com/samuelbarrosmacedo/igfb/pull/85), commit `39d8603a9868073dacf48eca7e2556744c6d25dd`: pacote congelado de 52 vices, confrontado com documentos originais, SHA-256 e campeões aceitos; tabela para leitura humana, quatro testes e verificação automatizada. Exclui 1987 (tratamento separado) e 2019/2021 (documentos originais parciais). Não inventa revisores, decisões ou aprovação. O hash SHA-256 do JSON confirmado pelo CI é `cba4ae0cc79e254e9cb19b5dc6213a7760c54cb0065dbf9ebc55bb293763f8a4`.
- [CI 47941751094](https://github.com/samuelbarrosmacedo/igfb/actions/runs/47941751094) concluída com 412 testes Python, quatro novos, verificação reproduzível do lote e exportação. CI web 47941751170 ainda em execução ao registrar este checkpoint; PR #85 aberto. Não liberar pontuação ou ranking sem as decisões exigidas.
- Reconciliação de continuidade: consulta ao contexto do J.A.R.V.I.S. não recuperou novos registros de aceite; conferidos o histórico da main e os PRs, sem assumir aprovações adicionais. Contagem de metas permanece 8/10; resultados homologados 54; 52 vices aptos à revisão explícita, zero vices homologados. Se o proprietário aceitar o lote exato, registrar decisão vinculada à versão e materializar os resultados pelo protocolo existente. Em paralelo, resolver os documentos finais de 2019/2021 e demais lacunas M07.
