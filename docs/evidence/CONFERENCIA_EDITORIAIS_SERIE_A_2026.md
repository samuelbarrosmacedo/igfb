# Consulta da Série A 2026 | Conferência dos saldos de gols

A página de 2026 já lista 20 clubes. Na nova leitura da [tabela final da CBF](https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2026?doc=Tabela+Detalhada) em 12/12/2026, a ordem, os jogos, os clubes e os pontos coincidiram. Seis saldos do arquivo editorial estavam diferentes:

| Clube | Antes | Conforme a CBF |
| --- | ---: | ---: |
| Cruzeiro | +20 | +11 |
| Fluminense | +14 | +13 |
| Athletico-PR | +8 | +6 |
| Santos | +6 | +5 |
| Corinthians | +4 | +3 |
| Internacional | −4 | −8 |

O [recibo normalizado](serie-a-2026-classificacao-final-cbf.json) registra o hash do HTML e os dados tabulares das 20 equipes. O gerador valida gols marcados menos sofridos, 38 jogos por clube, 380 partidas no agregado e 1.011 gols marcados e sofridos. A ordem da fonte é preservada inclusive quando há igualdade de pontos, vitórias ou saldo. Os nomes visíveis e links dos clubes não mudam.

2026 é consulta editorial. O ranking continua vazio e sem autorização, as 54 aprovações públicas históricas não mudam e o recorte histórico de pontuação não é ampliado. Não houve envio de dados a terceiros ou cópia de escudos.

Reprodução da tabela: `python -m igfb_agent.editorial_standings`.
