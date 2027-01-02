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

## Ponte reprodutível de 20 ocorrências — 02/01/2027

O [recibo de vínculos](serie-a-historical-identity-bridge-20.json) registra 7 ocorrências de ABC, 7 de Moto Club e 6 de Botafogo-SP, cruzadas com os três cadastros atuais por edição, nome literal, local/UF, âncora institucional ou precedente e hash integral de 13 originais RSSSF. Não se trata de redescobrir as fontes; o verificador reutiliza os oito lotes e as âncoras documentadas acima. Em 1999 são mantidos cidade e UF nulas e a partida literal com a Portuguesa, mais o arquivo do clube; em 2001, a partida com São Paulo. A ponte é restrita às 20 ocorrências, não um alias global ou prova de identidade jurídica em todos os contextos.

Os 1.097 registros e 517 propostas originais não mudam; 20 vínculos de identidade têm cruzamento reproduzível e 497 ainda precisam dessa etapa. A verificação rejeita colisões em todas as 1.097 chaves de edição, homônimos, originais divergentes e testemunhos ausentes. Nada é homologado como resultado pontuável. O critério de elegibilidade continua separado (incluindo o tratamento de casos especiais) e 1987/2000 ficam fora do recorte. A integração à matriz é documental, não ao cadastro ou exportação pública.

Reprodução: `python -m unittest discover -s tests -p test_serie_a_historical_identity_bridge.py -v`.

## Ampliação para 64 vínculos — 02/01/2027

O [segundo recibo](serie-a-historical-identity-bridge-64.json) mantém os 20 vínculos anteriores exatamente iguais e acrescenta 44 ocorrências: Náutico (17), Paysandu (13) e Santa Cruz (14). Os três IDs já existem no catálogo, com Recife/PE, Belém/PA e Recife/PE, respectivamente. A ponte exige a mesma cidade e UF literais do registro arquivado, o nome de jogo e a âncora institucional ou precedente documentado no lote de origem. Foi necessário tratar o campo `proposed_identity_id` dos relatórios de 1988–1990, sem modificar a fonte. Os testemunhos de jogo de Santa Cruz em 2001 e Paysandu em 2002 são conferidos literalmente. Foram rechecados 22 membros de arquivo, com 1.097 chaves anuais sem colisão. Permanecem 453 propostas por cruzar; as 517 originais são preservadas.

Não se estende esta regra a ocorrências sem cidade/UF: Santa Cruz 1977/1978/1993, Náutico 1991–1994 e Paysandu 1992–1995 ficam retidos nesta ponte para validação específica. Isso não equivale a negar sua participação; a documentação precisa ser avaliada ocorrência a ocorrência. Nenhum resultado, elegibilidade, pontuação ou ranking aprovado.

## Ampliação para 155 vínculos — 02/01/2027

O [terceiro recibo](serie-a-historical-identity-bridge-155.json) agrega 91 ocorrências. São 81 com cidade/UF literais: América-RJ (12), Nacional-AM (14), América-RN (12), Ponte Preta (11), Remo (10), Desportiva Ferroviária (11) e CSA (11). As outras 10 conservam cidade e local nulos nos campos separados, mas o elenco literal comprova o local: Náutico 1991–1994, Paysandu 1992–1994, Santa Cruz 1993 e Remo 1993–1994. O verificador exige o elenco exato por ocorrência, sem imputar atributos. Testemunhos de jogo de América-RN 1997 e Ponte Preta 2001/2002 são conferidos literalmente.

Os recibos de 20 e 64 vínculos permanecem intactos; todas as linhas anteriores são comparadas por registro. Foram rechecados 27 membros do arquivo e as 1.097 chaves anuais não colidem. Das 517 propostas originais, 362 ainda requerem cruzamento. Preservamos a Guanabara de 1971–1974, divergências de localidade do Remo 1976 e Desportiva 1993, e as ocorrências sem elenco/localização suficiente como exceções a avaliar isoladamente. Não houve homologação de resultado, aprovação de elegibilidade, pontuação ou alteração de ranking.

## Ampliação para 269 vínculos — 02/01/2027

