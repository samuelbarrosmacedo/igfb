# IGFB | Matriz de fechamento M07

Inventário reproduzível de **15 famílias e 27 tipos de resultado** já previstos no motor. Não mede percentual de conclusão, não cria pesos e não alimenta a publicação. O recorte de pontuação termina em 2025; consulta editorial pode ter anos posteriores.

| Família | Tipos de resultado | Evidência disponível | Estado do dado | Próxima verificação |
| --- | --- | --- | --- | --- |
| `world_classic` | champion | 32 edições pesquisadas, 4 candidatos brasileiros | Candidatos | Vincular cada candidato a evidência verificável da edição; separar o Mundial FIFA de 2000. [Base](FILA_TITULOS_MUNDIAIS.md) |
| `world_fifa_annual` | champion | 20 edições pesquisadas, 4 candidatos brasileiros | Candidatos | Reproduzir prova dos títulos de 2000, 2005, 2006 e 2012; não inferir regra da Intercontinental moderna. [Base](FILA_TITULOS_MUNDIAIS.md) |
| `world_expanded` | champion | Mundial 2025 pesquisado, sem campeão brasileiro | Contexto documentado; não é lacuna de campeão brasileiro | Verificar a distinção de formato e preservar 2025 fora da Intercontinental moderna. [Base](FILA_TITULOS_MUNDIAIS.md) |
| `libertadores` | champion, runner_up, semifinal | 55 finais 1971–2025 e 10 chaves recentes | 41 resultados brasileiros de finais com aceite interno | Fechar o denominador histórico de semifinais por formato; chaves estrangeiras não são resultados brasileiros. [Base](DOSSIE_REVISAO_M07.md) |
| `brasileirao` | champion, runner_up, third, fourth | 54 campeões, 54 vices e 16 terceiros/quartos recentes | 54 campeões no recorte público; 54 vices com aceite interno | Ampliar terceiros/quartos em tabelas completas. Tratar 1987 e 2000 sem importar regras de outros anos. [Base](DOSSIE_REVISAO_M07.md) |
| `copa_do_brasil` | champion, runner_up, semifinal | 37 finais 1989–2025, 10 chaves recentes | 74 resultados de finais validados internamente | Resolver IDs canônicos de 6 finais e fechar a cobertura histórica de semifinais. [Base](DOSSIE_REVISAO_M07.md) |
| `sul_americana` | champion, runner_up | 22 finais ordinárias e 2 edições excepcionais | Documental | Reconciliar registros de 2012 e 2016 sem inventar jogo ou atribuição; verificar elegibilidade dos demais. [Base](DOSSIE_REVISAO_M07.md) |
| `conmebol_mercosul` | champion, runner_up | 12 finais, 14 resultados brasileiros | Documental | Reconciliar clube e edição na chave do catálogo; preservar as duas copas nos anos sobrepostos. [Base](DOSSIE_REVISAO_M07.md) |
| `recopa` | champion, runner_up | 33 edições, uma sem final | Documental | Resolver rótulos de edição e manter a edição sem jogo sem vice; não duplicar partidas compartilhadas. [Base](DOSSIE_REVISAO_M07.md) |
| `supercopa` | champion, runner_up | 8 edições no recorte; 2026 só consulta | Documental | Validar o identificador da copa doméstica e os jogos compartilhados de 1990, separados da competição continental. [Base](DOSSIE_REVISAO_M07.md) |
| `estadual` | champion, runner_up | Nove competições no catálogo editorial; sem denominador de ranking | Consulta editorial não equivale a aceite | Distinguir candidatas pela jurisdição e pela edição; fechar escopo elegível antes de contar resultados. [Base](../OBSERVATORY_CATALOG.md) |
| `serie_a_participation` | participated | 470 linhas modernas, 1097 históricas ordinárias, 120 presenças cruzadas | Presença factual não prova elegibilidade | Resolver 79 lacunas e testar as 442 propostas de identidade; preservar contextos de 1987 e 2000. [Base](DOSSIE_REVISAO_M07.md) |
| `relegation_a_b` | relegated | 90 transições 2003–2025; 86 com regra primária da Série A | Documental | Resolver 4 casos sem regra primária da Série A e auditar o recorte anterior a 2003. [Base](DOSSIE_REVISAO_M07.md) |
| `relegation_b_c` | relegated | 12 de 12 na Série B de 2023–2025 | Piloto documental; sem vínculo canônico | Expandir por edição somente após cruzar regra, posição final e presença na divisão seguinte. [2023](PILOTO_DESCENSOS_B_C_D_2023.md), [2024](PILOTO_DESCENSOS_B_C_D_2024.md). [Base](PILOTO_DESCENSOS_B_C_D_2025.md) |
| `relegation_c_d` | relegated | 12 de 12 na Série C de 2023–2025 | Piloto documental; sem vínculo canônico | Verificar a fase definida no regulamento de cada ano e distinguir descenso de fim da vaga. [2023](PILOTO_DESCENSOS_B_C_D_2023.md), [2024](PILOTO_DESCENSOS_B_C_D_2024.md). [Base](PILOTO_DESCENSOS_B_C_D_2025.md) |

**Trilha para fechar:** reaproveitar os lotes com aceite interno, sem nova aprovação manual por registro, sempre que vínculo edição/clube/resultado, fontes e validações permitirem. Fechar as lacunas de formato, identidades e cobertura sem promover candidatos por inferência. Os 54 campeões da Série A na publicação não incluem os 54 vices aceitos internamente. Em 1987, reconhecimento oficial e convenção IGFB continuam em camadas distintas. Cobertura documental, aceite e autorização do ranking são etapas independentes. M07 e M08 continuam abertos.

Reprodução: `python -m igfb_agent.m07_closure_matrix`.
