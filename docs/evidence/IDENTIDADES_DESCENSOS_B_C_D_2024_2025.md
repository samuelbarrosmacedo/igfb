# IGFB | Identidades no piloto de rebaixamentos de 2024–2025

16 registros: 1 com ID no catálogo, 7 propostas internas, 1 colisão e 7 sem vínculo localizado no acervo pesquisado.
A fila não cria IDs públicos, não homologa rebaixamentos nem altera pontuação.
As sete lacunas de cadastro agora têm ficha direta na CBF. Chave de fonte não é ID canônico do IGFB.
A equivalência documental das duas chaves maranhenses não altera os registros históricos nem o catálogo.

| Ano | Clube | Situação | Chaves existentes | Ficha CBF | Evidência | Observação |
| --- | --- | --- | --- | --- | --- | --- |
| 2024 | Ponte Preta-SP | proposta interna | `ponte_preta` | — | [Fonte 1](https://www.rsssfbrasil.com/tablesae/br1976.htm) | — |
| 2024 | Ituano-SP | sem vínculo localizado | — | 20281 | [Fonte 1](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-c/2025/20281) | — |
| 2024 | Brusque-SC | sem vínculo localizado | — | 63843 | [Fonte 1](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-c/2025/63843) | — |
| 2024 | Guarani-SP | ID no catálogo | `guarani` | — | [Fonte 1](https://www.rsssfbrasil.com/tablesae/br1973.htm) | — |
| 2024 | Sampaio Corrêa-MA | colisão interna | `sampaio_correa`, `sampaio_correa_ma` | 20056 | [Fonte 1](https://www.rsssfbrasil.com/tablesae/br1977.htm), [Fonte 2](https://www.sampaiocorreafc.com.br/transparencia/), [Fonte 3](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-d/2025/20056), [Fonte 4](https://servicos.fferj.com.br/ClubesLigas/ViewTeam?alias=171), [Fonte 5](https://www.sampaiocorreafc.com.br/wp-content/uploads/2022/06/Estatuto-Social-SAF-SAMPAIO-CORREA.pdf#page=1) | As duas chaves apontam para o clube de São Luís-MA. Preservar os IDs antigos: a equivalência é documental, não uma fusão; o clube de Saquarema-RJ é outro. A SAF tem pessoa jurídica distinta. |
| 2024 | Aparecidense-GO | sem vínculo localizado | — | 21889 | [Fonte 1](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-d/2025/21889) | — |
| 2024 | Ferroviário-CE | proposta interna | `historical:ferroviario_ce` | — | [Fonte 1](https://sapl.fortaleza.ce.leg.br/media/sapl/public/materialegislativa/2025/108180/pl06412025.pdf#page=3) | — |
| 2024 | São José-RS | sem vínculo localizado | — | 20319 | [Fonte 1](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-d/2025/20319), [Fonte 2](https://museudeesportes.sjc.sp.gov.br/conteudo/informacoes/instituicoes/sao-jose-ec/) | Porto Alegre-RS; não vincular ao São José dos Campos-SP |
| 2025 | Ferroviária-SP | proposta interna | `historical:ferroviaria_araraquara` | — | [Fonte 1](https://ferroviariasaf.com/sobre-a-ferroviaria/) | — |
| 2025 | Amazonas SAF-AM | sem vínculo localizado | — | 64052 | [Fonte 1](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-c/2026/64052) | — |
| 2025 | Volta Redonda-RJ | proposta interna | `volta_redonda` | — | [Fonte 1](https://www.rsssfbrasil.com/tablesae/br1976.htm) | — |
| 2025 | Paysandu-PA | proposta interna | `paysandu` | — | [Fonte 1](https://www.paysandu.com.br/clube/historia) | — |
| 2025 | CSA-AL | proposta interna | `csa` | — | [Fonte 1](https://www.futeboldealagoas.net/novo/clube/csa) | — |
| 2025 | ABC-RN | proposta interna | `abc_rn` | — | [Fonte 1](https://novo.abcfc.com.br/historia) | — |
| 2025 | Retrô-PE | sem vínculo localizado | — | 55531 | [Fonte 1](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-d/2026/55531) | — |
| 2025 | Tombense-MG | sem vínculo localizado | — | 34027 | [Fonte 1](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-d/2026/34027) | — |

Reprodução: `python -m igfb_agent.lower_division_identity_queue`.
