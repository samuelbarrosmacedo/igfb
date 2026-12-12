# Série A | Terceiros e quartos em 2003–2025

São 46 resultados internos em 23 edições de pontos corridos. O verificador exige as duas posições da mesma edição, quatro clubes distintos ao cruzar com campeão e vice e correspondência com o registro documental. O recorte de 1971–2002 não entra neste lote; [1998 tem aceite interno separado](ACEITE_TERCEIRO_QUARTO_SERIE_A_1998.md). 1987 e 2000 continuam em trilhas próprias.

- 22 originais vêm dos dois ZIPs do acervo RSSSF já versionados e atribuídos em [RSSSF_ATRIBUICAO.md](RSSSF_ATRIBUICAO.md) e na trilha de vices. Os bytes de cada edição são verificados novamente e extraídos apenas temporariamente para evitar anexos repetidos.
- A [página Brazil 2021 da RSSSF](https://www.rsssf.org/tablesb/braz2021.html), de RSSSF Brazil, versão de 08/12/2025, permite cópia com atribuição. O original armazenado como `rsssf-serie-a-2021-original.bin` tem 24.099 bytes, SHA-256 `e358b1201e44a7573b42f0482c982dfbb233e7aa33d517d51a1c552b5a97afb2`. Só a seção da Série A entra no parser. As 20 linhas batem com a transcrição da [tabela final CBF](https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2021), com Palmeiras em terceiro e Fortaleza em quarto.
- Em 2016 o Atlético-MG é quarto nas duas evidências, mas o registro de jogo não disputado está tratado separadamente em cada fonte. O aceite é somente da posição, não dos números divergentes da campanha.
- Nenhum registro deste lote vai para o ranking ou muda os pesos. A publicação continua com os 54 campeões da Série A já aprovados.

Reprodução: `python -m unittest tests.test_serie_a_modern_placement_acceptance tests.test_m07_accepted_results_audit`.
