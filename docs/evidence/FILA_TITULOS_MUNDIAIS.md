# M07 — títulos mundiais, 1971–2025

Lote de pesquisa de 07/12/2026. O escopo deriva dos três critérios mundiais já presentes em scoring.py; não cria pesos nem regras novas. As fontes foram consultadas por texto recuperado e resultados indexados, sem arquivamento dos originais FIFA. Não é homologação.

| Categoria existente | Edições com pesquisa de vencedores | Candidatos brasileiros |
| --- | ---: | ---: |
| Intercontinental clássica (1971–2004) | 32 | 4 |
| Mundial FIFA (2000 e 2005–2023) | 20 | 4 |
| Intercontinental FIFA moderna (2024–2025; contexto separado) | 2 | 0 |
| Mundial expandido (2025) | 1 | 0 |

Os 55 eventos realizados não são 55 temporadas únicas; em 2000 e 2025 coexistem eventos de formatos diferentes. Não houve Intercontinental clássica em 1975 e 1978. Não entram títulos anteriores a 1971 neste lote.

| Edição | Clube | Categoria já existente |
| --- | --- | --- |
| 1981 | flamengo | world_classic |
| 1983 | gremio | world_classic |
| 1992 | sao_paulo | world_classic |
| 1993 | sao_paulo | world_classic |
| 2000 | corinthians | world_fifa_annual |
| 2005 | sao_paulo | world_fifa_annual |
| 2006 | internacional | world_fifa_annual |
| 2012 | corinthians | world_fifa_annual |

O Boca Juniors venceu a Intercontinental clássica de 2000, separada do Mundial FIFA vencido pelo Corinthians. Em 2025, Chelsea venceu o Mundial expandido e PSG a Intercontinental moderna. As duas taças intermediárias da Intercontinental moderna não são títulos mundiais. Não atribuir automaticamente a categoria clássica à Intercontinental moderna: a classificação metodológica futura precisa de decisão explícita, embora não haja campeão brasileiro em 2024–2025.

Fontes consultadas:
- RSSSF: https://www.rsssf.org/tablest/toyota.html
- FIFA: https://www.fifa.com/en/tournaments/mens/club-world-cup/usa-2025/articles/flamengo-trophy-tour
- FIFA: https://inside.fifa.com/en/tournaments/mens/clubworldcup/uae2017/news/renato-gaucho-bringing-belief-to-gremio-2920869
- FIFA: https://www.fifa.com/pt/tournaments/mens/intercontinentalcup/2026/articles/copa-libertadores-titulos-brasil-argentina-recorde
- FIFA: https://inside.fifa.com/organisation/president/news/fifa-president-says-football-must-embrace-the-entire-world-during-fifa-club
- FIFA: https://inside.fifa.com/tournaments/mens/clubworldcup/qatar2020/news/a-world-first-for-the-new-millennium
- FIFA: https://www.fifa.com/es/tournaments/mens/fifa-club-world-cup/saudi-arabia-2023/articles/fixture-partidos-y-calendario-de-la-copa-mundial-de-clubes-de-la-fifa-2023
- FIFA: https://www.fifa.com/en/tournaments/mens/intercontinentalcup/2026/articles/teams-dates-venues-history
- FIFA: https://media.fifa.com/en/tournaments/mens/fic2025/news/paris-saint-germain-defeat-flamengo-to-make-history-in-qatar
- FIFA: https://www.fifa.com/en/articles/chelsea-paris-saint-germain-highlights-match-report

Reprodução: `python -m igfb_agent.world_champion_review`. O ledger mantém candidatos e contexto externo separados, com validação de escopo, identidades, categorias e estado. O resultado não é exportado para o site e não gera pontuação. Próximo aceite: obter evidências arquiváveis conforme condições de uso e aprovação explícita do lote.

## Aceite documental interno — 11/12/2026

Os oito candidatos do recorte passaram no confronto de duas proveniências: uma institucional (FIFA, CONMEBOL ou o clube) e uma histórica independente (RSSSF). São quatro da Intercontinental clássica e quatro do Mundial FIFA anual, todos com edição e clube vinculados aos IDs existentes. A pesquisa original acima permanece congelada como trilha. O aceite não alimenta o ranking nem altera elegibilidade, pesos ou publicação.

| Edição | Clube campeão | Adversário | Placar na partida | Pênaltis |
| --- | --- | --- | --- | --- |
| Intercontinental 1981 | Flamengo | Liverpool | 3–0 | — |
| Intercontinental 1983 | Grêmio | Hamburger SV | 2–1 após prorrogação | — |
| Intercontinental 1992 | São Paulo | Barcelona | 2–1 | — |
| Intercontinental 1993 | São Paulo | Milan | 3–2 | — |
| Mundial FIFA 2000 | Corinthians | Vasco da Gama | 0–0 | 4–3 |
| Mundial FIFA 2005 | São Paulo | Liverpool | 1–0 | — |
| Mundial FIFA 2006 | Internacional | Barcelona | 1–0 | — |
| Mundial FIFA 2012 | Corinthians | Chelsea | 1–0 | — |

O módulo `igfb_agent.world_champion_acceptance` registra os nove URLs, os identificadores, os fatos que foram confrontados e os SHA-256 das páginas consultadas, sem redistribuir o HTML. A trilha offline confere cobertura e IDs: `python -m igfb_agent.world_champion_acceptance`. Com cópias das fontes nomeadas pelas chaves de `SOURCES`, `--source-dir` também confere hashes e evidências nas duas versões dos registros; uma página dinâmica que mudou exige nova conferência, não atualização cega de hash. Não se atribuiu campeão brasileiro ao Mundial expandido de 2025 ou à Intercontinental moderna de 2024–2025. A final de 2000 do Corinthians não substitui o título do Boca na Intercontinental clássica.
