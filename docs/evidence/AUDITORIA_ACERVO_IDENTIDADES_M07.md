# Série A: auditoria inicial do acervo de identidades (M07)

Base examinada: [`b454f071bf3d`](https://github.com/samuelbarrosmacedo/igfb/commit/b454f071bf3defdf992b7b5ecfc4e32958af8b57). Esta verificação trata de chaves e procedência. **Não homologa participação, não altera o cadastro público e não muda pontuação ou ranking.** As edições de 1987 e 2000 permanecem em revisões separadas.

## O que foi conferido

| Verificação | Resultado |
| --- | ---: |
| Ocorrências nos oito lotes de identidade | 1.097 |
| Vínculos existentes | 580 |
| Propostas com ID de evidência e hash compatíveis com os bytes do acervo | 517 |
| Membros distintos do acervo rechecados por SHA-256 | 30 |
| Propostas com âncora de identidade diretamente no registro | 498 |
| Propostas cuja âncora vem de precedentes versionados | 19 |
| Chaves duplicadas por edição após retirar apenas o prefixo `historical:` | 0 |

A conferência relaciona os relatórios dos oito lotes usados em `m07_documentary_summary.py` ao inventário em `config/evidence_inventory.json`. A chave de comparação é a edição e o identificador, retirando apenas `historical:`, sem reescrever os dados. Para cada proposta, o ID de evidência resolve para uma entrada do inventário com edição, ano e hash compatíveis com os bytes do membro arquivado. Para precedentes, a checagem é repetida com a edição do próprio precedente. Um hash confirma quais bytes foram usados; não confirma, sozinho, a interpretação esportiva ou a validade atual de cada URL.

Há 31 propostas com um identificador literal que hoje existe no catálogo público; o número sobe para 76 se o prefixo for retirado apenas para comparação. Essa coincidência é uma fila de verificação, não autorização de vínculo: os recortes de catálogo usados pelos lotes não são todos da mesma data. São 163 identificadores literais de proposta, ou 109 grafias distintas após retirar somente o prefixo. Não é contagem de clubes distintos.

## Três casos de variantes para conferir no cadastro

| Identificadores originais | Evidência de continuidade esportiva no recorte | Ocorrências de proposta |
| --- | --- | ---: |
| `abc_rn`, `historical:abc` | O [estatuto do ABC](https://abcfc.com.br/clube/estatuto) registra Natal-RN; a [história do clube](https://www.abcfc.com.br/historia) registra o Brasileiro de 1972. Os sete registros exibem Natal-RN, seja em um campo ou em dois. Não há duas chaves no mesmo ano. | 7 |
| `moto_club_ma`, `moto_club` e variantes com prefixo | A [CBF identifica o Moto Club de São Luís](https://www.cbf.com.br/futebol-brasileiro/noticias/detalhes/competicoes-campeonato-brasileiro-serie-d/moto-club-celebra-87-anos-de-historia). Os sete registros preservam São Luís-MA, com grafias históricas do nome. Não há duas chaves no mesmo ano. | 7 |
| `botafogo_sp`, `historical:botafogo_ribeirao` e variantes com prefixo | A [CBF identifica o Botafogo-SP](https://www.cbf.com.br/futebol-brasileiro/noticias/detalhes/competicoes-campeonato-brasileiro-serie-b/botafogo-sp-completa-106-anos-de-historia). Ribeirão Preto está nos registros de 1976–1978, 1983 e 2001. Em 1999, preserva-se cidade/UF nulas no acervo; a revisão da edição usa partida e [arquivo do próprio Botafogo](https://botafogofutebolsa.com.br/ratinho/). | 6 |

Estas 20 ocorrências ficam na fila de cruzamento de identidade; o dossiê não altera IDs, procedência, atributos históricos ou elegibilidade. **Próximo passo:** testar o cruzamento dos aliases contra todos os vínculos da edição, homologar separadamente a participação elegível conforme seu regulamento e não converter rótulos sem contexto em clubes pontuáveis.
