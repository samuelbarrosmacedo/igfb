# Ensaio do registro de participação na Série A

A Série A de 2003 a 2025 tem 470 pares de clube e edição conferidos na camada documental. Este ensaio valida o percurso até o registro técnico, sem criar uma homologação ou calcular pontos para clubes.

| Situação | Linhas | Resultado da pré-checagem |
| --- | ---: | --- |
| Clube reconhecido no catálogo de candidaturas e classificação de referência em arquivo original | 402 | Ensaio inicial, 21 arquivos originais verificados por SHA-256. |
| Clube reconhecido, mas classificação de referência derivada de transcrição | 40 | Em 02/01/2027, recuperadas pela seção da Série A dos originais complementares RSSSF já arquivados, com 20/20 identidades por edição confrontadas com CBF. Um hash da transcrição não é o hash do documento original. |
| Identidade ainda candidata | 28 | Mantidas fora mesmo se houver ficha no site. Ficha de consulta e vínculo para pontuação são verificações diferentes. |

O ensaio junta cada clube à chave anual técnica de participação, sem substituir a chave da edição esportiva. O cálculo verificável agora recusa as 442 linhas por falta de homologação (402 + 40). São 23 originais verificados, 28 propostas de identidade ainda retidas. Os arquivos extraídos só existem no diretório temporário de teste; nenhuma decisão ou pontuação é gravada.

Próximas verificações: preservar a distinção entre bytes originais complementares e transcrição da CBF; resolver identidades pendentes por edição; aplicar as decisões autorizadas com evidência e justificativa. A autorização de publicação do ranking continua separada.

Reprodução: `python -m igfb_agent.serie_a_participation_registry_rehearsal`.

## Complemento de evidência — 02/01/2027

Os documentos já presentes em `rsssf-vices-complemento-2019-2021.zip` são validados com seus hashes integrais e a seção final **Série A**, não a primeira tabela integral encontrada no HTML (que pode ser da Série B). Cada clube é confrontado por identidade exata com a classificação CBF transcrita, mantendo os IDs e o escopo da fonte.

| Edição | Identidades | SHA-256 original |
| --- | ---: | --- |
| 2019 | 20/20 | `e7fb8c47aec9940215fa0fa37824fe8ffdf3b45ee55eb686309b5e0fd209b751` |
| 2021 | 20/20 | `e358b1201e44a7573b42f0482c982dfbb233e7aa33d517d51a1c552b5a97afb2` |

Em 2021, os oito campos de campanha/posição coincidem após resolução nominal. Em 2019, preservam-se as divergências abaixo (RSSSF, CBF), sem alterar qualquer classificação:

- Internacional: posição (8, 7), GC (39, 38).
- Corinthians: posição (7, 8).
- Vasco: posição (13, 12).
- Atlético-MG: posição (12, 13), GP (45, 44).

Esses campos diferentes não alteram a presença dos quatro clubes. O ensaio compara 40 identidades, confronta as diferenças esperadas e rejeita alteração do original, fonte de outra edição, conjunto de clubes diferente e divergência nova. As transcrições CBF mantêm seu escopo e hashes próprios; não se promove identidade candidata, elegibilidade ou pontuação.

## Ponte de identidade por ocorrência — 02/01/2027

Os carregadores versionados de descensos A→B de 2003–2006, 2007, 2008–2009, 2010–2012 e 2014–2017 verificam os recibos, originais, regra e identidade no recorte de cada edição. O cruzamento exato dos 28 candidatos com esses aceites identifica 13 ocorrências, sem usar um aceite de outro ano ou mudar a classificação histórica de identidade.

| Ano | Identidades confrontadas |
| --- | --- |
| 2005 | Paysandu, Brasiliense |
| 2006 | Santa Cruz |
| 2007 | América-RN |
| 2008 | Figueirense, Ipatinga |
| 2009 | Santo André, Náutico |
| 2010 | Grêmio Barueri (grafia de origem Grêmio Prudente) |
| 2012 | Figueirense |
| 2015 | Joinville |
| 2016 | Figueirense, Santa Cruz |

O ensaio progride de 442 para **455/470 registros não aprovados**, 23 originais e 15 ocorrências ainda retidas. As 28 propostas do retrato documental permanecem intactas. Cada ponte preserva nome original, posição, edição, hash e ID da evidência de descenso. A prova de 2007 permanece restrita ao fato da transição, não ao REC original. Não confunde Barueri/Prudente com outro clube atual, nem Ipatinga com Betim posterior. Não extrapola a outros anos. Nenhuma participação foi homologada; o cálculo continua recusando os registros.

## Quinze ocorrências restantes — 02/01/2027

O [recibo complementar](serie-a-presencas-15-identidades-recibo.json) conserva a edição, posição, nome da classificação original, hash RSSSF, linha exata e hash do recibo anterior de agenda/REC, e fontes de corroboração de identidade consultadas em 02/01. São 12 páginas de autoridades/clubes observadas com HTTP 200; o hash do HTML observado não significa arquivo original distribuído. Os 23 originais RSSSF continuam sendo a trilha arquivada do ensaio. O recibo possui hash fixo e a verificação reproduz os vínculos offline, não promete recuperar o HTML live idêntico.

| Clube | Edições corroboradas | Fonte institucional |
| --- | --- | --- |
| Figueirense | 2003–2006 | História oficial do clube; CBF 2003, SPFC 2006 |
| Figueirense | 2007, 2011, 2014, 2015 | Jogos CBF da Série A, links do time e edição |
| Náutico | 2007, 2008, 2012, 2013 | Jogos CBF da Série A, links do time e edição |
| Paysandu | 2003, 2004 | CBF retrospectiva 2003 e enciclopédia SPFC 2004 |
| Grêmio Barueri | 2009 | FPF confirma estreia na Série A em 2009 |

Figueirense 2015 possui cadastro CBF 53853, distinto de 20040 nos demais jogos aqui vistos. A distinção associação/Ltda. já documentada no [aceite B→C 2019–2021](ACEITE_DESCENSOS_B_C_2019_2021.md) é preservada; não há identidade jurídica inferida. O Grêmio Barueri de 2009 não se confunde com clube atual de Presidente Prudente. A CBF retrospectiva 2003 contém uma série de vitórias com placar contraditório, usada somente para corroborar confrontos e não como série de resultados. As páginas de clube CBF 2003–2006 não foram recuperadas (404); por isso a alternativa emprega as fontes institucionais e os recibos contemporâneos já preservados.

Resultado: **470/470 presenças no ensaio técnico não aprovado**, 23 originais e nenhuma retenção por identidade dentro deste recorte. As 28 propostas originais permanecem no relatório histórico. Nada altera o catálogo, o peso de participação, o critério de elegibilidade ainda pendente ou o ranking. A pontuação dos 470 registros é explicitamente rejeitada pelo validador.