O [quarto recibo](serie-a-historical-identity-bridge-269.json) acrescenta 114 ocorrências em 30 identidades existentes, todas com cidade e UF explícitas e correspondência nominal e âncora institucional já documentadas no overlay de origem. CRB e Sergipe (9 cada), Mixto (8), Botafogo-PB, Joinville e Vila Nova-GO (7 cada), Ferroviário-CE, Figueirense e Operário-MS (6 cada), Confiança e River-PI (5 cada), Brasil de Pelotas, Caxias, Inter de Limeira e Londrina (4 cada), Paraná, Tuna Luso e XV de Piracicaba (3 cada), Maranhão e Piauí (2 cada), Alecrim, ASA, Bangu, Itabaiana, Juventus-SP, Sampaio Corrêa, São Bento, São José-SP, Sobradinho e Volta Redonda (1 cada). Os quatro testemunhos tardios de Figueirense (2002) e Paraná (1997, 2001, 2002) são exigidos literalmente. Operário-MS permanece limitado às ocorrências pós-divisão territorial com UF MS explícita; não se projeta a divisão para trás. Sobradinho consta no acervo como Brasília-DF, conforme a ficha existente. Nenhuma nova âncora foi obtida nesta rodada; foram reutilizadas as evidências documentadas e rechecados os 27 membros originais.

Os recibos de 20, 64 e 155 são preservados e comparados por linha. Das 517 propostas originais, 248 ainda requerem cruzamento. As 1.097 chaves anuais permanecem sem duplicidade. Este recibo não homologa resultados, elegibilidade, pontos ou ranking.

## Ampliação para 305 vínculos — 02/01/2027

O [quinto recibo](serie-a-historical-identity-bridge-305.json) acrescenta 36 ocorrências: 31 com candidatos de ID diferente da ficha já existente, mas cidade/UF explícitas, nome literal e âncoras documentadas; Treze (7), Sampaio Corrêa (7), Itabaiana (4), Campinense (4), Inter de Limeira (2), Central de Caruaru (2), São José dos Campos, Colatina, Ferroviária, Operário de Ponta Grossa e União São João (1 cada). Outras cinco têm elenco literal com cidade e UF, preservando nulos dos campos de cidade e local: Paraná 1993, 1994 e 1996 e União São João 1993 e 1994. O testemunho de jogo do União São João em 1997 é conferido literalmente. Colatina 1979 utiliza a âncora de imprensa contemporânea já registrada e ficha histórica existente. Nenhuma nova fonte foi inventada nem um ID foi incorporado globalmente; as chaves de destino estão limitadas às ocorrências listadas.

Os recibos 20/64/155/269 não foram alterados; igualdade verificada por registro e 28 membros originais rechecados. Das 517 propostas originais, 212 ainda requerem cruzamento. 1.097 chaves anuais sem colisão. Nenhuma aprovação de elegibilidade, resultado, ponto ou ranking.

## Ampliação para 351 vínculos — 02/01/2027

Seis fichas previamente existentes receberam apenas a cidade e uma fonte institucional adicional: América-MG, Goiás, Avaí, Chapecoense, Atlético-GO e Criciúma. O [recibo de observação](club-city-six-source-observations-20270102.json) registra URLs, hashes observados e escopo; os documentos originais das entidades não foram incorporados ao repositório. A localização não implica equivalência jurídica histórica entre associação e SAF.

O [sexto recibo](serie-a-historical-identity-bridge-351.json) cruza 40 ocorrências com cidade/UF explícitas e seis elencos literais: Goiás (22), América-MG (11), Avaí (4), Criciúma (4), Atlético-GO (3) e Chapecoense (2). São 351 de 517 propostas, com 166 pendentes; as cinco pontes anteriores são preservadas linha por linha. Cinco testemunhos de jogo tardios são validados literalmente. Não se imputam campos ausentes nos originais, não se resolvem conflitos jurisdicionais e não se decide elegibilidade, resultado ou pontuação.

## Ampliação para 370 vínculos — 02/01/2027

O [sétimo recibo](serie-a-historical-identity-bridge-370.json) incorpora 19 ocorrências com diferenças geográficas expressamente documentadas, não novas regras gerais de equivalência. Cada combinação de ano, candidato, etiqueta, cidade, UF, local, expressão literal e âncora futebolística é validada. O registro original permanece intacto:

