# Ensaio do registro de participação na Série A

A Série A de 2003 a 2025 tem 470 pares de clube e edição conferidos na camada documental. Este ensaio valida o percurso até o registro técnico, sem criar uma homologação ou calcular pontos para clubes.

| Situação | Linhas | Resultado da pré-checagem |
| --- | ---: | --- |
| Clube reconhecido no catálogo de candidaturas e classificação de referência em arquivo original | 402 | Passei pelo validador em modo não homologado, com 21 arquivos originais verificados por SHA-256. |
| Clube reconhecido, mas classificação de referência derivada de transcrição | 40 | Mantidas fora deste ensaio: anos de 2019 e 2021. Um hash da transcrição não é o hash do documento original. |
| Identidade ainda candidata | 28 | Mantidas fora mesmo se houver ficha no site. Ficha de consulta e vínculo para pontuação são verificações diferentes. |

O ensaio junta cada clube à chave anual técnica de participação, sem substituir a chave da edição esportiva. O cálculo verificável recusou as 402 linhas por falta de homologação. Os arquivos extraídos só existem no diretório temporário de teste; nenhuma decisão ou pontuação é gravada.

Próximas verificações: preservar fontes originais ou declarar a evidência de transcrição de forma compatível com o protocolo; resolver identidades pendentes por edição; aplicar as decisões autorizadas com evidência e justificativa. A autorização de publicação do ranking continua separada.

Reprodução: `python -m igfb_agent.serie_a_participation_registry_rehearsal`.
