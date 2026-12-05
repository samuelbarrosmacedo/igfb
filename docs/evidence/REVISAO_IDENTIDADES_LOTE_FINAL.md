# Último lote de identidades candidatas da Série A (2003–2025)

O cruzamento documental passou de **451 para 470 de 470 linhas candidatas**. São 374 vínculos a IDs existentes e 96 vínculos à camada de propostas, distribuídos por 20 IDs propostos. Nenhuma participação foi homologada.

| ID proposto | Linhas adicionadas | Evidência primária de identidade |
| --- | ---: | --- |
| `america_mg` | 6 | [América-MG](https://americafc.com.br/o-clube) |
| `paysandu` | 3 | [Paysandu](https://www.paysandu.com.br/clube/historia) |
| `santa_cruz` | 2 | [Santa Cruz](https://www.santacruzpe.com.br/o-santa/historia) |
| `gremio_barueri` | 2 | [Grêmio Barueri](https://futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=15175) |
| `america_rn` | 1 | [América-RN](https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-a/2007/america-x-fluminense/755261?view=escalacao) |
| `brasiliense` | 1 | [Brasiliense](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-d/2026/62652) |
| `csa` | 1 | [CSA](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-a/2019/20045) |
| `ipatinga` | 1 | [Ipatinga](https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-a/2008/ipatinga-x-fluminense/755763) |
| `joinville` | 1 | [Joinville](https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-a/2015/joinville-x-corinthians/804064?view=escalacao) |
| `santo_andre` | 1 | [Santo André](https://www.futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=15250) |

## Homônimos e mudança temporária de nome

- **América (2011, 19º; 2016, 20º)**: cada ocorrência do RSSSF exige fonte, ano, posição e grafia exatos. A [CBF documenta a volta do América-MG à elite em 2016 após 2011](https://www.cbf.com.br/futebol-brasileiro/noticias/campeonato-brasileiro/a/campeoes-e-rebaixados-do-brasileiro-em-2015), e as fichas [de 2011](https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-a/2011/america-x-coritiba/756838) e [de 2016](https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-a/2016/america-x-flamengo/808019?view=escalacao) apontam para o mesmo ID CBF 20047. A grafia CBF “America”, 8º em 2021, também exige ocorrência exata. Apenas “América/MG” tem alias literal reutilizável.
- **América-RN (2007, 20º)**: clube distinto de Natal, conforme [ficha de 2007 da CBF](https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-a/2007/america-x-fluminense/755261?view=escalacao). Nunca usa o ID de Minas.
- **Barueri (2009, 11º) e Grêmio Prudente (2010, 20º)**: ambos são a linhagem esportiva do Grêmio Barueri; a [FPF confirma a estreia na Série A em 2009](https://www.futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=32243) e [a mudança temporária de sede e nome](https://futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=15175). A [ficha CBF de 2010](https://www.cbf.com.br/futebol-brasileiro/jogos/undefined/gremio-barueri-futebol-ltda-x-sao-paulo/756620?view=documentos) registra o Grêmio Barueri Futebol Ltda. no Prudentão. O [Grêmio Desportivo Prudente atual](https://www.gdprudente.com.br/historia/) declara origem jurídica no Oeste Paulista, outra entidade; também não é o Grêmio/RS. Não há alias global para “Barueri” ou “Grêmio Prudente”.

O relatório `python -m igfb_agent.serie_a_identity_review` preserva a grafia de fonte. O teste de integração exige exportação pública idêntica antes/depois do relatório, 54 aceites existentes, ranking vazio e bloqueado, e nenhum ID proposto na saída pública. Sem mudanças em 1987, escudos, arquivo original ou dossiê de 2013.
