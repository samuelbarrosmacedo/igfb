# Aceite histórico 01: campeões da Série A

Em 5 de dezembro de 2026, 03:23 UTC, o mantenedor do IGFB aprovou a [lista então exibida](https://github.com/samuelbarrosmacedo/igfb/blob/b137bb65b3c637e03e79f4175fa7afd7980313da/docs/evidence/REVISAO_CAMPEOES_SERIE_A.md). O aceite fica vinculado ao SHA-256 dessa lista e às evidências RSSSF de cada edição. O lote contém **54 edições**, de 1971 a 2025, sem 1987. O [registro de decisões](../../config/serie_a_champion_acceptance.json) conserva as ligações edição/clube/evidência. Arquivar evidência continua distinto de aprovar um resultado.

**1987 permanece em tratamento separado.** O Flamengo venceu o Módulo Verde e é a convenção indicada para o IGFB; o Sport é o campeão oficialmente reconhecido. A fila não registra um segundo campeão oficial nem soma os dois resultados. Nenhuma das alternativas entra neste lote nem na pontuação real.

## Sensibilidade parcial e reproduzível

O peso experimental de um título da Série A é 450 pontos. Comparar 360, 450 e 540 pontos (±20%) nos mesmos 54 registros muda o total proporcionalmente, mas **não muda nenhuma posição** entre os 16 clubes desse recorte: ele pontua apenas um tipo de resultado e daí não se pode inferir estabilidade do ranking geral. Em cenários separados, a escolha para 1987 acrescentaria um título somente ao Flamengo (convenção) ou somente ao Sport (atribuição oficial), com +360, +450 ou +540 no componente isolado. São hipóteses explícitas, não novas decisões nem intervalos de confiança.

Reprodução: `python -m igfb_agent.serie_a_acceptance` materializa o lote; `python -m igfb_agent.serie_a_acceptance --sensitivity` calcula o teste parcial. Nenhum escore do cenário é exportado pelo site.

## Condições de fechamento

- **M07:** completar a revisão separada de 1987 e reconciliar os vices, colocações, participações, descensos e demais competições que entram na matriz. A cobertura documental e o lote de campeões não substituem esse trabalho.
- **M08:** calibrar pesos e penalidades sobre a base homologada, testar efeitos entre pilares e períodos, publicar o método/evidências e obter a autorização específica antes de divulgar o ranking definitivo.