- América-GB, 1971–1974 (4): [Lei Complementar 20/1974, art. 8](https://www2.camara.leg.br/legin/fed/leicom/1970-1979/leicomplementar-20-1-julho-1974-372645-publicacaooriginal-1-pl.html), fusão de Guanabara e Rio de Janeiro em março de 1975; estatuto do clube já citado no overlay. UF histórica GB mantida.
- Operário de Campo Grande, 1974, 1976–1978 (4): [LC 31/1977, arts. 2–4, 6 e 20–21](https://www2.camara.leg.br/legin/fed/leicom/1970-1979/leicomplementar-31-11-outubro-1977-363968-publicacaooriginal-1-pl.html), criação e instalação de Mato Grosso do Sul em janeiro de 1979; evidências específicas do clube e da competição preservadas. UF histórica MT mantida.
- Americano, 1975–1980 e 1983 (7): [histórico publicado pela Prefeitura de Campos dos Goytacazes, seção 3 e seção 8](https://campos.rj.gov.br/app/admin/assets/noticias/docs/4ed8035d1e8757dc7a19187da3d14f70.pdf#page=15), denominação histórica Campos desde 1835; [registro municipal de 2022](https://www.campos.rj.gov.br/exibirNoticia.php?id_noticia=75053) distingue Americano Futebol Clube e Goytacaz Futebol Clube. A lei estadual 1371/1988 foi localizada em espelho, não na íntegra oficial; o histórico municipal sustenta a continuidade toponímica. Local Campos-RJ mantido.
- Gama, 1979, 1980, 2001 e 2002 (4): [Decreto DF 456/1965, art. 1](https://www.sinj.df.gov.br/sinj/Norma/550/Decreto_456_21_10_1965.html) distingue as regiões administrativas de Brasília e Gama; [Decreto 571/1967, preâmbulo e art. 2](https://sinj.df.gov.br/sinj/Norma/869/Decreto_571_19_01_1967.html) situa Gama entre os núcleos urbanos regionais de Brasília. [Ficha FFDF](https://ffdf.com.br/pt/clubes/view.php?q=324) explicita o nome do clube, endereço em Ponte Alta Norte/Gama e Brasília-DF. Não se equiparam as duas regiões administrativas; trata-se do rótulo geográfico amplo no acervo e da identidade específica sustentada pela federação. Testemunhos de partidas de 2001 e 2002 e elencos literais conferidos; 1999 continua retido.

As duas leis complementares foram observadas em 02/01/2027 (HTTP 200), hashes HTML observados respectivamente c17c6eb75c9c3f272a260f4c0b4d0d9d7315453b014ed75cefe8ebe0db9cec01 e 27edd1f51f9d351b8d93d68a04805155542e9fa4b8fb818ee554361279745580. Os demais documentos acima foram consultados via web em 02/01/2027, sem alegar hash de bytes arquivados. Os seis recibos anteriores permanecem iguais linha por linha; 370 de 517 propostas cruzadas, 147 restantes. Nenhuma alteração de ficha pública, classificação, pontuação ou elegibilidade.

## Ampliação para 382 vínculos — 02/01/2027

O [oitavo recibo](serie-a-historical-identity-bridge-382.json) acrescenta 12 vínculos:
- Associação Atlética Anapolina, 1978, 1979, 1982 e 1984, em Anápolis/GO. A [FGF histórica](https://fgf.esp.br/pt/clubes/view.php?q=226) identifica expressamente a associação inativa; a [ficha contemporânea](https://www.fgf.esp.br/pt/clubes/view.php?q=323) registra essas quatro edições em seu histórico. O destino é a ficha histórica, sem equivalência jurídica com a SAF.
- América-SP, 1978 e 1980, São José do Rio Preto/SP. [FPF, ficha do clube](https://futebolpaulista.com.br/Repositorio/Noticia/16850/16850_1.pdf#page=18), junto aos elencos e evidências de cada edição. Não funde homônimos.
- Rio Branco-ES, 1976, 1978, 1979, 1983, 1984 e 1986. A fonte histórica descreve Cariacica; o cadastro existente mantém Vitória. A [FES](https://www.futebolcapixaba.com/arquivo/estrutura-4/) documenta o mando no Engenheiro Araripe de 1974 até 1983 e o estádio Kleber Andrade inaugurado em 1983. A [ficha da Desportiva na FES](https://futebolcapixaba.com/time/a-desportiva-ferroviaria/) e a [prefeitura de Cariacica](https://cariacica.es.gov.br/noticia/ler/90952/-/popup) localizam ambos os estádios em Cariacica. A fonte contextual esclarece uma etiqueta histórica compatível com o local do mando, sem afirmar mudança de sede ou equivalência entre cidades, nem que todos os jogos ocorreram nesses estádios. Cada ocorrência exige ano, etiqueta, local, UF, nome e fonte exatos.

Fontes consultadas na web em 02/01/2027, sem alegar bytes originais arquivados das fontes complementares. Sete recibos anteriores preservados. 382 das 517 propostas, 135 restantes, sem resultado homologado, elegibilidade ou ranking.

## Ampliação para 400 vínculos e quatro fichas — 02/01/2027

O [nono recibo](serie-a-historical-identity-bridge-400.json) vincula 18 ocorrências a quatro novas fichas editoriais:
- Atlético Rio Negro Clube, Manaus/AM (1973, 1974, 1975, 1976, 1979, 1983): [Prefeitura de Manaus](https://www.manaus.am.gov.br/noticia/manaus/prefeito-tomba-predio-do-rio-negro-como-patrimonio-historico/) confirma a sede tombada e centenário em 2013. Elencos e testemunhos históricos preservados.
- Colorado Esporte Clube, Curitiba/PR (1978, 1979, 1980, 1981, 1983): [Prefeitura de Curitiba](https://www.curitiba.pr.gov.br/noticias/em-clima-de-copa-do-mundo-conheca-mais-sobre-a-origem-do-futebol-em-curitiba/83565) confirma criação em 1971 e fusão em 1989. A ficha histórica permanece distinta do Paraná Clube e dos clubes de origem.
- Uberlândia Esporte Clube, Uberlândia/MG (1978, 1979, 1984, 1985): [Prefeitura de Uberlândia](https://www.uberlandia.mg.gov.br/2022/11/01/futel-mantem-importantes-parcerias-com-o-uberlandia-esporte-clube/) confirma identidade e trajetória; o título da Taça CBF de 1984 não comprova por si só participação na primeira divisão. O vínculo é somente de identidade do registro, não elegibilidade da edição ou da fase.
- Nacional Fast Clube, Manaus/AM (1977, 1978, 1979): [FAF](https://www.fafamazonas.com.br/site/wap/clubes/nacional-fast-clube/) identifica nome, sede e distinção do Nacional.

Consulta institucional realizada em 02/01/2027; não são novos originais arquivados. As quatro fichas entram no catálogo de consulta sem escudo ou pontuação, os oito recibos anteriores permanecem iguais e os overlays históricos continuam candidatos, sem reclassificação retroativa. 400/517 vínculos, 117 restantes, 28 originais e 1.097 chaves únicas. Nenhuma aprovação de resultado esportivo, elegibilidade ou publicação do ranking.

## Ampliação para 422 vínculos e seis fichas — 02/01/2027

O [décimo recibo](serie-a-historical-identity-bridge-422.json) acrescenta 22 ocorrências:
- Brasília Esporte Clube (1978, 1979, 1981, 1983, 1985): [DODF de 31/10/1978, p. 15](https://www.sinj.df.gov.br/sinj/Diario/40a47a87-223c-3cfb-9226-87ad4a770d54/6e7b4e02.pdf#page=15) identifica sede do clube na capital; 1977 e 1984 mantidos pendentes por local incompleto.
- Uberaba Sport Club (1978, 1979, 1981, 1983): [Lei municipal 10.203](https://www.uberaba.mg.gov.br/portal/acervo/administracao/arquivos/Lei_10203.pdf#page=1) e [Diário Oficial de 22/03/2013](https://www.uberaba.mg.gov.br/portal/acervo/portavoz/arquivos/2013/1071%20-%2022-03-2013.pdf#page=58). Os dados de 1976/77 só informam MG e permanecem pendentes.
- Fluminense de Feira Futebol Clube (1976, 1977, 1979), [história federativa FBF](https://fbf.org.br/noticias/detalhe/11502), identidade e fundação em Feira de Santana em 1941.
- Goytacaz Futebol Clube (1977, 1978, 1979): [centenário municipal](https://campos.rj.gov.br/exibirNoticia.php?id_noticia=15090) e fonte da denominação histórica Campos (já consultada para o Americano); preservação literal de Campos-RJ e identidade própria.
- Comercial Futebol Clube, Ribeirão Preto (1978, 1979), [lista oficial da FPF de 2025](https://futebolpaulista.com.br/Repositorio/Noticia/29216/2949_1.pdf#page=1).
- Esporte Clube Comercial, Campo Grande (1975, 1978, 1979, 1983, 1986), [lista FFMS de 2024, item 9](https://www.futebolms.com.br/sites/default/files/arquivospdf/Lista%20de%20filiados%20Aptos%20a%20votar.pdf#page=1) e [Governo de MS](https://agenciadenoticias.ms.gov.br/entre-a-bola-e-enxada-jovens-veem-no-estadual-de-ms-a-chance-de-crescer-no-futebol/). UF histórica MT preservada nos anos de 1975 e 1978, de acordo com LC 31/1977; anotação de 1973 (MS antes da instalação) permanece retida. Erro literal Comerical de 1979 preservado no overlay, sem alterar o original. Não funde com Comercial de Ribeirão Preto.

Nove recibos anteriores idênticos, 422 de 517 propostas, 95 restantes. Seis identidades e seis fontes de consulta, sem alterar resultados, elegibilidade ou pontuação. Fontes institucionais observadas em 02/01/2027, sem alegação de arquivamento de bytes.

## Ampliação para 446 vínculos e sete fichas — 02/01/2027

O [décimo primeiro recibo](serie-a-historical-identity-bridge-446.json) acrescenta 24 ocorrências, com fonte de identidade adicional:
- Sociedade Esportiva Tiradentes, Teresina/PI (1973, 1974, 1975, 1979, 1983), história institucional PMPI e [pesquisa de campo de Pisani e Dantas, Ambivalências 2024, p. 225](https://www.inctfutebol.com.br/_files/ugd/87bf92_611712979a714f40b32c0a6e33dfc11a.pdf#page=225), que identifica sede. Não confundir com Tiradentes-DF.
- Esporte Clube Flamengo, Teresina/PI (1976, 1977, 1978, 1980, 1985), [FFP](https://www.ffp-pi.com.br/noticias/v/956) e [Centro Atlético de Memória](https://www.centroatleticanodememoria.com.br/enciclopedia/Flamengo-PI), sede e nome, confronto de 1980; preservar grafia histórica Flamengo FC de 1985. Distinto do clube do Rio de Janeiro.
- CEUB Esporte Clube, Brasília/DF (1973, 1974, 1975), [PDI do UniCEUB, p. 12](https://www.uniceub.br/arquivo/84ng_20250321104948%2Apdf?AID=5455#page=12) e memória institucional de partida com Flamengo, sem confundir entidade esportiva e instituição de ensino ou Brasília EC.
- Villa Nova Atlético Clube, Nova Lima/MG (1978, 1979, 1985), [Prefeitura de Nova Lima](https://www.novalima.mg.gov.br/inicio/noticias/villa_nova_se_tornara_bem_imaterial_de_nova_lima), nome e processo patrimonial.
- Clube Esportivo Dom Bosco, Cuiabá/MT (1977, 1978, 1979), [Prefeitura de Cuiabá](https://www.cuiaba.mt.gov.br/noticias/dom-bosco-completa-98-anos-e-emanuel-destaca-a-importancia-do-clube-para-o-futebol-de-mato-grosso) e Arquivo Público MT, relato de 1979.
- Sport Club São Paulo, Rio Grande/RS (1979, 1980, 1982), [FGF, centenário de 110 anos](https://www.fgf.com.br/noticia/sport-club-sao-paulo-completa-110-anos), cidade e nome inequívocos.
- Esporte Clube Pinheiros, Curitiba/PR (1981, 1985), reaproveita fonte municipal sobre a gênese do Paraná Clube. Ficha histórica própria, sem transferir resultados retroativamente ao clube resultante de fusão.

Dez recibos anteriores idênticos, 446/517 propostas, 71 restantes. Sete fichas e seis novas fontes de consulta, sem escudo ou pontuação. Fontes observadas em 02/01/2027, sem alegar bytes originais arquivados; nenhuma aprovação de resultado ou elegibilidade.

## Ampliação para 462 vínculos e onze fichas — 02/01/2027

O [décimo segundo recibo](serie-a-historical-identity-bridge-462.json) adiciona 16 ocorrências em onze identidades distintas, com nome e município corroborados por fonte institucional:
- Grêmio de Esportes Maringá, Maringá/PR (1978, 1979, 1982): [Federação Paranaense de Futebol](https://federacaopr.com.br/filiados/profissionais/gremio-maringa/). Ficha federativa, fundação em 1974; FPF registra título estadual de 1977. Não reúne outros clubes de Maringá.
- Esporte Clube Novo Hamburgo, Novo Hamburgo/RS (1979): [Federação Gaúcha de Futebol](https://fgf.com.br/clubes/20104). Ficha oficial: nome, cidade e fundação em 1911; homenagem institucional do RS ao centenário corrobora.
- Associação Atlética Caldense, Poços de Caldas/MG (1979): [Associação Atlética Caldense](https://caldense.com.br/institucional/estatuto-do-clube/). Art. 1º confirma nome, sede, fundação em 1925 e reconhecimento municipal em 1959.
- Itumbiara Esporte Clube, Itumbiara/GO (1979): [Federação Goiana de Futebol](https://www.fgf.esp.br/pt/clubes/view.php?q=160). Histórico federativo: nome, cidade e fundação em 1970; distinto do Clube Atlético Itumbiara.
- Goiânia Esporte Clube, Goiânia/GO (1979): [Federação Goiana de Futebol](https://www.fgf.esp.br/media/downloads/374345.pdf#page=1). Estatuto, p. 1, nome, sede, fundação em 1938; quatro participações na divisão principal. Anos sem cidade retidos.
- Associação Atlética Francana, Franca/SP (1979): [Federação Paulista de Futebol](https://futebolpaulista.com.br/Repositorio/Noticia/16582/16582_0.pdf#page=1). Tabela de 2020, grupo 09: nomes completos e cidades Franca e Jaú, respectivamente.
- Esporte Clube XV de Novembro, Jaú/SP (1979, 1982): [Federação Paulista de Futebol](https://futebolpaulista.com.br/Repositorio/Noticia/16582/16582_0.pdf#page=1). Tabela de 2020, grupo 09: nomes completos e cidades Franca e Jaú, respectivamente.
- Esporte Clube Internacional, Santa Maria/RS (1982): [Federação Gaúcha de Futebol](https://www.fgf.com.br/noticia/esporte-clube-internacional-de-santa-maria-completa-90-anos). Homenagem federativa aos 90 anos do Esporte Clube Internacional de Santa Maria; ficha FGF 20119. Distinto do Internacional de Porto Alegre.
- Galícia Esporte Clube, Salvador/BA (1981, 1983): [Federação Bahiana de Futebol](https://fbf.org.br/documentos/regulamento/202409070116reg_fem172024_060924.pdf#page=3). Art. 3º distingue Galícia Esporte Clube e Associação Desportiva Leônico, ambos Salvador; FBF documenta seus históricos.
- Associação Desportiva Leônico, Salvador/BA (1979, 1985): [Federação Bahiana de Futebol](https://fbf.org.br/documentos/regulamento/202409070116reg_fem172024_060924.pdf#page=3). Art. 3º distingue Galícia Esporte Clube e Associação Desportiva Leônico, ambos Salvador; FBF documenta seus históricos.
- Associação Cultural e Desportiva Potiguar, Mossoró/RN (1979): [Federação Norte-rio-grandense de Futebol](https://fnf.org.br/clubes/9daa17eb-7288-47cb-93da-ec0dc65024fe). Ficha federativa de Potiguar de Mossoró, fundado em 1945. Distinto de Potyguar Seridoense.

Onze recibos prévios preservados, 462/517, 55 propostas restantes. Grêmio Maringá de 1977 e Goiânia de 1975–77 retidos por local incompleto; não confundir entidade histórica com sucessão jurídica. Galícia preserva a ordem literal de nome nas fontes de 1981/83. Nenhum resultado, elegibilidade ou pontuação aceitos. Fontes consultadas em 02/01/2027, sem afirmar arquivamento dos respectivos bytes.

## Ampliação para 476 vínculos e nove fichas — 02/01/2027

O [décimo terceiro recibo](serie-a-historical-identity-bridge-476.json) adiciona 14 ocorrências em nove identidades distintas:
- Olaria Atlético Clube, Rio de Janeiro/RJ (1973, 1974): [FERJ](https://www.fferj.com.br/noticias/olaria-completa-100-anos-de-fundacao). Histórico federativo do clube carioca, fundação 1915. Ficha FERJ confirma sede; Guanabara anterior à instalação do novo RJ preservada.
- Campo Grande Atlético Clube, Rio de Janeiro/RJ (1979, 1983): [FERJ](https://fferj.com.br/clubes/campo-grande-ac). Ficha identifica endereço no bairro Campo Grande do Rio de Janeiro e fundação em 1940; registro municipal anterior identifica nome completo. Distinto de clubes de MS.
- Clube Esportivo Operário Várzea-Grandense, Várzea Grande/MT (1979, 1984, 1986): [Assembleia Legislativa de Mato Grosso](https://www.al.mt.gov.br/docs/doc_3550.pdf#page=124). Ata de 06/05/2003 conta história do clube da cidade desde 1949; Arquivo Público MT confirma participação de 1979. DO municipal de 17/11/2025 trata da memória do clube.
- Esporte Clube Noroeste, Bauru/SP (1978): [Prefeitura de Bauru](https://www2.bauru.sp.gov.br/materia.aspx?n=9368). Exposição institucional de 102 anos do Esporte Clube Noroeste de Bauru. Não decide sucessão jurídica da SAF atual.
- Auto Esporte Clube, Teresina/PI (1984): [Museu do Futebol – CRFB](https://acervo.museudofutebol.org.br/pessoas-e-instituicoes/auto-esporte-do-piaui/). História do clube fundado em 1951, campeão piauiense de 1983 e presença nacional em 1984. Livro do acervo confirma Teresina.
- Clube de Regatas Guará, Brasília/DF (1979): [Diário Oficial – SINJ DF](https://www.sinj.df.gov.br/sinj/BaixarArquivoDiario.aspx?id_file=6987a968-36e0-3be2-baf4-088dc84fe01d#page=8). Estatuto publicado em 1965: clube fundado em Brasília em 1957, sede e foro na cidade. DODF 1978 confirma incorporação de dois clubes; DODF 1979 confirma autorização de partida.
- Taguatinga Esporte Clube, Taguatinga/DF (1982): [Diário Oficial do DF](https://www.sinj.df.gov.br/sinj/Diario/e542d83a-d0b4-33d9-b253-10aa00f2915a/DODF_0103_12111976.pdf#page=13). Termo de 18/10/1976 identifica sede do clube na RA Taguatinga; preserva Brasília literal da ocorrência.
- Itabuna Esporte Clube, Itabuna/BA (1978, 1979): [Federação Bahiana de Futebol](https://www.fbf.org.br/noticias/detalhe/10236). Clube fundado em 1967 e duas participações na divisão principal; nome literal AC preservado. FBF registra Itabuna AC/Grapiúna fundado somente em 1996; fontes de 1978/79 corroboram EC.
- Corumbaense Futebol Clube, Corumbá/MS (1985): [Universidade Federal de Pelotas](https://www2.ufpel.edu.br/cic/2009/cd/pdf/CH/CH_00475.pdf#page=2). Pesquisa histórica identifica adversário Corumbaense em Corumbá em 1985. Cadastro histórico separado; documento municipal de 2026 indica fundação de OSC em 2014, sem inferir sucessão.

Doze recibos prévios preservados, 476/517, 41 propostas restantes. Olaria preserva Guanabara, Taguatinga guarda Brasília literal e Itabuna conserva AC na fonte, com fontes anteriores à fundação de Grapiúna. Corumbaense 1985 recebe ficha exclusivamente histórica. Fontes consultadas em 02/01/2027, sem afirmar arquivamento dos respectivos bytes. Nenhum resultado, elegibilidade ou pontuação aceitos.
