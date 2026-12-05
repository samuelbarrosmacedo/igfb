# Fila de revisão das classificações da Série A — 2003–2025

Este lote reutiliza os 55 originais RSSSF Brasil já arquivados e o validador
SHA-256 do projeto. Não altera os 54 campeões anteriormente aceitos.

```sh
python -m igfb_agent.serie_a_standings_review --output /tmp/igfb-serie-a-review.json
```

O relatório contém tabelas completas quando a estrutura da fonte permite
extração inequívoca, incluindo classificação, jogos, vitórias, empates,
derrotas, gols e pontos. A classificação reproduz o documento: não corrige
pontos com base na fórmula 3V+E, pois podem existir decisões administrativas.
As indicações textuais de rebaixamento são preservadas como sinais candidatos;
não são inferidas automaticamente pela posição. Em particular, 2013 exige
confronto com decisões disciplinares e a regra IGFB para descensos.

Os nomes são preservados como na fonte; não se cria um clube novo nem se
funde automaticamente homônimos ou aliases. Uma tabela com linhas faltantes,
jogos inconsistentes ou duas versões conflitantes não entra no lote.
A tabela HTML de 2018 tem um leitor específico de células, sem inferência de descenso. O caso de 2016 aceita os 37 jogos de Atlético/MG e Chapecoense explicitamente documentados; outras inconsistências não são corrigidas. Tabelas de formato não suportado e snapshots parciais aparecem como lacunas.

**Critério de aceite deste lote:** uma tabela por edição, posições 1 a N,
N clubes distintos e jogos completos, hash e origem verificados; revisão
de identidade e conteúdo antes da homologação. Pontuação, participação
homologada e rebaixamento homologado permanecem bloqueados.

O comando reporta separadamente cobertura, linhas de participação candidatas,
top quatro e marcas textuais de descenso. Top quatro inclui campeões já
homologados; não representa novos títulos. Não confundir classificação
documental com aprovação do resultado ou completude do IGFB.

## Complemento documental de 5/12/2026

A fila agora contém **23/23 tabelas**, **470 linhas candidatas** e zero
homologações. O ZIP RSSSF permanece idêntico.

- **2004:** a classificação arquivada diz 45 jogos para o Figueirense; a
  recontagem dos 46 placares (uma partida em casa e outra fora por adversário)
  confirma 17 vitórias, 12 empates, 17 derrotas e gols 57–59. A [memória oficial
  do Figueirense](https://figueirense.com.br/dorival-junior-do-figueirense-a-selecao/)
  corrobora jogos e resultados. Somente o campo de jogos na vista candidata é
  normalizado; a linha original permanece no acervo.
- **2010:** a classificação do acervo lista 23 derrotas para o Goiás; os 38
  placares no próprio original demonstram 8 vitórias, 9 empates, 21 derrotas e
  gols 41–68. Somente as derrotas na vista candidata são normalizadas.
- **2019 e 2021:** o RSSSF arquivado ainda é parcial; o relatório usa fatos
  transcritos das classificações finais da CBF de
  [2019](https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2019)
  e [2021](https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2021).
  O digest destas duas tabelas é da transcrição normalizada, não dos bytes HTML
  do publicador. Não inferimos rebaixamentos por posição nem resolvemos nomes
  abreviados automaticamente.

A revisão de vices preserva origem e contagens já conferidas. Não houve
alteração em 1987, nos resultados aceitos ou na trava do ranking.
