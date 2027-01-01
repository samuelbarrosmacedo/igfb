# IGFB — suplemento: 380 placares oficiais da Série B 2016

A [ficha de Vila Nova x Bragantino, jogo 806424](https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-b/2016/vila-nova-x-red-bull-bragantino/806424) identificou a competição CBF 12365. A [página de tabela](https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-b/2016/12365) retornou os metadados da fase 1085, 38 rodadas, mas não a classificação original completa. Foram consultadas as [38 rodadas da API pública](https://www.cbf.com.br/api/cbf/jogos/campeonato/12365/rodada/1/fase/1085), com URL, hash e IDs em recibo.

380 resultados únicos, 380 confrontos mandante–visitante (cada par de clubes em ida e volta), dez por rodada, 20 clubes, 38 jogos por clube. O cálculo por pontos, vitórias, saldo e gols pró (REC art. 9) reproduz todas as 20 posições e sete campos do RSSSF. Nenhum empate exige critério adicional.

O conflito documentado na auditoria 2016 tem resolução factual pelos placares: Bragantino (CBF 20007, 38 registros) marcou 30 e sofreu **54**, com saldo -24: 8 vitórias, 8 empates, 22 derrotas, 32 pontos e 19º. A FGF informa 52 sofridos e saldo -22; os originais continuam intactos. O total calculado para o campeonato é 894 gols, enquanto a FGF informa 895. Não suprimir as diferenças nem atribuir sua causa por inferência. O descenso é o mesmo nas fontes.

A API atual rotula o clube ID 21853 como Osasco Sporting; na tabela FGF, RSSSF e Anexo A do REC de 2016, a forma da edição é Oeste. O recibo usa o rótulo histórico descrito pelas fontes, não promove a identificação como fusão cadastral, e esse clube não integra o lote de descensos.

Hash do conjunto esportivo normalizado: `ef05ae51e8bc8dcef9d825ba88c5e3b3fbfeb3132b99bb9160964a60e19a571f`. Os corpos da API foram processados em memória, sem conservar informações pessoais de atletas; o recibo inclui somente os IDs de partidas, datas, clubes, placares, hashes das respostas e números agregados.

Reprodução: `python docs/evidence/verificar_b2016_cbf.py <diretório-fontes>`; oito testes locais de consistência e rejeição. Classificação oficial originalmente publicada ainda não encontrada. O precedente de 2018 distingue reconstrução de placares oficiais da tabela original; não preencher o gate com o tipo de evidência errado. Nenhum aceite novo, alteração de pesos, dados ativos ou ranking.
