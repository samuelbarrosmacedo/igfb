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
