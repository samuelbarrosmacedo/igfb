# Série A 2003–2025 — aceite factual interno

O registro materializa 470 chaves únicas (edição, clube) de participação
factual na primeira divisão masculina. Não cria resultados pontuáveis.
O recibo tem 23 edições, 23 originais verificados pelo ensaio de registro,
28 identidades antes propostas com confirmação específica de ocorrência e
442 vínculos já cadastrados. As fichas e propostas anteriores permanecem.

A tabela final e as listas de participantes da tabela de jogos ou REC
sustentam 2003–2017; os arquivos de presença registram a procedência,
inclusive transcrições contemporâneas e cópias em terceiros. Para 2018–2019,
o confronto nominal e de jogos é com CBF/RSSSF; para 2020–2025, as tabelas
completas já cruzadas sustentam a identidade e a presença. Em 2019 e 2021,
a transcrição da CBF não é tratada como bytes originais da editora; os
originais complementares RSSSF.org foram arquivados e confrontados. Os
desacordos de posição e gols em 2019 permanecem documentados, sem efeito
sobre o conjunto de clubes. Não se conta duas cópias da mesma fonte como
confirmação independente.

Cada chave exige identidade cadastrada, ocorrência inequívoca na edição,
partida comprovada (>0), e referência rastreável na tabela e no registro
documental. Jogos reconhecidos pelas tabelas finais, inclusive correções
de 2004/2010, reapresentações de 2005, sanções administrativas de 2013 e
37 jogos de Atlético-MG e Chapecoense em 2016, são preservados. Não se
infere rebaixamento, classificação, sucessão jurídica, pontuação ou
elegibilidade a partir de presença. Anos 1987 e 2000 não integram o lote.

Verificação reproduzível:
```sh
python -c 'from igfb_agent.serie_a_modern_factual_acceptance import verify_receipt; print(verify_receipt())'
python -m unittest tests.test_serie_a_modern_factual_acceptance
```

Recibo: [470 presenças factuais](serie-a-modern-factual-presence-470.json).
Os campos de elegibilidade permanecem nulos; resultados esportivos
aprovados neste lote: zero. Nenhuma alteração do ranking nem dos pesos.
