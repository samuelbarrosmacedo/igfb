# IGFB | Colocações históricas da Série A: 2000 a 2002

Esta auditoria verifica a fase efetivamente alcançada e separa o que a fonte documenta do que depende de uma regra de ordenação. Não integra o total de 46 colocações de 2003–2025, não muda pesos ou elegibilidade e não produz ranking.

| Edição | Eliminados na semifinal nacional | O que a evidência sustenta | Ainda em aberto |
| --- | --- | --- | --- |
| 2000 | Cruzeiro e Grêmio | O arquivo histórico registra o Cruzeiro em 3º e o Grêmio em 4º na Copa João Havelange. A classificação retrospectiva da Bola na Área coincide. Esta edição e a final nacional ficam separadas dos módulos. | Falta fonte do organizador para a regra de ordenação das equipes eliminadas na mesma fase. Não converter esta ordem em resultado ordinário da Série A. |
| 2001 | Atlético-MG e Fluminense | A fonte da edição registra as duas eliminações. O regulamento reproduzido pelo UOL explica como as semifinais foram disputadas, mas não define a ordem final dos dois eliminados. | Uma retrospectiva do ge calcula o terceiro por campanha e aponta o Fluminense; outra classificação publicada põe Atlético-MG antes do Fluminense. Não atribuir 3º/4º sem localizar critério da edição ou classificação do organizador que desfaça a divergência. |
| 2002 | Grêmio e Fluminense | A RSSSF atribui o 3º lugar ao Grêmio no contexto da vaga concedida pela CBF. Antes da semifinal, a Folha explicou que, se o Corinthians fosse finalista, a vaga iria ao terceiro colocado. A cobertura dos jogos confirma que a vaga foi para o Grêmio, com o Corinthians na final. | A evidência corrobora o 3º lugar do Grêmio. Não inferir o 4º do Fluminense só por ter sido o outro semifinalista eliminado. |

## Evidência e reprodução

- **2000:** [classificação e regulamento reproduzidos](https://www.bolanaarea.com/brasileirao_2000.htm), [depoimento contemporâneo na Câmara](https://www2.camara.leg.br/atividade-legislativa/comissoes/comissoes-temporarias/parlamentar-de-inquerito/51-legislatura/cpinike/notas/cpinike_250401.pdf#page=152) e [recorte próprio da edição](PILOTO_COPA_JOAO_HAVELANGE_2000.md). O depoimento é uma fala registrada, não o regulamento oficial.
- **2001:** [regulamento reproduzido pelo UOL](https://www.uol.com.br/esporte/futebol/brasileiro/2001/regulamento.htm), [classificação da primeira fase](https://www1.folha.uol.com.br/folha/esporte/2001-campeonato_brasileiro-classificacao.shtml), [critério retrospectivo do ge](https://ge.globo.com/espiao-estatistico/noticia/2024/08/12/como-seria-o-quadro-de-medalhas-do-brasileirao-veja-ranking.ghtml) e [ordem divergente publicada no Futebol do Mundo](https://www.futeboldomundo.com.br/campeonatos/53/edicao?aba=cf).
- **2002:** [critério da vaga descrito antes do jogo](https://www1.folha.uol.com.br/fsp/esporte/fk0112200212.htm), [resultado e vaga na Folha](https://www1.folha.uol.com.br/folha/esporte/ult92u52169.shtml) e [cobertura do Diário de Cuiabá](https://www.diariodecuiaba.com.br/esportes/fluminense-perde-o-jogo-e-a-vaga-para-a-libertadores/123154).

Os originais já arquivados estão em `rsssf-serie-a-1971-2025.zip`, com autoria e licença no inventário original. O verificador exige o hash exato por ano, os pares e placares no bloco correto e as duas observações de colocação nos contextos pertinentes. Rode `python -m unittest discover -s tests -p 'test_serie_a_historical_placement_audit.py'`.
