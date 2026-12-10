# Série A de 2024: conferência da participação documental

A [classificação final da CBF](https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2024) e a [ficha independente da RSSSF](https://www.rsssfbrasil.com/tablesae/br2024.htm), arquivada como `rsssf-a-2024`, concordam nas 20 linhas: posição, pontos, 38 jogos por clube, vitórias, empates, derrotas e gols. A [transcrição normalizada](serie-a-2024-cbf-final.json) preserva as grafias CBF; não é cópia dos bytes oficiais.

São 17 vínculos com o catálogo e três identidades propostas e já documentadas: Criciúma, Atlético-GO e Cuiabá. Isso não promove os três clubes ao catálogo nem confunde Atlético-GO com Atlético-MG ou Athletico-PR. O teste é o mesmo usado para [2025](PILOTO_PARTICIPACAO_2025_CBF.md): `python -m unittest discover -s tests -p test_serie_a_2025_participation_crosscheck.py -q`. A conferência não altera elegibilidade para pontos, pesos ou ranking.
