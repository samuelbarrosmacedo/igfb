# C 2013 → D 2014: exceção de cinco descensos (aceite interno)

A classificação de campo não basta neste caso. O campeonato de 2013 teve 21 clubes; o regulamento de destino registra cinco descensos, e a alteração administrativa posterior a campo retirou o Betim (Ipatinga) e manteve o CRAC. Nenhuma mudança da regra geral de quatro, nem da metodologia de pontuação.

| Grupo, posição em campo | Clube | PG, J, V, E, D, GP, GC | Jogos na D 2014 |
|---|---|---|---:|
| A9 | Brasiliense-DF | 30, 20, 8, 6, 6, 20, 21 | 8 |
| A10 | Baraúnas-RN | 13, 20, 4, 1, 15, 17, 44 | 8 |
| A11 | Rio Branco-AC | 6, 20, 2, 0, 18, 8, 46 | 10 |
| B10 | Grêmio Barueri-SP | 17, 18, 4, 5, 9, 20, 36 | 8 |
| B4 | Ipatinga-MG (Betim à época) | 28, 18, 7, 7, 4, 21, 17 | 8 |

CRAC-GO: B9 (17, 18, 4, 5, 9, 12, 20), **zero jogos D 2014, 18 jogos C 2014**; não rebaixado em 2013, rebaixado em 2014 pelo lote próprio. O Tiradentes não foi promovido pela vaga. Nenhuma identidade do Betim Futebol atual foi fundida.

## Trilha primária e independente
- [Classificação CBF original primeira fase](https://web.archive.org/web/20150822040047id_/http://www.cbf.com.br:80/competicoes/brasileiro-serie-c/classificacao/2013?fase=796): 11 clubes no A, 10 no B; 21 campanhas inteiras. [REC C2013, art. 15, p. 5](https://conteudo.cbf.com.br/cdn/201308/493490645.pdf), previsão inicial de dois por grupo.
- [REC D2014 original, art. 2 §1, p. 1](https://www.srgoool.com.br/downloads.php?id_anexo=1095) e [revisão de 08/08/2014](https://www.srgoool.com.br/downloads.php?id_anexo=1100): 41 clubes, cinco oriundos da Série C de 2013 em decorrência da inclusão judicial do 21º. Anexo A, páginas físicas 10–11 da revisão: lista nominal de exatamente cinco clubes de origem Série C. Nota da composição de grupos justifica o 41º Rio Branco.
- [TJCE, processo 0623894-26.2014.8.06.0000](https://www.tjce.jus.br/noticias/suspensa-decisao-que-determinava-inclusao-do-tiradentes-na-serie-c-do-campeonato-brasileiro/): descreve a decisão de descenso do Betim, manutenção do CRAC na Série C e suspensão da liminar para inclusão do Tiradentes. [GE 17/02/2014](https://ge.globo.com/mg/grande-minas-vales/noticia/2014/02/cbf-confirma-rebaixamento-do-ipatinga-para-serie-d-do-brasileiro.html) registra formalização pela CBF, identificando Ipatinga/Betim. Não inferir outra punição ou ampliar efeitos.
- [CBF C2013, jogo 182](https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-b/2013/santa-cruz-x-ipatinga/801769?view=alteracoes): cabeçalho Série C e visitante ID 20266 Ipatinga no payload; alteração histórica menciona Betim e restituição de seis pontos em outubro de 2013, não equivale à decisão final de 2014. [CBF D2014, jogo 127](https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-c/2014/globo-x-ipatinga/803317): mesmo ID 20266; Globo 4 x 2, consta como Betim-MG no [arquivo oficial da tabela D2014](https://web.archive.org/web/20141027143629id_/http://www.cbf.com.br:80/competicoes/brasileiro-serie-d/tabela/2014). A semântica da competição vem dos cabeçalhos, não dos slugs. O vínculo é estrito ao evento e ao registro histórico.
- [RSSSF Brazil, C2013](https://rsssfbrasil.com/tablesae/br2013l3.htm) confirma os sete números em campo dos cinco clubes e do CRAC. A classificação esportiva preservada marca CRAC rebaixado e Betim classificado; não é decisão administrativa final. Ela não foi alterada. Arquivo preservado com atribuição e autorização de cópia expressas. A revisão CBF, o TJCE e a presença real na divisão de destino resolvem o conflito, não uma escolha arbitrária de tabela.
- Baraúnas: Associação Cultural Esporte Clube Baraúnas, Mossoró/RN, [Diário Oficial municipal](https://dom.mossoro.rn.gov.br/dom/ato/13685) e anexo do REC D2014. Rio Branco-AC: Rio Branco Football Club, [FFAC](https://ffac.com.br/equipe/rio-branco-fc) e anexo CBF. Chaves distintas de homônimos. Não preencher escudo, data de fundação ou outros atributos não necessários.

## Verificação reproduzível
O [recibo normalizado de fatos](cbf-descenso-c2013-recibo.bin) inclui URLs, hashes dos originais, 21 campanhas, anexo nominal, vínculo do registro CBF e 42 presenças de destino. O arquivo é o recibo factual do REC, não o PDF original de terceiro. `verificar_descenso_c2013.py <originais> <saída>` extrai novamente os fatos e confere os hashes; sem republicar fontes não licenciadas. A aceitação usa a regra excepcional estrita ao ano 2013 e conjunto exato de cinco chaves, rejeita qualquer substituição por CRAC ou clube diferente, verifica disponibilidade de C2014 e os adversários de D2014. A auditoria geral continua exigindo quatro nos demais lotes, e não muda pesos nem ranking. 54 campeões públicos preservados.
