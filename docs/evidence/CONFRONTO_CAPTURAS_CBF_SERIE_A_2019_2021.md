# Série A: confronto das transcrições de 2019 e 2021 com a CBF

Em 12/12/2026 UTC, as versões atuais das páginas da CBF foram confrontadas com as transcrições versionadas. Em cada edição conferimos posição, grafia do clube, pontos, jogos, vitórias, empates, derrotas, gols pró e gols contra. A auditoria não abrange outras colunas nem atribui a captura à época do campeonato.

| Edição | Linhas coincidentes | SHA-256 da captura consultada | SHA-256 dos campos normalizados |
| --- | --- | --- | --- |
| [2019](https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2019) | 20 de 20 | `dfc673c6cc6ec9473d073b2d9e769e9ff01eedba07ef9a723c700e702ea1787f` | `fc78992d059bedab3082e5c1e59dbf2d12ca52189ebd50de4dbefebf864374e2` |
| [2021](https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2021) | 20 de 20 | `73247f037ade6ad709e5b6f799465743df509ea8c355c8110d87f9e6eff5f98c` | `dfaaaa874c2dcacf909342a5ed671ee5238dd72ec5b8cee294e7fd4ef00326dd` |

Para repetir sobre uma captura local autorizada: `python -m igfb_agent.cbf_final_table_audit 2019 caminho/2019.html`. O HTML integral não é redistribuído. Novos bytes da página podem diferir sem mudanças na tabela: o segundo SHA-256 identifica apenas os nove campos factuais enumerados acima, na sequência da página. Um novo resultado diferente falha com indicação da posição e dos campos.

Isso é corroboração documental reproduzível, não homologação de 40 linhas, substituição dos originais RSSSF, alteração do registro de resultados ou liberação do ranking.
