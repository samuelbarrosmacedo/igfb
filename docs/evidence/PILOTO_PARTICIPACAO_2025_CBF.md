# Série A de 2025: conferência da participação documental

A [classificação final da CBF](https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2025/1779) e a ficha independente [RSSSF 2025](https://www.rsssfbrasil.com/tablesae/br2025.htm), arquivada como `rsssf-a-2025`, concordam nos 20 clubes, posições, jogos, pontos, vitórias, empates, derrotas e gols pró e contra. Cada clube tem 38 partidas e um único ID já reconhecido no catálogo. A planilha normalizada [CBF](serie-a-2025-cbf-final.json) é transcrição, não bytes originais.

A [página da CBF de equipes cadastradas](https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-a/2025) exibe Fortaleza Esporte Clube e Fortaleza SAF; não serve para contar participações. A classificação final tem uma linha do Fortaleza, conciliada a `fortaleza`, sem duplicação. Os nomes da fonte e os IDs ficam separados.

A conferência vale para 2025 e para o fato documental de participação na edição. Não declara elegibilidade para pontos, não altera pesos nem estende aceite a outras temporadas. Reproduza com `python -m unittest discover -s tests -p test_serie_a_2025_participation_crosscheck.py -q`.
