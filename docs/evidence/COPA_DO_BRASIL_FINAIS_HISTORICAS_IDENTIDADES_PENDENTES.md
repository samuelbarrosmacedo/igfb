# Seis finais históricas da Copa do Brasil: evidência e propostas isoladas

Não altera a fila de 31 edições que usa IDs de catálogo. São seis finais, 12 partidas e seis propostas de identidade e resultado no namespace de pesquisa `historical:copa_do_brasil`. Os outros seis lados são referências de contexto a clubes já cadastrados. Propostas têm ID de produção nulo e aprovação falsa. Nada é importado para pontuação ou exportação.

| Ano | Ida (mandante primeiro) | Volta (mandante primeiro) | Decisão |
| --- | --- | --- | --- |
| 1990 | Flamengo 1–0 Goiás | Goiás 0–0 Flamengo | Flamengo 1–0 no agregado |
| 1991 | Grêmio 1–1 Criciúma | Criciúma 0–0 Grêmio | 1–1 no agregado, Criciúma pelo gol marcado fora |
| 2002 | Corinthians 2–1 Brasiliense | Brasiliense 1–1 Corinthians | Corinthians 3–2 no agregado |
| 2004 | Santo André 2–2 Flamengo | Flamengo 0–2 Santo André | Santo André 4–2 no agregado |
| 2005 | Paulista 2–0 Fluminense | Fluminense 0–0 Paulista | Paulista 2–0 no agregado |
| 2007 | Fluminense 1–1 Figueirense | Figueirense 0–1 Fluminense | Fluminense 2–1 no agregado |

- A CBF fornece as duas partidas em 1990, 1991, 2002 e 2007. Em 2004/05 sua retrospectiva sustenta finalistas e títulos, não valida estádios ou datas das pernas. As pernas e o título foram conferidos na Federação Paulista, com apoio contemporâneo da Folha para o Palestra Itália em 2004. O jogo teve mando do Santo André, em São Paulo, não no Pacaembu. Em 2005, o jogo de volta teve mando do Fluminense, em São Januário, não no Maracanã.
- Em 2002, o quadro da própria página da CBF contém uma referência editorial a 2001; o título, a narrativa e os adversários/datas da seção final identificam 2002. As reclamações de arbitragem da ida foram registradas pela imprensa contemporânea, sem reclassificar o resultado ou inferir um efeito contrafactual.
- Identidade sustentada pelo clube ou fonte institucional indicada no JSON: Goiás EC de Goiânia, Criciúma EC de SC, Brasiliense FC do DF (Taguatinga é sede da volta, não o clube homônimo), EC Santo André, Paulista FC de Jundiaí (não o estadual nem o São Paulo FC) e Figueirense FC de Florianópolis. As fontes são referências de página, não cópias de súmula nem prova de homologação pelo IGFB.

## Vínculo com o catálogo editorial — 11/12/2026

A fila original fica preservada como trilha. O mapa de consulta associa as seis finais a IDs do catálogo: Goiás (vice em 1990), Criciúma (campeão em 1991), Brasiliense (vice em 2002), Santo André (campeão em 2004), Paulista de Jundiaí (campeão em 2005) e Figueirense (vice em 2007). Goiás e Criciúma já estavam cadastrados; os outros quatro ganham fichas sem escudos e sem créditos de pontuação. Cada ficha nova cita a fonte institucional específica do dossiê.

Brasiliense é o clube filiado no DF, com endereço em Brasília na FFDF; Taguatinga é o local da partida de volta, não a identidade do finalista. Paulista é o clube de Jundiaí, não a competição estadual. A ficha histórica do Figueirense não afirma identidade jurídica entre associação e SAF. A preparação de IDs não publica um resultado como pontuação e não altera o acervo de partidas aceitas.

Verificação: `python -m igfb_agent.copa_do_brasil_catalog_crosswalk`. O comando cruza o desfecho, a edição, o clube, o UF e a fonte das fichas novas com os dois relatórios congelados. Sem novo critério esportivo, publicação de ranking ou pesos.
