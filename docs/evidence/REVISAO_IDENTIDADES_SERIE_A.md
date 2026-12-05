# Revisão candidata de identidades da Série A, 2003–2025

Reproduza com `python -m igfb_agent.serie_a_identity_review --output /tmp/igfb-identidades.json`. O relatório separa a identidade da participação e da homologação. Não altera o catálogo, os 54 títulos aceitos, 1987 nem a trava do ranking.

| Estado | Linhas |
| --- | ---: |
| Candidato a um ID cadastrado (25 IDs distintos) | 374 |
| Identidade documentada para a grafia/edição, sem ID no catálogo | 2 |
| Nome com alerta expresso de homônimo/linhagem; sem associação | 4 |
| Nome sem alias cadastrado no recorte | 90 |
| **Total** | **470** |

O catálogo existente e os originais de cada edição sustentam um mapa explícito,
restrito às grafias enumeradas. Os nomes da fonte e os links de evidência são
preservados. Não removemos UF, não comparamos por aproximação e não inventamos
IDs novos. O mesmo ID não pode aparecer duas vezes numa edição. Casos sem
cadastro ou com grafia ambígua continuam com ID nulo.

Na CBF, “Atlético” em 2019 e 2021 não identifica a mesma equipe:
- [Perfil de 2019, Atlético Mineiro](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-a/2019/20003/20006/20001/20058?tab=estatisticas): 13.º, corresponde a `atletico_mg` só naquela linha e fonte.
- [Última rodada de 2021, CBF](https://www.cbf.com.br/futebol-brasileiro/noticias/competicoes-campeonato-brasileiro-serie-a/competicoes-campeonato-brasileiro-serie-a-jogos/2021-42-1-380): Atlético-GO em 9.º e América-MG em 8.º. A fonte resolve os nomes daquela edição, mas ambos continuam sem ID de catálogo.
- “América” sem UF em outras edições, “Barueri” e “Grêmio Prudente” entram em revisão. “Grêmio Prudente” não recebe o ID de Grêmio/RS; nenhum vínculo de linhagem foi admitido por semelhança.

## 2013: decisão desportiva em trilha separada

A classificação documental mostra Fluminense em 15.º com 46 pontos,
Flamengo em 16.º com 45 e Portuguesa em 17.º com 44. O [Tema 794 do STJ](https://processo.stj.jus.br/repetitivos/temas_repetitivos/pesquisa.jsp?cod_tema_final=794&cod_tema_inicial=794&novaConsulta=true&tipo_pesquisa=T)
trata da competência judicial. O contexto registra o processo STJD 320/2013,
a perda de quatro pontos da Portuguesa e o efeito sobre a divisão disputada
em 2014. O [acórdão do STJ](https://scon.stj.jus.br/SCON/jurisprudencia/toc.jsp?O=JT&b=ACOR&livre=201400798357.REG.+E+01%2F07%2F2014.FONT.)
não é uma homologação do critério IGFB.

O registro não converte posição final, penalidade ou marca textual em descenso
esportivo na matriz. Antes de decidir elegibilidade de 2013, revisar placares,
regulamento e decisão disciplinar em separado. Não há atribuição nem pontuação
de queda neste lote.
