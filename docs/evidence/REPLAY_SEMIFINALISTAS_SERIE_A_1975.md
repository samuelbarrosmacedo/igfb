# 1975 — recuperação de tabela terminal e campanhas dos semifinalistas (candidatos)

A revisão anterior buscava a expressão literal `Final Table` e não localizou tabela final; o membro `br1975.bin` tem, **depois dos detalhes da final**, uma tabela intitulada simplesmente `Table`. Este adendo corrige a interpretação dessa lacuna sem modificar o recibo histórico anterior nem aprovar posições. Reexecute `python -m igfb_agent.serie_a_placement_1975_replay`. O original versionado é protegido por SHA-256 e a saída é conferida por teste.

| Clube | Jogos | Vitórias bônus | Vitórias normais | Empates | Derrotas | GP-GC | Pontos | Linha terminal RSSSF |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| Fluminense | 28 | 12 | 4 | 4 | 8 | 51–26 | 48 | 3 |
| Santa Cruz | 29 | 6 | 7 | 10 | 6 | 42–27 | 42 | 4 |

São 57 partidas nas duas campanhas (uma partida entre ambos é contada em cada campanha). A regra de três pontos para vitória por diferença de dois ou mais gols consta da fonte arquivada; não é transcrição de regulamento CBD. A primeira linha do Santa Cruz no grupo C não tem ordinal expresso; o programa preserva a ausência, sem inferir colocação.

## Confronto contemporâneo
- [O Estado, página impressa 11, arquivo PDF p. 10, edição 18.229, segunda-feira, capa com 8 manuscrito e rodapé interno 07/12/75](https://hemeroteca.ciasc.sc.gov.br/oestadofpolis/1975/EST197518229.pdf#page=10), SHA-256 `7d747acace77c5e5a99cf13b1bb14c825668bff91b4c808b59925b9e2b49bb09`, imagem conferida. Tabela explicitamente anterior às semifinais: Fluminense 2º, 48 pontos, 27 jogos, 16–4–7, 51–24; Santa Cruz 4º, 42 pontos, 28 jogos, 13–10–5, 37–24. O replay corrobora partidas, V/E/D, pontos e gols sofridos, mas **40**, não 37, gols marcados pelo Santa Cruz. A reportagem adjacente registra Cruzeiro 3–2 Santa Cruz. Não converter esta tabela pré-semifinal em classificação oficial final; a capa e o rodapé interno divergem no algarismo da data; o identificador da edição é inequívoco e a divergência foi preservada.
- [Diario de Pernambuco, 8/12/1975, fac-símile republicado](https://ludopedio.org.br/wp-content/uploads/Relvado_10.pdf#page=27) corrobora as duas semifinais: Internacional 2–0 Fluminense e Cruzeiro 3–2 Santa Cruz.
- [Centro Atleticano de Memória, tabela retrospectiva](https://centroatleticanodememoria.com.br/enciclopedia/Campeonato_Brasileiro_1975) ordena Fluminense 3º, Santa Cruz 4º com as estatísticas do arquivo; [Jornal do Brasil, 10/08/2009](https://www.jb.com.br/esportes/noticias/2009/08/10/santa-cruz-agonia-de-outro-gigante.html) confirma retrospectivamente o quarto lugar. Não são publicações contemporâneas da classificação final do organizador.
- O Estado PDFs 18230–18239 pesquisados por termos de classificação e nomes dos clubes, sem localização de tabela pós-final. Estas buscas não provam inexistência.

**Gate:** recuperar regra CBD para ordenar eliminados ou classificação contemporânea pós-final; resolver eventual conflito material. Não alterar resultado canônico, pontuação, ranking nem classificação de outros clubes.
