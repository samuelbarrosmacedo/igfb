# Série A 2013: placares, sanções e divisão em 2014

Este é um confronto documental de pesquisa. Não determina quem deve receber
penalidade de descenso no IGFB e não cria uma classificação alternativa oficial.

## Reconstituição dos placares

O membro `br2013.bin` do ZIP RSSSF guardado no projeto tem SHA-256
`d7631d3a9ab62bd27d96772e8d56f35875a372cfe1b51be7f1ab646548d1a9de`.
O relatório exige as 38 rodadas, 380 jogos únicos em mandos alternados e
20 clubes, com cada clube uma vez por rodada.

Na rodada 13, o arquivo registra Fluminense 3–2 Flamengo. O [jogo oficial
122 da CBF](https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-b/2013/fluminense-x-flamengo/800433)
registra Fluminense 2–3 Flamengo, em 11 de agosto de 2013. Embora o endereço
tenha o segmento `serie-b`, a ficha identifica a Série A e a rodada 13. A
recontagem ajusta só uma ocorrência exata em memória, após conferir o hash.
O arquivo original permanece intacto. Sem o ajuste, somente Flamengo e
Fluminense divergem nos totais. Com ele, jogos, vitórias, empates, derrotas e
gols pró e contra coincidem com a tabela arquivada nos 20 clubes.

| Clube | Pontos pelos placares | Pontos na tabela final arquivada | Diferença |
| --- | ---: | ---: | ---: |
| Flamengo | 49 | 45 | −4 |
| Portuguesa | 48 | 44 | −4 |
| Fluminense | 46 | 46 | 0 |

## Efeito administrativo observado

Fontes primárias do STJD, mantidas no arquivo oficial da CBF:

- [Processo 320/2013, Portuguesa](https://conteudo.cbf.com.br/cdn/stjd/acordao/f474fb9801e6b1cef89871b083cb4981.pdf):
  acórdão de 27/12/2013, p. 1, mantém a perda de quatro pontos e os 44 pontos.
  SHA-256: `fb3e7b22aace60ad3f04ee65f35dcf32743234ac377f7f74cf559cc6061e4abf`.
- [Processo 319/2013, Flamengo](https://conteudo.cbf.com.br/cdn/stjd/acordao/9e220f2bf43492208cc6f8989c8a7f81.pdf):
  relatório e voto do relator, não ata do Pleno. A p. 6 reproduz a perda de
  quatro pontos imposta pela comissão; na p. 32, o relator vota por manter a
  pena. SHA-256: `3575ba9b5bcc8933ae7adddb031bd116e7bcbe29234d84777a96dbca5226294c`.
  A menção à 39ª rodada na p. 2 está no relato da denúncia. A
  [ficha da CBF](https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-a/2013/flamengo-x-cruzeiro-esporte-clube/800688?view=escalacao)
  identifica 07/12/2013, jogo 372 da rodada 38, Flamengo 1–1 Cruzeiro, com
  André Santos listado. A divergência não altera o calendário.

O [Tema 794 do STJ](https://processo.stj.jus.br/repetitivos/temas_repetitivos/pesquisa.jsp?cod_tema_final=794&cod_tema_inicial=794&novaConsulta=true&tipo_pesquisa=T)
trata da competência judicial. Seu contexto registra a sanção do STJD à
Portuguesa e o efeito sobre a divisão de 2014. A [retrospectiva institucional
do STJ](https://www.stj.jus.br/sites/portalp/Paginas/Comunicacao/Noticias-antigas/2018/2018-06-10_06-57_Dos-campos-aos-tribunais-o-futebol-sob-a-otica-do-STJ.aspx)
registra as deduções de quatro pontos de Portuguesa e Flamengo. Fichas da CBF
demonstram [Portuguesa na Série B de 2014](https://www.cbf.com.br/futebol-brasileiro/jogos/undefined/portuguesa-x-vasco-da-gama/802807)
e [Fluminense na Série A de 2014](https://www.cbf.com.br/futebol-brasileiro/jogos/campeonato-brasileiro/serie-a/2014/fluminense-x-figueirense/802137?view=escala-de-arbitros).

Pontos pelos placares, resultado com sanções e divisão efetivamente disputada
são evidências diferentes. O relatório não calcula posição contrafactual,
não atribui descenso esportivo e não alimenta catálogo, homologações ou ranking.

Reprodução: `python -m igfb_agent.serie_a_admin_2013`.

O relatório inclui os endereços, páginas e hashes dos PDFs conferidos. A
execução local usa o calendário arquivado; não depende de baixar os PDFs.
