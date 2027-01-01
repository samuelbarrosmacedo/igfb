# Série B → C e Série C → D, 2015

Dois lotes completos de quatro clubes, com validação documental interna. O
[suplemento de classificações originárias](SUPLEMENTO_CLASSIFICACOES_CBF_2015_2017.md)
resolveu a lacuna de fonte oficial; os recibos candidatos anteriores são
mantidos como histórico, não reescritos.

| Série B, posição | Clube | Pontos | ID interno |
| --- | --- | ---: | --- |
| 17 | Macaé-RJ | 43 | macae_efc |
| 18 | ABC-RN | 32 | abc_rn |
| 19 | Boa Esporte-MG | 31 | boa_esporte |
| 20 | Mogi Mirim-SP | 23 | mogi_mirim |

| Série C, grupo e posição | Clube | Pontos | ID interno |
| --- | --- | ---: | --- |
| A9 | Águia de Marabá-PA | 15 | aguia_de_maraba |
| A10 | Icasa-CE | 7 | icasa |
| B9 | Madureira-RJ | 13 | madureira |
| B10 | Caxias-RS | 8 | caxias |

O REC B2015, art. 10, e o REC C2015, art. 16, determinam os descensos.
A informação oficial da CBF de 22/12/2015, a classificação originária
arquivada e os sete campos da tabela independente RSSSF coincidem nos oito
clubes; as inscrições nominais nos anexos C/D 2016 e a participação nas
tabelas oficiais de destino foram comprovadas. Não se trata de aceitar uma
classificação reconstruída, nem de contar duas páginas da CBF como fontes
independentes. Na C, aplica-se o corte de cada grupo, e não a tabela geral.

Cinco novas fichas editoriais (quatro IDs propostos e a chave histórica
`caxias` reaproveitada) têm fonte de federação e UF/cidade confirmadas
no [recibo federativo](descensos-2015-identidades-federacoes.json).
Na segunda verificação, Macaé, Mogi e Icasa mantiveram os hashes originais;
Águia (SHA-256 877bb1ea0de1e26cdc0fd0d81805ba23b871a8abbb737a35825f1c0c4ab8f7ec)
e Caxias (SHA-256 52af436204f56a2c4232d25460c9dcd4ef48726a357692b36e1316e683b083b1)
mudaram bytes da página dinâmica, mas preservaram as âncoras de nome e local.
Isso não cria aliases globais, não funde precedentes e não presume escudos,
outros resultados ou elegibilidade.

Acervo permitido: [Série B RSSSF Brazil](rsssf-serie-b-2015-original.bin) e
[Série C RSSSF Brazil](rsssf-serie-c-2015-original.bin), © RSSSF e RSSSF
Brazil 2015; ambos contêm permissão expressa de cópia com atribuição ao autor
RSSSF Brazil. Os originais CBF são referenciados pelos links e hashes no
recibo, não republicados.

Reprodução: `python -m igfb_agent.m07_accepted_results_audit`. A trilha usa
decisões de aceite documental datadas, arquivos RSSSF íntegros, recibos
versionados e as oito identidades. Sem novos resultados públicos,
sem alteração de pesos, sem cálculo ou publicação do ranking.
