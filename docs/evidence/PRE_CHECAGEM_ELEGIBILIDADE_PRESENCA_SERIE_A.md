# Pré-checagem da regra de presença na Série A, 2003–2025

A cobertura factual de 470 pares clube/edição não determina quais entram no critério. O calendário factual usa `brasileirao:<ano>`, enquanto o cálculo espera `serie_a_participation:<ano>`. A pré-checagem verifica o pareamento dos 23 anos, sem criar resultados, decisões ou pontuação.

- **Se o critério é disputar:** o universo documental é de 470 presenças em 2003–2025. Isso não resolve a identidade canônica das 28 ocorrências ainda candidatas.
- **Se o critério é aparecer na Série A seguinte:** são 450 presenças comparáveis de 2003 a 2024; 364 reaparecem na elite, 86 não. As 20 do último ano ficam separadas nesta comparação, porque 2026 não faz parte do recorte habilitado para pontuação. Não reaparecer não é sinônimo de queda esportiva. A situação administrativa da Portuguesa de 2013 segue separada.
- **Evidência:** 21 classificações de referência usam os originais RSSSF arquivados; 2019 e 2021 usam transcrições CBF porque o arquivo de referência é parcial. O hash dessas duas tabelas identifica a transcrição, não os bytes do editor. Os recálculos localizados de campo de 2004 e 2010 continuam rastreáveis.

O evento existente é participação por temporada disputada. A interface passa a mostrar “Participação na Série A”, não “Permanência”, para não sugerir que o clube só conta se seguir na elite no ano seguinte. A segunda contagem acima é contraste de auditoria, não uma proposta de nova regra. Antes de materializar resultados, ainda é necessário confirmar elegibilidade, identidades aceitas e evidências arquivadas. A publicação final segue vedada.

Reprodução: `python -m igfb_agent.serie_a_participation_preflight`.
