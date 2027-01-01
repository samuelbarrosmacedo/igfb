# Aceite documental interno — Série B 2013/2014 e Série C 2014

Escopo: **12 resultados**, três lotes de quatro, sem pontuação ou autorização de publicação do ranking. As fontes organizadoras originais são capturas da CBF (não tabelas reconstruídas). Os sete campos de campanha são pontos, jogos, vitórias, empates, derrotas, gols pró e contra.

| Origem | Posição | Clube | Pontos | Destino confirmado |
|---|---:|---|---:|---|
| B 2013 | 17 | Guaratinguetá-SP | 41 | C 2014, 18 jogos |
| B 2013 | 18 | Paysandu-PA | 40 | C 2014, 18 jogos |
| B 2013 | 19 | São Caetano-SP | 36 | C 2014, 18 jogos |
| B 2013 | 20 | ASA-AL | 35 | C 2014, 18 jogos |
| B 2014 | 17 | América-RN | 43 | C 2015, 18 jogos |
| B 2014 | 18 | Icasa-CE | 43 | C 2015, 18 jogos |
| B 2014 | 19 | Vila Nova-GO | 32 | C 2015, 18 jogos |
| B 2014 | 20 | Portuguesa-SP | 25 | C 2015, 18 jogos |
| C 2014 | A9 | Treze-PB | 19 | D 2015, 8 jogos |
| C 2014 | A10 | CRAC-GO | 10 | D 2015, 8 jogos |
| C 2014 | B9 | São Caetano-SP | 21 | D 2015, 8 jogos |
| C 2014 | B10 | Duque de Caxias-RJ | 7 | D 2015, 8 jogos |

## Originais CBF e regulamentos
- [B 2013, captura 10/08/2014](https://web.archive.org/web/20140810061948id_/http://www.cbf.com.br:80/competicoes/brasileiro-serie-b/classificacao/2013); [REC, art. 10, PDF p. 4](https://conteudo.cbf.com.br/cdn/201308/1871864512.pdf).
- [B 2014, captura 29/12/2014](https://web.archive.org/web/20141229132221id_/http://www.cbf.com.br:80/competicoes/brasileiro-serie-b/classificacao/2014); [REC, art. 10, PDF p. 4](https://conteudo.cbf.com.br/cdn/201403/1538829508.pdf).
- [C 2014, primeira fase, captura 22/08/2015](https://web.archive.org/web/20150822040108id_/http://www.cbf.com.br:80/competicoes/brasileiro-serie-c/classificacao/2014?fase=975); [REC revisado, art. 15, PDF p. 5](https://conteudo.cbf.com.br/cdn/201407/20140723114502_0.pdf).
- C 2015: captura originária já auditada no [recibo 2015–2017](classificacoes-cbf-2015-2017-recibo.json). D 2015: [tabela de jogos da CBF, captura 13/11/2015](https://web.archive.org/web/20151113083849id_/http://www.cbf.com.br:80/competicoes/brasileiro-serie-d/tabela/2015). A fase tem cinco clubes por grupo, dez rodadas e duas folgas por clube; os oito jogos de cada descendente têm quatro oponentes distintos. Não se infere descenso a partir da participação isolada.

## Fontes independentes e divergências resolvidas
- B 2013: [RSSSF Brazil](https://rsssfbrasil.com/tablesae/br2013l2.htm), arquivo integral preservado com atribuição, conforme permissão expressa no documento.
- B 2014: [UOL](https://www.uol.com.br/esporte/futebol/campeonatos/serie-b/2014/jogos/) e [Bola na Área](https://www.bolanaarea.com/serie_b_2014.htm), quatro linhas e sete campos coincidem com a tabela originária. O arquivo `serie-b-2014-fatos-confrontados.bin` é **recibo normalizado de fatos e hashes**, não cópia da página de terceiros. UOL ainda traz nota da exclusão provisória do Icasa; [GE de 18/12/2014](https://ge.globo.com/futebol/brasileirao-serie-b/noticia/2014/12/stjd-absolve-icasa-e-tabela-da-serie-b-do-brasileirao-nao-sera-modificada.html) e [Diário do Nordeste](https://diariodonordeste.verdesmares.com.br/jogada/icasa-e-absolvido-pelo-stjd-em-caso-de-exclusao-da-serie-b-1.1177888) documentam a prescrição no Pleno, sem perda de pontos. A captura CBF é posterior à decisão, e a participação em C 2015 confirma o descenso por classificação, não exclusão. Empate América-RN/Icasa decidido por vitórias (12 e 11). A sanção de seis pontos de América-MG não altera o corte.
- C 2014: [RSSSF Brazil](https://rsssfbrasil.com/tablesae/br2014l3.htm), com autorização de cópia e atribuição conservadas no arquivo. CRAC tem 13 pontos no campo, 10 na tabela CBF, por sanção de três pontos registrada no processo 055/14. A [FGF contemporânea](https://www.fgf.esp.br/pt/noticias/view.php?q=16238) confirma a sanção e sua manutenção no Pleno de 17/07/2014. Demais campos e colocação coincidem; não se altera o original RSSSF.

## Identidades
Dez resultados referem-se a chaves existentes. CRAC é o histórico Clube Recreativo e Atlético Catalano, Catalão-GO, conforme [FGF prévia de 2012](https://www.fgf.esp.br/pt/noticias/view.php?q=12739). Não inferir equivalência jurídica com SAF atual. Duque de Caxias Futebol Clube é identificado pela [FERJ em 2012](https://www.fferj.com.br/noticias/duque-de-caxias-comemora-sete-anos) e sua [ficha municipal](https://www.fferj.com.br/clubes/duque-de-caxias-fc); não confundir com Duque Caxiense FC. Datas de fundação divergentes não são usadas nem preenchidas. Fichas editoriais sem escudo, cor, fusão de chaves ou novos pontos.

## Reprodução e limites
`verificar_descensos_2013_2014.py <pasta-de-originais> <saída>` verifica cada hash original, título, ano selecionado, tabela, regulamento, origem, destino e fontes de identidade e sanções. Os documentos brutos CBF e imprensa não são republicados; o [recibo factual](descensos-2013-2014-cbf-recibo.json) traz endereços e hashes. `python -m igfb_agent.m07_accepted_results_audit` confere bytes e reconcilia os 12 registros com autorizações anteriores. C 2013 é tratado separadamente no dossiê [C2013](ACEITE_DESCENSOS_C_D_2013.md) (cinco descensos, um administrativo); B 2012 é objeto de [dossiê separado](ACEITE_DESCENSOS_B_C_2012.md) com REC inline recuperado. Nenhum desses casos é inferido neste lote. 54 campeões públicos preservados. M07/M08 permanecem abertos.
