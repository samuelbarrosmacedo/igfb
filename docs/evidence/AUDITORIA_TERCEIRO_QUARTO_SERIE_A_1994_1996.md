# IGFB | Colocações históricas da Série A: 1994 a 1996

O original arquivado e fontes contemporâneas ou dos clubes confirmam quem chegou às semifinais. A ordem final da RSSSF fica registrada como informação do arquivo. Não é usada como classificação homologada sem uma fonte própria da regra do organizador.

| Edição | Eliminados nas semifinais | Ordem na tabela retrospectiva da RSSSF, sem aceite |
| --- | --- | --- |
| 1994 | Guarani e Atlético-MG | 3º Guarani, 4º Atlético-MG |
| 1995 | Cruzeiro e Fluminense | 3º Cruzeiro, 4º Fluminense |
| 1996 | Atlético-MG e Goiás | 3º Atlético-MG, 4º Goiás |

- **1994:** [arquivo do Palmeiras](https://www.palmeiras.com.br/lightbox_galeria/campeonato-brasileiro-1994/), [primeira semifinal do Palmeiras com o Guarani na Folha](https://www1.folha.uol.com.br/fsp/1994/12/09/esporte/27.html) e [confronto do Corinthians com o Atlético-MG](https://www1.folha.uol.com.br/fsp/1994/12/05/esporte/2.html).
- **1995:** [memória da semifinal no Santos](https://www.santosfc.com.br/memoria-especial-20-anos-do-historico-santos-fc-5-x-2-fluminense/) e [classificação do Botafogo contra o Cruzeiro na Folha](https://www1.folha.uol.com.br/fsp/1995/12/11/esporte/8.html). O original brasileiro traz uma inconsistência na soma de vitórias, empates e derrotas na linha do Cruzeiro. Este lote não importa os totais dessa linha nem corrige o original por inferência.
- **1996:** [quatro semifinalistas descritos na Folha](https://www1.folha.uol.com.br/fsp/1996/12/03/esporte/10.html) e [campanha no arquivo do Grêmio](https://www.gremio.net/noticias/detalhes/22058/gremio-comemora-22-anos-da-conquista-do-bicampeonato-brasileiro). O Cruzeiro aparece com mais pontos que os dois semifinalistas eliminados na própria tabela retrospectiva; não reordenar a edição por pontos corridos.

Os originais permanecem no ZIP versionado. O verificador exige os hashes e a posição das linhas no bloco histórico correto. Não muda os 46 terceiros e quartos lugares de 2003 a 2025 nem produz elegibilidade ou pontos.

## Corroboração das colocações de 1996 — revisão de 31/12/2026

O par de semifinalistas eliminado agora conta com confirmação **expressa das duas posições**, não apenas por eliminação ou comparação de pontos. A ordem de arquivo é Atlético-MG (3º), Goiás (4º), ID `atletico_mg` e `goias`.

| Evidência independente | O que sustenta | Limite |
| --- | --- | --- |
| [Centro Atleticano de Memória, Campeonato Brasileiro 1996](https://centroatleticanodememoria.com.br/enciclopedia/Campeonato_Brasileiro_1996) | Tabela final, linhas 3 e 4: Atlético (43 pontos) e Goiás (41). Cruzeiro figura em 5º com 47, confirmando que reordenar por pontos globais seria incorreto. | Arquivo institucional de clube, não fonte normativa da CBF. |
| [Goiás EC, Veja por que o número seis é especial na história esmeraldina](https://antigo.goiasec.com.br/acervo/veja-por-que-o-numero-seis-e-especial-na-historia-esmeraldina/), seção “6oiás no Brasileiro” | A memória oficial do próprio Goiás afirma a quarta colocação em 1996. | Corrobora a posição, não demonstra a regra do organizador. |
| [Diário da Manhã, 10/01/1997, Goiás distante da Conmebol](https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1997/01/DIARIO_DA_MANHA_1997_01_10.pdf#page=11) | O relato contemporâneo sobre a distribuição de vagas identifica o Atlético-MG como terceiro do Brasileiro de 1996. | A discussão de vagas era preliminar; não usar como prova de regra de ordenação. |
| [Diário da Manhã, 29/07/1997](https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1997/07/DIARIO_DA_MANHA_1997_07_29.pdf#page=14), quadro sobre 1996 e 1997 | Descreve expressamente a quarta colocação do Goiás no Brasileiro anterior. | Mesmo periódico da linha anterior; não contar como outra fonte independente para a mesma afirmação. |

O arquivo RSSSF original de 1996 permanece com SHA-256 `49c7c804f998efcc6cc533edd2c781e4f75093199eaf5a7ca950a4ed38b968a5`. O verificador existente confirma os confrontos Portuguesa–Atlético-MG e Goiás–Grêmio dentro do bloco semifinal e a ordem de arquivo posterior às finais. Reprodução: `python -m unittest discover -s tests -p 'test_serie_a_historical_placement_1994_1996.py'` (1 teste aprovado em 31/12/2026).

Estado: 2 posições corroboradas institucionalmente e em imprensa contemporânea, **não homologadas**. Ainda falta a fonte própria da regra ou classificação final emitida pelo organizador; a exigência específica deste dossiê continua intacta. Nenhum dado de resultado aceito, peso, elegibilidade, exportação ou ranking alterado. Não extrapolar a regra para outras temporadas.
