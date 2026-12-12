# IGFB | Identidades no piloto de rebaixamentos de 2024–2025

16 registros: 3 com ID anterior no catálogo, 2 propostas internas, 1 colisão e 10 novas fichas de consulta.
O catálogo de consulta não homologa rebaixamentos nem altera pontuação.
As fichas novas citam a CBF. A chave de fonte não foi reutilizada como ID do IGFB.
A equivalência documental das duas chaves maranhenses não altera os registros históricos nem o catálogo.

| Ano | Clube | Situação | Chaves existentes | Ficha CBF | Evidência | Observação |
| --- | --- | --- | --- | --- | --- | --- |
| 2024 | Ponte Preta-SP | ID no catálogo | `ponte_preta` | — | [Fonte 1](https://www.rsssfbrasil.com/tablesae/br1976.htm) | — |
| 2024 | Ituano-SP | ficha editorial nova | `ituano` | 20281 | [Fonte 1](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-c/2025/20281) | — |
| 2024 | Brusque-SC | ficha editorial nova | `brusque` | 63843 | [Fonte 1](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-c/2025/63843) | — |
| 2024 | Guarani-SP | ID no catálogo | `guarani` | — | [Fonte 1](https://www.rsssfbrasil.com/tablesae/br1973.htm) | — |
| 2024 | Sampaio Corrêa-MA | colisão interna | `sampaio_correa`, `sampaio_correa_ma` | 20056 | [Fonte 1](https://www.rsssfbrasil.com/tablesae/br1976.htm), [Fonte 2](https://www.sampaiocorreafc.com.br/transparencia/), [Fonte 3](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-d/2025/20056), [Fonte 4](https://servicos.fferj.com.br/ClubesLigas/ViewTeam?alias=171), [Fonte 5](https://www.sampaiocorreafc.com.br/wp-content/uploads/2022/06/Estatuto-Social-SAF-SAMPAIO-CORREA.pdf#page=1) | As duas chaves apontam para o clube de São Luís-MA. Preservar os IDs antigos: a equivalência é documental, não uma fusão; o clube de Saquarema-RJ é outro. A SAF tem pessoa jurídica distinta. |
| 2024 | Aparecidense-GO | ficha editorial nova | `aparecidense` | 21889 | [Fonte 1](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-d/2025/21889) | — |
| 2024 | Ferroviário-CE | proposta interna | `historical:ferroviario_ce` | — | [Fonte 1](https://sapl.fortaleza.ce.leg.br/media/sapl/public/materialegislativa/2025/108180/pl06412025.pdf#page=3) | — |
| 2024 | São José-RS | ficha editorial nova | `sao_jose_rs` | 20319 | [Fonte 1](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-d/2025/20319), [Fonte 2](https://museudeesportes.sjc.sp.gov.br/conteudo/informacoes/instituicoes/sao-jose-ec/) | Porto Alegre-RS; não vincular ao São José dos Campos-SP |
| 2025 | Ferroviária-SP | ficha editorial nova | `historical:ferroviaria_araraquara` | 20038 | [Fonte 1](https://ferroviariasaf.com/sobre-a-ferroviaria/), [Fonte 2](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-c/2026/20038) | Araraquara-SP; ficha moderna separada da chave histórica e de Ferroviário-CE e Operário Ferroviário-PR. |
| 2025 | Amazonas SAF-AM | ficha editorial nova | `amazonas_saf` | 64052 | [Fonte 1](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-c/2026/64052) | — |
| 2025 | Volta Redonda-RJ | ficha editorial nova | `volta_redonda` | 20065 | [Fonte 1](https://www.rsssfbrasil.com/tablesae/br1976.htm), [Fonte 2](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-c/2026/20065) | Voltaço na CBF; ficha moderna não promove vínculos de edições históricas. |
| 2025 | Paysandu-PA | proposta interna | `paysandu` | — | [Fonte 1](https://www.paysandu.com.br/clube/historia) | Ficha de consulta publicada à parte; vínculo esportivo permanece candidato. |
| 2025 | CSA-AL | ID no catálogo | `csa` | — | [Fonte 1](https://www.futeboldealagoas.net/novo/clube/csa) | — |
| 2025 | ABC-RN | ficha editorial nova | `abc_rn` | 20042 | [Fonte 1](https://novo.abcfc.com.br/historia), [Fonte 2](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-d/2026/20042) | Ficha de consulta publicada à parte; vínculo esportivo permanece candidato. |
| 2025 | Retrô-PE | ficha editorial nova | `retro_pe` | 55531 | [Fonte 1](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-d/2026/55531) | — |
| 2025 | Tombense-MG | ficha editorial nova | `tombense` | 34027 | [Fonte 1](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-d/2026/34027) | — |

Reprodução: `python -m igfb_agent.lower_division_identity_queue`.
