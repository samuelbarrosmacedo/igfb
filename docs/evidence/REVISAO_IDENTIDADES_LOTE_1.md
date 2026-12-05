# Primeiro lote de clubes candidatos

A revisão de 470 linhas encontrou 374 vínculos a IDs existentes. Este lote acrescenta **50 vínculos candidatos**, com **424/470 mapeadas** e **46 sem ID**. O arquivo público de clubes e o conjunto de participações homologadas não são alterados.

| ID exclusivamente candidato | Linhas | Evidência primária |
| --- | ---: | --- |
| goias | 15 | [CBF: Goiás, GO](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-b/2026/20028) |
| figueirense | 11 | [Clube: história de 2004](https://figueirense.com.br/dorival-junior-do-figueirense-a-selecao/) e [CBF: Figueirense, SC](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-c/2026/59879) |
| ponte_preta | 9 | [CBF: Associação Atlética Ponte Preta, Campinas](https://www.cbf.com.br/futebol-brasileiro/noticias/campeonato-brasileiro/sub-17/ponte-preta-completa-125-anos) |
| atletico_go | 8 | [Atlético Clube Goianiense](https://www.atleticogoianiense.com.br/o-clube/historia.html) e [CBF: 9º lugar em 2021](https://www.cbf.com.br/futebol-brasileiro/noticias/competicoes-campeonato-brasileiro-serie-a/competicoes-campeonato-brasileiro-serie-a-jogos/2021-42-1-380) |
| chapecoense | 7 | [CBF: história da Chapecoense](https://www.cbf.com.br/futebol-brasileiro/noticias/competicoes-campeonato-brasileiro-serie-b/a/chapecoense-celebra-52-anos-de-historia) |

Os registros de proposta reaproveitam o formato do catálogo e não incluem escudos.
A grafia sem UF “Atlético” em 2021 exige fonte CBF, posição 9 e edição exata;
“Atlético” em 2019 continua associada ao Atlético-MG somente naquela linha.
“America” 2021 permanece identificado em documentação, mas sem ID.
Os IDs deste lote são separados do catálogo público e nunca pontuam.

`python -m igfb_agent.serie_a_identity_review` gera a camada de revisão e referências.
O teste de integração compara a exportação pública antes/depois de gerar a camada,
verifica os 54 aceites históricos, lista de ranking vazia, autorização falsa e ausência
dos cinco IDs propostos no observatório público.
