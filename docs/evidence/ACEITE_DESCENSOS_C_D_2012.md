# Série C 2012 → D 2013 — quatro descensos documentais internos

| Grupo | Posição | Clube | PG, J, V, E, D, GP, GC | D2013 |
|---|---:|---|---|---|
| A | 9 | Salgueiro-PE | 20, 18, 4, 8, 6, 25, 29 | A2, 8 jogos |
| A | 10 | Guarany de Sobral-CE | 14, 18, 3, 5, 10, 21, 30 | A3, 8 jogos |
| B | 9 | Santo André-SP | 18, 18, 3, 9, 6, 14, 22 | A7, 8 jogos |
| B | 10 | Tupi-MG | 14, 18, 3, 5, 10, 13, 25 | A6, 8 jogos |

## Regra e resultado nominal do organizador

- [REC C2012, texto inline original arquivado](https://web.archive.org/web/20150521044056id_/http://www.cbf.com.br:80/competicoes/brasileiro-serie-c/informacoes/2012), publicado em 30/10/2012. Artigo 16 prevê quatro descensos (dois por grupo na primeira fase); artigo 12 desempata por vitórias, saldo e gols pró. Cuiabá e Salgueiro terminaram com 20 pontos e quatro vitórias, mas saldo –1 contra –4.
- Os artigos 2, 7 e 8 ainda retêm a redação de 21 participantes (A11, B10). Os anexos A e B da própria página listam **20 clubes** (10 por grupo, Treze incluído, Rio Branco ausente). Essa inconsistência textual não foi corrigida no original. [STF, RCL 14247](https://noticias.stf.jus.br/postsnoticias/cbf-questiona-decisoes-sobre-o-campeonato-brasileiro-serie-c/) documenta a controvérsia judicial de 2012, e [acordo de 28/05/2013](https://noticias.stf.jus.br/postsnoticias/cbf-treze-de-campina-grande-e-rio-branco-fazem-acordo-e-serie-c-do-brasileiro-de-2013-tera-21-times/) explica a inclusão extraordinária do Rio Branco **em 2013**, não 2012. Estas páginas foram conferidas pela ferramenta de pesquisa, mas o download bruto retornou 403; não se atribuem hashes a elas.
- [REC oficial D2013, emissão 02/04/2013](https://conteudo.cbf.com.br/cdn/201304/72333092.pdf), divulgado pela [Federação Catarinense de Futebol](https://fcf.com.br/cbf-divulga-documentos-da-serie-d/). Anexo A, páginas físicas 8 e 9, linhas 7 Guarany, 14 Tupi, 21 Salgueiro e 37 Santo André, cada qual com origem `Série C`. A nota da p. 9 define esta origem como os rebaixados do Campeonato Brasileiro de 2012. PDF escaneado conferido por imagem e OCR; extracto factual, não republicação de páginas não licenciadas.

## Reconstituição de partidas e lacuna explícita

A classificação originária de primeira fase (?fase=1031) não foi recuperada. Foram consultados 180 números de partidas da CBF, 179 respostas utilizáveis (nº 180, ID 769154, HTTP 500 em duas tentativas). Cada resposta utilizada tem URL e SHA-256. O jogo 5, ID 768979, é um registro obsoleto Rio Branco 0 x 0 Salgueiro. Foi preservado como contexto e excluído do cálculo; a própria CBF confirma o jogo real da rodada 1 [ID 776903, jogo 181, Salgueiro 2 x 0 Treze (04/07/2012)](https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-a/2012/salgueiro-x-treze/776903?view=documentos), corroborado pelo arquivo independente. O slug da URL não determina a competição; o cabeçalho/payload é Série C.

Após excluir o placeholder e incluir o jogo real, **179/180 partidas efetivas CBF** (90/90 do A, 89/90 do B) coincidem com [RSSSF C2012](https://rsssfbrasil.com/tablesae/br2012l3.htm). Não houve diferença de placar nesses 179 confrontos. CBF não foi simulada: o jogo faltante Duque de Caxias 2 x 1 Caxias é corroborado pelo RSSSF e [Bola na Área, Grupo B](https://www.bolanaarea.com/serie_c_2012_fase1_gb.htm). Está identificado como evidência secundária, não como resposta CBF. A lacuna não envolve os quatro candidatos. Cada um deles tem suas 18 partidas efetivas na CBF. O resultado nominal do organizador é sustentado pelo REC de destino, não inferido de uma tabela incompleta.

Reprodução: 20 campanhas, ida e volta em cada grupo, 5 jogos por rodada; nenhuma diferença entre os placares válidos e as tabelas independentes. O registro atual CBF ID 21853 aparece como Osasco Sporting; as 18 partidas correspondem ao Oeste do Anexo A/B e do RSSSF de 2012. A associação é restrita ao evento, não alias cadastral novo.

## Destino e identidade

[RSSSF D2013](https://rsssfbrasil.com/tablesae/br2013l4.htm) confirma os 32 jogos de grupo dos quatro clubes (8 por clube, quatro adversários, ida/volta). Sete métricas recalculadas coincidem com [Bola na Área grupos A1–A4](https://www.bolanaarea.com/serie_d_2013_fase1-a.htm) e [A5–A8](https://www.bolanaarea.com/serie_d_2013_fase1-b.htm). Isto é corroboração independente da participação real, separada do REC nominal.
Guarany Sporting Club, Sobral/CE, é confirmado pela [FCF](https://www.futebolcearense.com.br/2011/clube.asp?id=70), REC D2013 e CBF ID 20412. Não fundir com Guarani-SP, Guarani de Juazeiro ou outros homônimos. Ficha nova sem escudo, pontuação ou homologação de presenças antigas.

O [recibo factual](cbf-descenso-c2012-recibo.bin) mantém hashes, partidas e exceções. Os dois arquivos RSSSF são preservados com permissão de cópia e atribuição explícitas. A rotina `verificar_descenso_c2012.py <originais> <saída>` usa as capturas e OCR das páginas 8–9 (conferência visual incluída); `fetch-c2012.py` pode reproduzir as consultas públicas para os arquivos de fatos, interrompendo em 403/429 e sem gravar dados pessoais de atletas. A aceitação é reproduzida offline com os arquivos versionados, não depende de nova coleta. Nenhuma alteração de pesos, metodologia, ranking ou resultados públicos.
