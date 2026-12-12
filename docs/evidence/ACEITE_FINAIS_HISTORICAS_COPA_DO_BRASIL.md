# Copa do Brasil: seis finais que faltavam no aceite canônico interno

As seis finais abaixo já tinham dossiê institucional e identidades resolvidas numa trilha histórica isolada. O lote concilia os dois finalistas de cada edição com as fichas existentes, confere as duas partidas no arquivo datado, verifica o SHA-256 de cada original e passa os registros juntos pelo validador. Os 12 registros ficam somente na trilha interna. Não entram no ranking nem na exportação pública.

| Edição | Campeão | Vice | Acervo datado e atribuição |
| --- | --- | --- | --- |
| 1990 | Flamengo | Goiás | [RSSSF Brasil](https://rsssfbrasil.com/tablesae/cbr1990.htm), Santiago Cruz e Marcelo Leme de Arruda |
| 1991 | Criciúma | Grêmio | [RSSSF Brasil](https://rsssfbrasil.com/tablesae/cbr1991.htm), Santiago Cruz e Marcelo Leme de Arruda |
| 2002 | Corinthians | Brasiliense | [RSSSF Brasil](https://rsssfbrasil.com/tablesae/cbr2002.htm), Daniel Dalence Garcia (colaboração creditada no original) |
| 2004 | Santo André | Flamengo | [RSSSF Brasil](https://rsssfbrasil.com/tablesae/cbr2004.htm), Marcelo Leme de Arruda |
| 2005 | Paulista de Jundiaí | Fluminense | [RSSSF Brasil](https://rsssfbrasil.com/tablesae/cbr2005.htm), Marcelo Leme de Arruda |
| 2007 | Fluminense | Figueirense | [RSSSF Brasil](https://rsssfbrasil.com/tablesae/cbr2007.htm), Marcelo Leme de Arruda |

Os seis originais trazem permissão de cópia sob a condição de atribuir aos autores. O rodapé e os bytes foram preservados nos arquivos `rsssf-copa-do-brasil-ANO-original.bin`; os hashes constam em `copa_do_brasil_isolated_final_acceptance.py`. Não usar a retrospectiva geral para o placar da volta de 2002: o [relato da CBF](https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/corinthians-o-campeao-da-copa-do-brasil-de-2002) e o arquivo datado registram 1–1. Em 1991 o arquivo datado confirma os jogos, enquanto a [CBF](https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/criciuma-o-campeao-da-copa-do-brasil-de-1991) e o dossiê explicam o título pelo gol fora após o agregado de 1–1.

Reprodução junto dos outros aceites: `python -m igfb_agent.m07_accepted_results_audit`. A Copa do Brasil passa de 62 para 74 registros canônicos internos. Permanecem 54 aprovações públicas, de outro recorte, e nenhum ponto aplicado.
