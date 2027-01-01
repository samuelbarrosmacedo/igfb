# M07 | Terceiros e quartos de 1989 — corroboração documental

**Somente candidatos; zero novos aceites e sem pontos.** O original do acervo RSSSF Brasil já versionado (Ricardo Pontes, RSSSF e RSSSF Brazil, 1999/2000; atribuição preservada) foi lido novamente do ZIP existente. SHA-256 do membro br1989.bin: `f89e01968e32a3283fce533af630aa9104e5e8c24ea503be74bb9174bc1cbfb8`.

A publicação contemporânea do regulamento, em [Azebra/O Liberal, 29/09–05/10/1989, p. 2](https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22443.pdf#page=42), atribui as posições 3–16 aos 14 clubes que não disputam a final (art. 69, §4); o desempate começa pelo maior número de vitórias (art. 72). Não se usa saldo antes das vitórias. As duas chaves de oito, os finalistas e os 18 jogos de cada clube foram confrontados no arquivo RSSSF. A [classificação dos grupos imediatamente anterior à final](https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22520.pdf#page=45) contém os campos decisivos.

| Posição candidata | Clube | Pontos | Vitórias |
|---|---|---:|---:|
| 3 | Cruzeiro | 23 | 9 |
| 4 | Botafogo-RJ | 22 | 9 |
| 5 (controle) | Palmeiras | 22 | 8 |

A [classificação geral pós-final e votos do conselho](https://hemeroteca-pdf.bn.gov.br/761036/per761036_1989_22527.pdf#page=43) registra Cruzeiro 3º, Botafogo 4º e Palmeiras 5º, com 18, 17 e 16 votos, respectivamente. O [próprio Botafogo](https://www.botafogo.com.br/noticias/tu-s-o-glorioso-17) confirma a quarta colocação em 1989. [No Ataque](https://noataque.com.br/futebol/brasileirao-serie-a/time/cruzeiro/noticia/2026/11/27/apos-vencer-fluminense-cruzeiro-repetira-marca-pela-oitava-vez-na-historia-do-brasileirao/) corrobora a terceira do Cruzeiro. Um controle contrário é [Historank](https://football.historank.com/table/1614/1989/), que apresenta Palmeiras em quarto apesar das 8 vitórias contra 9 do Botafogo; sua ordenação não reproduz aquele critério regulamentar.

**Limites.** As páginas de O Liberal foram consultadas em transcrição web; screenshots/bytes completos do PDF não estão disponíveis. O OCR pós-final atribui incorretamente 5 empates e 5 derrotas ao Botafogo, incompatíveis com 18 partidas. Não se homologa esse número; a fonte pré-final e o original RSSSF coincidem em 4 empates e 5 derrotas. Há divergências também em outras linhas/colunas, fora do escopo desta prova. A republicação do regulamento prevê hexagonal no descenso, enquanto o formato efetivo da segunda fase de descenso foi pentagonal por exclusão do Coritiba; não se extrapola a regra do descenso nem se altera o aceite anterior. Falta a conferência visual do regulamento/tabelas ou fonte original CBF para promover os candidatos.

**Reprodução:** `python docs/evidence/verificar_colocacoes_1989.py`. O verificador usa só o acervo preexistente e o catálogo de identidades. Testado localmente em 01/01/2027: reprodução e três controles negativos (hash adulterado, UF errada, identidade ausente). Nenhum registro canônico, peso, ranking, API ou exportação pública alterado. Recibo candidato: `serie-a-colocacoes-1989-recibo.json`.
