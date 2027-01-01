# Complemento de proveniência: classificações originalmente publicadas pela CBF (2015–2017)

**Resultado: 6 classificações oficiais recuperadas.** Não são reconstruções por placares. As páginas foram publicadas pela CBF e preservadas no Internet Archive, com capturas posteriores ao fim da fase pertinente. Os links, datas de captura e hashes estão no recibo `classificacoes-cbf-2015-2017-recibo.json`. As capturas B2015 de 05/12 e 29/12 têm os mesmos 20 resultados tabulares; não são duas autoridades independentes.

| Origem | Página oficial arquivada | Linhas |
|---|---|---:|
| Série B 2015 | [05/12/2015](https://web.archive.org/web/20151205220400/http://www.cbf.com.br:80/competicoes/brasileiro-serie-b/classificacao/2015), [29/12/2015](https://web.archive.org/web/20151229235013/http://www.cbf.com.br:80/competicoes/brasileiro-serie-b/classificacao/2015) | 20 |
| Série C 2015, primeira fase | [15/12/2015](https://web.archive.org/web/20151215030149/http://www.cbf.com.br:80/competicoes/brasileiro-serie-c/classificacao/2015?fase=1013) | 20 |
| Série B 2016 | [07/12/2016](https://web.archive.org/web/20161207152408/http://www.cbf.com.br:80/competicoes/brasileiro-serie-b/classificacao/2016?) | 20 |
| Série C 2016, primeira fase | [29/11/2016](https://web.archive.org/web/20161129192516/http://www.cbf.com.br:80/competicoes/brasileiro-serie-c/classificacao/2016?fase=1086) | 20 |
| Série B 2017 | [14/01/2018](https://web.archive.org/web/20180114021155/https://www.cbf.com.br/competicoes/brasileiro-serie-b/classificacao/2017) | 20 |
| Série C 2017, primeira fase | [22/09/2017](https://web.archive.org/web/20170922233035/http://www.cbf.com.br:80/competicoes/brasileiro-serie-c/classificacao/2017?fase=1149) | 20 |

## Resultados verificáveis

- Os oito candidatos de 2015 do PR #297 coincidem integralmente por edição, fase/grupo, UF, posição e sete métricas.
- Os 16 candidatos de 2016–2017, incluindo os quatro B2017 já documentados, também coincidem com as linhas originais: B2016 e C2016 do PR #303; C2017 do PR #304. Comparação independente local com os manifestos preservados dos placares para B2016, B2017 e C2017: 20/20 posições e sete métricas em cada edição.
- A CBF confirma Bragantino B2016 com 30 gols pró e 54 contra; a divergência FGF permanece documentada. Em C2016, a tabela original traz a nota do desconto de quatro pontos de Mogi Mirim, indicando a decisão de 19/09/2016, 1ª CD do STJD, processo 133/2016. Isso não é o inteiro teor do acórdão.
- Destinos 2015: quatro clubes da B2015 aparecem com 18 jogos na CBF C2016; os quatro da C2015 têm cada um seis partidas realizadas na [tabela oficial D2016 de 24/11/2016](https://web.archive.org/web/20161124014340/http://www.cbf.com.br:80/competicoes/brasileiro-serie-d/tabela/2016?). Os 24 jogos e placares estão no recibo, sem atletas ou oficiais de arbitragem.

A exigência de classificação originária foi satisfeita nestes seis recortes. Permanecem as exigências cadastrais e editoriais; não se homologam resultados neste suplemento. A identidade nominal e a evidência de participação não equivalem à ficha canônica do catálogo. Permanecem separados a desistência de Guaratinguetá, a substituição por Ituano e os demais conflitos anteriormente identificados. Nenhuma regra, cadastro de produção, peso, ponto, exportação ou ranking foi modificado.

## Reproduzir

`python docs/evidence/verificar_classificacoes_cbf_2015_2017.py <diretório_dos_originais> docs/evidence/classificacoes-cbf-2015-2017-recibo.json docs/evidence/descensos-b-c-c-d-2015-candidatos.json`

Recupere as oito páginas do recibo pelo endereço e confirme os hashes SHA-256 antes do replay; o teste local usa também o recibo candidato preexistente. Os dados retidos no repositório são factuais e normalizados; as páginas integrais não são espelhadas publicamente.
