# IGFB — candidatos de descenso B → C e C → D, 2016

Escopo: lacuna anterior a 2018 da matriz M07. Nenhum registro é homologado, nenhum peso ou arquivo ativo é alterado.

## Série B → C

O REC da CBF [art. 10, p. 8](https://www.srgoool.com.br/downloads.php?id_anexo=1188#page=8) determina quatro descensos. A [classificação final, 26/11/2016, da Coordenadoria Técnica da Federação Goiana](https://www.fgf.esp.br/pt/noticias/view.php?q=18263), o [RSSSF](https://rsssf.github.io/tables/braz2016.html#sb) e [Bola na Área](https://www.bolanaarea.com/serie_b_2016.htm) coincidem nas posições e pontos abaixo.

| Posição | Clube | P | J | V | E | D | GP | GC |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 17 | Joinville-SC | 40 | 38 | 9 | 13 | 16 | 32 | 42 |
| 18 | Tupi-MG | 33 | 38 | 8 | 9 | 21 | 40 | 56 |
| 19 | Bragantino-SP | 32 | 38 | 8 | 8 | 22 | 30 | 54/52 |
| 20 | Sampaio Corrêa-MA | 27 | 38 | 5 | 12 | 21 | 29 | 57 |

**Divergência preservada:** a FGF indica 52 gols sofridos do Bragantino e saldo -22; RSSSF, Bola na Área e [FBref](https://fbref.com/en/squads/f98930d1/2016/matchlogs/c38/schedule/Bragantino-Scores-and-Fixtures-Serie-B) indicam 54 e -24. Não presumir correção da fonte federativa. A diferença não muda o descenso nem a posição, mas impede declarar concordância integral das campanhas. O [Anexo A CBF da Série C 2017, p.15](https://www.srgoool.com.br/downloads.php?id_anexo=1237#page=15) identifica nominalmente os quatro com origem na B 2016. As partidas de [Série C 2017](https://rsssfbrasil.com/tablesae/br2017l3.htm) comprovam 18 jogos de primeira fase de cada um no arquivo independente. Os quatro IDs do catálogo atual foram encontrados com a UF correspondente.

## Série C → D

O art. 17, p.9, do [REC CBF 2016](https://www.srgoool.com.br/downloads.php?id_anexo=1190#page=9) prevê descenso dos dois últimos de cada grupo da primeira fase; os grupos constam do Anexo B, p.16. O [arquivo RSSSF](https://rsssfbrasil.com/tablesae/br2016l3.htm) fornece 180 partidas dessa fase, verificadas como 90 jogos por grupo e 18 por clube. Os quatro candidatos têm totais de campo idênticos aos arquivos independentes de [Grupo A](https://www.bolanaarea.com/serie_c_2016_fase1-a.htm) e [Grupo B](https://www.bolanaarea.com/serie_c_2016_fase1-b.htm).

| Grupo / posição | Clube | P | J | V | E | D | GP | GC | Destino verificado |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| A9 | América-RN | 20 | 18 | 5 | 5 | 8 | 17 | 23 | D 2017, 6 jogos |
| A10 | River-PI | 13 | 18 | 2 | 7 | 9 | 13 | 26 | D 2017, 6 jogos |
| B9 | Portuguesa-SP | 14 | 18 | 4 | 2 | 12 | 13 | 26 | D 2017, 6 jogos |
| B10 | Guaratinguetá-SP | 4 | 18 | 1 | 1 | 16 | 13 | 55 | Rebaixado, desistiu da D 2017 |

O [Anexo A do REC D 2017, p.19–20](https://www.srgoool.com.br/downloads.php?id_anexo=1241#page=19) confirma a origem na C 2016 para River, América e Portuguesa. A nota de p.20 distingue **Guaratinguetá (descenso e desistência)** de **Ituano (substituto, seis jogos)**. O [arquivo da D 2017](https://rsssfbrasil.com/tablesae/br2017l4.htm) corrobora a substituição: presença dos três e Ituano; nenhuma partida de Guaratinguetá. Não lançar descenso de Ituano nem fabricar participação de Guaratinguetá em 2017.

O Mogi Mirim fica com 22 pontos de campo, 18 após a sanção de quatro pontos informada por Bola na Área e [Globo Esporte](https://ge.globo.com/sp/campinas-e-regiao/futebol/times/mogi-mirim/noticia/2016/12/medalhoes-rebaixamento-e-rodizio-de-tecnicos-resumao-do-mogi-em-2016.html). As duas versões mantêm o Mogi acima da Portuguesa (14) e do Guaratinguetá (4). O acórdão original não foi localizado; não registrar sanção como homologada.

### Identidade e gates
Seis dos oito IDs existem em `config/observatory.json` do commit f688a6f. River-PI e Guaratinguetá-SP precisam de cadastro canônico revisado; identidade nominal corroborada pelo [REC paulista de 2015, p.1](https://futebolpaulista.com.br/Repositorio/Competicao/Regulamento/116/116_636487584946601832.pdf#page=1) e pela [Federação Piauiense](https://www.ffp-pi.com.br/noticias/view.php?id=527), respectivamente para Guaratinguetá e River. O relatório não inventa IDs internos.

A fonte oficial da classificação final original da CBF **não foi recuperada** nos endpoints de 2016 consultados. A FGF é uma federação, não a organizadora da edição. Este lote permanece candidato, com 8/8 descensos corroborados, sete presenças de destino comprovadas e uma desistência explícita. Sem pontuação.

Reprodução: `python docs/evidence/verificar_descensos_2016.py <diretório-das-fontes>`. O recibo guarda 14 URLs e SHA-256 de fontes externas, métricas e partidas normalizadas. Os originais não foram republicados. A verificação offline foi executada contra as fontes baixadas e o catálogo do commit base, além de teste de adulteração de um original; oito testes de consistência e controles negativos sobre o recibo.
