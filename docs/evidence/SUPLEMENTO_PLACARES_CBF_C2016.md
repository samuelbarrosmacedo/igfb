# IGFB — suplemento: 180 resultados oficiais da primeira fase da C 2016

A [ficha Macaé x Mogi Mirim, jogo 806849](https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-c/2016/macae-x-mogi-mirim/806849) identifica a competição CBF 12366. A [página do campeonato](https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-c/2016/12366) mostra a fase final como padrão e metadados da primeira fase 1086; a interface não exibiu a classificação ou seletor da fase histórica. Não chamar uma resposta HTTP 200 de tabela verificada.

As 18 respostas públicas da [API CBF, fase 1086](https://www.cbf.com.br/api/cbf/jogos/campeonato/12366/rodada/1/fase/1086) foram obtidas; 180 resultados únicos, 10 por rodada, 90 em cada grupo, 18 por clube. **180/180 confrontos mandante–visitante e placares coincidem** com as partidas RSSSF da auditoria inicial. O conjunto reduzido a IDs, grupo, data e placares tem SHA-256 `74fb9560a739e2cff6bfeeeae20fddc833a436a96f9f7cfc4f518f6d4fa3d5bb`. As URLs e hashes das 18 respostas constam do recibo; não foram retidas informações pessoais de atletas.

| Candidato | ID externo CBF | vínculo interno |
|---|---:|---|
| América-RN | 20030 | america_rn |
| River-PI | 20077 | pendente |
| Portuguesa-SP | 20009 | portuguesa |
| Guaratinguetá-SP | 21791 | pendente |

A fonte oficial de resultados permite reproduzir as campanhas esportivas, mas não constitui classificação final originalmente publicada pela organizadora. Não preencher o gate com uma reconstrução e não promover IDs externos como canônicos. A sanção administrativa relatada do Mogi Mirim (22 pontos de campo, 18 após perda, acórdão original não localizado) e a desistência de Guaratinguetá após descenso, com substituição por Ituano, permanecem separadas. Não atribuir novo descenso ao substituto.

Seis testes locais de replay e rejeição; `python docs/evidence/verificar_c2016_cbf.py <diretório-fontes>` usa recibo inicial e dados oficiais reduzidos. Nenhum aceite, ponto, ranking ou publicação alterado.
