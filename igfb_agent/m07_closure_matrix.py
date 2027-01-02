"""Local M07 readiness inventory, never a scoring or decision input."""
from collections import Counter

from .copa_do_brasil_semifinal_acceptance import load_accepted_copa_semifinals
from .copa_do_brasil_catalog_crosswalk import build_crosswalk
from .conmebol_mercosul_final_acceptance import load_accepted_conmebol_mercosul_finals
from .conmebol_mercosul_documentary import build_conmebol_mercosul
from .lower_division_descent_pilot import build_pilot
from .serie_c_descent_2009_acceptance import load_accepted_c_d_2009
from .serie_c_descent_2010_acceptance import load_accepted_c_d_2010
from .serie_c_descent_2011_acceptance import load_accepted_c_d_2011
from .serie_c_descent_2012_acceptance import load_accepted_c_d_2012
from .serie_b_context_1989_1990 import load_accepted_b_c_1989
from .serie_b_descent_1994_acceptance import load_accepted_b_c_1994
from .serie_b_descent_1995_acceptance import load_accepted_b_c_1995
from .serie_b_descent_1997_acceptance import load_accepted_b_c_1997
from .serie_b_descent_1998_acceptance import load_accepted_b_c_1998
from .serie_b_descent_2001_acceptance import load_accepted_b_c_2001
from .serie_b_descent_2002_acceptance import load_accepted_b_c_2002
from .serie_b_descent_2003_acceptance import load_accepted_b_c_2003
from .serie_b_descent_2004_acceptance import load_accepted_b_c_2004
from .serie_b_descent_2005_acceptance import load_accepted_b_c_2005
from .serie_b_descent_2006_acceptance import load_accepted_b_c_2006
from .serie_b_descent_2007_acceptance import load_accepted_b_c_2007
from .serie_b_descent_2008_acceptance import load_accepted_b_c_2008
from .serie_b_descent_2009_acceptance import load_accepted_b_c_2009
from .serie_b_descent_2010_acceptance import load_accepted_b_c_2010
from .serie_b_descent_2011_acceptance import load_accepted_b_c_2011
from .serie_b_descent_2012_acceptance import load_accepted_b_c_2012
from .serie_c_descent_2013_acceptance import load_accepted_c_d_2013
from .lower_descents_2013_2014_acceptance import load_accepted_b_c_2013_2014, load_accepted_c_d_2014
from .lower_descents_2016_2017_acceptance import load_accepted_b_c_2016_2017, load_accepted_c_d_2016_2017
from .lower_descents_2015_acceptance import load_accepted_b_c_2015, load_accepted_c_d_2015
from .m07_documentary_summary import build_summary
from .recopa_final_acceptance import load_accepted_recopa_finals
from .sul_americana_final_acceptance import load_accepted_sul_americana_finals
from .recopa_historical_documentary import build_historical_recopa
from .scoring import THROUGH_YEAR, WEIGHTS
from .serie_a_acceptance import load_accepted_champions
from .serie_b_descent_acceptance import load_accepted_b_c_2025
from .serie_b_descent_2018_acceptance import load_accepted_b_c_2018
from .serie_b_descent_2019_2021_acceptance import load_accepted_b_c_2019_2021
from .serie_b_descent_2022_2023_acceptance import load_accepted_b_c_2022_2023
from .serie_b_descent_2024_acceptance import load_accepted_b_c_2024
from .serie_c_descent_acceptance import load_accepted_c_d_2025
from .serie_c_descent_2018_acceptance import load_accepted_c_d_2018
from .serie_c_descent_2019_2021_acceptance import load_accepted_c_d_2019_2021
from .serie_c_descent_2022_2023_acceptance import load_accepted_c_d_2022_2023
from .serie_c_descent_2024_acceptance import load_accepted_c_d_2024
from .serie_a_descent_acceptance import load_accepted_recent_descents
from .serie_a_descent_2003_2006_acceptance import load_accepted_a_b_2003_2006
from .serie_a_descent_2001_2002_acceptance import load_accepted_a_b_2001_2002
from .serie_a_descent_1988_acceptance import load_accepted_a_b_1988
from .serie_a_descent_1989_acceptance import load_accepted_a_b_1989
from .serie_a_descent_1990_1991_acceptance import load_accepted_a_b_1990_1991
from .serie_a_descent_1993_acceptance import load_accepted_a_b_1993
from .serie_a_descent_1994_1995_acceptance import load_accepted_a_b_1994_1995
from .serie_a_descent_1997_acceptance import load_accepted_a_b_1997
from .serie_a_descent_1998_acceptance import load_accepted_a_b_1998
from .serie_a_descent_2007_acceptance import load_accepted_a_b_2007
from .serie_a_descent_2008_2009_acceptance import load_accepted_a_b_2008_2009
from .serie_a_descent_2010_2012_acceptance import load_accepted_a_b_2010_2012
from .serie_a_descent_2014_2017_acceptance import load_accepted_a_b_2014_2017
from .serie_a_descent_2018_acceptance import load_accepted_a_b_2018
from .serie_a_modern_placement_acceptance import load_accepted_modern_placements
from .serie_a_placement_1989_acceptance import load_accepted_1989_placements
from .serie_a_placement_1998_acceptance import load_accepted_1998_placements
from .serie_a_module_transition_1999_2001 import build_context as module_transition_2000
from .serie_a_relegation_cancellation_1996 import build_exception as relegation_cancellation_1996
from .supercopa_brasil_acceptance import load_accepted_supercopa_brasil
from .supercopa_brasil_documentary import build_supercopa_brasil
from .world_champion_acceptance import load_accepted_world_titles
from .world_champion_review import build_review as world_review


from .serie_a_historical_identity_bridge import verify_receipt as verify_historical_bridge
from .serie_a_modern_factual_acceptance import verify_receipt as verify_modern_presence


def build_matrix():
    copa_semis = load_accepted_copa_semifinals()
    doc = build_summary()
    w = world_review()
    wc = Counter(r["competition"] for r in load_accepted_world_titles())
    historical = doc["historical_participations"]
    bridge = verify_historical_bridge()
    modern_presence = verify_modern_presence()
    transitions = doc["transitions"]
    exception_1996 = relegation_cancellation_1996()
    context_2000 = module_transition_2000()
    recopa = build_historical_recopa()
    recopa_accepted = load_accepted_recopa_finals()
    sudamericana_accepted = load_accepted_sul_americana_finals()
    supercopa = build_supercopa_brasil()["editions"]
    old_cups_accepted = load_accepted_conmebol_mercosul_finals()
    b_c_accepted = load_accepted_b_c_1994() + load_accepted_b_c_1995() + load_accepted_b_c_1997() + load_accepted_b_c_1998() + load_accepted_b_c_2001() + load_accepted_b_c_2002() + load_accepted_b_c_2003() + load_accepted_b_c_2004() + load_accepted_b_c_2005() + load_accepted_b_c_2006() + load_accepted_b_c_2007() + load_accepted_b_c_2008() + load_accepted_b_c_2009() + load_accepted_b_c_2010() + load_accepted_b_c_2011() + load_accepted_b_c_2012() + load_accepted_b_c_2013_2014() + load_accepted_b_c_2015() + load_accepted_b_c_2016_2017() + load_accepted_b_c_2018() + load_accepted_b_c_2019_2021() + load_accepted_b_c_2022_2023() + load_accepted_b_c_2024() + load_accepted_b_c_2025()
    c_d_accepted = load_accepted_c_d_2009() + load_accepted_c_d_2010() + load_accepted_c_d_2011() + load_accepted_c_d_2012() + load_accepted_c_d_2013() + load_accepted_c_d_2014() + load_accepted_c_d_2015() + load_accepted_c_d_2016_2017() + load_accepted_c_d_2018() + load_accepted_c_d_2019_2021() + load_accepted_c_d_2022_2023() + load_accepted_c_d_2024() + load_accepted_c_d_2025()
    historical_descents_2001_2002 = load_accepted_a_b_2001_2002()
    historical_descents_1993 = load_accepted_a_b_1993()
    historical_descents_1988 = load_accepted_a_b_1988()
    historical_descents_1989 = load_accepted_a_b_1989()
    historical_descents_1990_1991 = load_accepted_a_b_1990_1991()
    historical_descents_1994_1995 = load_accepted_a_b_1994_1995()
    historical_descents_1997 = load_accepted_a_b_1997()
    historical_descents_1998 = load_accepted_a_b_1998()
    recent_descents_accepted = load_accepted_a_b_2003_2006() + load_accepted_a_b_2007() + load_accepted_a_b_2008_2009() + load_accepted_a_b_2010_2012() + load_accepted_a_b_2014_2017() + load_accepted_a_b_2018() + load_accepted_recent_descents()
    modern_placements_accepted = load_accepted_modern_placements()
    historical_1989_placements = load_accepted_1989_placements()
    historical_1998_placements = load_accepted_1998_placements()
    supercopa_accepted = load_accepted_supercopa_brasil()
    lower = Counter(r["origin"] for y in range(2019, 2026) for r in build_pilot(y))
    old_cups = build_conmebol_mercosul()["editions"]
    public_champions = len(load_accepted_champions())
    vice = doc["serie_a_runners_up_accepted_internal"]
    copa_ids = len(build_crosswalk())
    if public_champions != doc["public_baseline"]["approved_results"]:
        raise ValueError("A matriz não concorda com a linha de base pública")
    dossier = "DOSSIE_REVISAO_M07.md"
    world = "FILA_TITULOS_MUNDIAIS.md"
    identity_next = (
        f"Resolver {historical['unresolved']} lacunas e testar as {historical['identity_proposals']} propostas de identidade"
        if historical["unresolved"] else
        f"[Ponte histórica](AUDITORIA_ACERVO_IDENTIDADES_M07.md): {bridge['corroborated_links']} de {historical['identity_proposals']} propostas com vínculo por ocorrência; {bridge['remaining_proposals']} ainda requerem esse cruzamento; conferir elegibilidade à parte"
    )
    # Coverage is descriptive and can mix units, never a completion denominator.
    specs = {
        "world_classic": (f"{w['editions_checked_by_series']['classic_intercontinental']} edições pesquisadas, {wc['world_classic']} títulos brasileiros conferidos", "Aceite documental interno", "Manter o Mundial FIFA de 2000 separado; não há pontos aplicados.", world),
        "world_fifa_annual": (f"{w['editions_checked_by_series']['fifa_club_world_cup_annual']} edições pesquisadas, {wc['world_fifa_annual']} títulos brasileiros conferidos", "Aceite documental interno", "Não inferir regra para a Intercontinental moderna nem liberar pontuação.", world),
        "world_expanded": ("Mundial 2025 pesquisado, sem campeão brasileiro", "Contexto documentado; não é lacuna de campeão brasileiro", "Verificar a distinção de formato e preservar 2025 fora da Intercontinental moderna.", world),
        "libertadores": (f"{doc['libertadores']['finals_documented']} finais 1971–2025 e {doc['libertadores_semifinals']['ties_documented']} de 76 chaves do recorte 1988–2025; {doc['libertadores_semifinal_groups']['groups_documented']} de 34 grupos do recorte 1971–1987", f"{doc['libertadores']['accepted_internal_results']} resultados brasileiros de finais com aceite interno; 9 eliminações de grupos e 19 de chaves semifinais com aceite factual interno", "[Grupos 1971–1987](ACEITE_GRUPOS_SEMIFINAIS_LIBERTADORES_1971_1987.md): não duplicar os classificados. [Chaves 1988–2025](ACEITE_SEMIFINAIS_LIBERTADORES_1988_2025.md): 19 eliminações BR reproduzidas; 2025 sem eliminado BR, original RSSSF indisponível. Não contar contexto estrangeiro como resultado brasileiro nem presumir elegibilidade.", dossier),
        "brasileirao": (f"{public_champions} campeões, {vice} vices e {doc['crosschecked_placements']['positions_documented']+doc['crosschecked_placements_2018_2019']['positions_documented']+doc['crosschecked_placements_2015_2017']['positions_documented']+doc['crosschecked_placements_2012_2014']['positions_documented']+doc['crosschecked_placements_2003_2011']['positions_documented']} terceiros/quartos recentes", f"{public_champions} campeões públicos; {vice} vices, {len(modern_placements_accepted)} terceiros/quartos recentes e {len(historical_1989_placements)} de 1989 e {len(historical_1998_placements)} de 1998 com aceite interno", "[Inventário 1971–1993](REVISAO_COLOCACOES_SERIE_A_1971_1993.md) e [confronto CRFB](CONFRONTO_COLOCACOES_CRFB.md): 19 pares concordantes no confronto original; 1971 parcial. [1973–1974](REPLAY_COLOCACOES_SERIE_A_1973_1974.md): 134 registros de campanha; regra de 1973 não cobre o empate real e relato de 1974 aguardando fac-símile contemporâneo. [1975](REPLAY_SEMIFINALISTAS_SERIE_A_1975.md): tabela terminal recuperada, 57 registros de campanha, falta classificação pós-final de época ou regra CBD. [1977](REPLAY_SEMIFINALISTAS_SERIE_A_1977.md): 40 registros de campanha e identidade Operário-CG resolvida, falta classificação pós-final de época ou regra CBD. [1982](REPLAY_SEMIFINALISTAS_SERIE_A_1982.md): 32 jogos de campanha na Taça de Ouro, conflito CRFB e pleito contemporâneo sem decisão localizada; buscar Anexo I ou ato final. [1990](AUDITORIA_TERCEIRO_QUARTO_SERIE_A_1990.md), [1991](AUDITORIA_TERCEIRO_QUARTO_SERIE_A_1991.md), [1993](AUDITORIA_TERCEIRO_QUARTO_SERIE_A_1993.md) e [1994–1995](COMPLEMENTO_SERIE_A_1994_1995.md): recibos candidatos retomados dos PRs #299–302, CI sobre acervo e catálogo atuais; classificação original CBF pendente, diferença de gols em 1991 e derrotas em 1995 preservadas. Preservar candidatos sem promoção. Não transferir a regra de 1998 a outros anos; preservar a ressalva administrativa de 2016. [1989](ACEITE_TERCEIRO_QUARTO_SERIE_A_1989.md): regra, tabela pós-final e votos; art. 57 não localizado. [1998](ACEITE_TERCEIRO_QUARTO_SERIE_A_1998.md).", "ACEITE_TERCEIROS_QUARTOS_SERIE_A.md"),
        "copa_do_brasil": (f"{doc['copa_do_brasil']['finals_documented']} finais 1989–2025, {doc['copa_do_brasil_semifinals']['ties_documented']} chaves de 1989–2025", f"{doc['copa_do_brasil']['validated_internal_results']} finais e {len(copa_semis)} eliminações na semifinal com aceite interno", f"37 edições cobertas; {copa_ids} finais isoladas e cinco vínculos de semifinal escopados; finalistas já registrados, sem prêmio duplicado. [Semifinais](ACEITE_SEMIFINAIS_COPA_DO_BRASIL_1989_2025.md). Nenhum ponto publicado.", dossier),
        "sul_americana": (f"{len(doc['sul_americana_finals']['editions'])} finais ordinárias e {len(doc['sul_americana_exceptional_finals']['editions'])} edições excepcionais", f"{len(sudamericana_accepted)} resultados brasileiros com aceite interno", "Manter a decisão de 2012 e a atribuição sem final de 2016 separadas dos placares completos. Sem novos pontos.", "ACEITE_FINAIS_SUL_AMERICANA.md"),
        "conmebol_mercosul": (f"{len(old_cups)} finais, {sum(e['brazilian_results'] for e in old_cups)} resultados brasileiros", f"{len(old_cups_accepted)} resultados brasileiros com aceite interno", "1998/1999 permanecem separados por copa; Mercosul 2001 decidida em 2002. Sem novos pontos.", "ACEITE_COPA_CONMEBOL_MERCOSUL.md"),
        "recopa": (f"{len(doc['recopa_finals']['editions'])+len(recopa['played_editions'])+1} edições, uma sem final", f"{len(recopa_accepted)} resultados brasileiros com aceite interno", "Preservar 1991 sem vice e os jogos de 1998/1999 compartilhados com a Mercosul. Sem novos pontos.", "ACEITE_FINAIS_RECOPA.md"),
        "supercopa": (f"{sum(e['year']<=THROUGH_YEAR for e in supercopa)} edições no recorte; 2026 só consulta", f"{len(supercopa_accepted)} resultados da copa doméstica com aceite interno", "1990 preserva as partidas compartilhadas com a Libertadores; 2026 permanece apenas editorial. Sem novos pontos.", "ACEITE_SUPERCOPA_BRASIL.md"),
        "estadual": ("Vinte e sete competições no catálogo editorial; oitenta e uma edições estaduais (vinte e sete jurisdições, 2024–2026) com finais e posições oficiais para consulta; sem denominador de ranking", "Consulta editorial não equivale a aceite", "Distinguir candidatas pela jurisdição e pela edição; fechar escopo elegível antes de contar resultados. [Gauchão 2025–2026](GAUCHO_2025_2026_EDITORIAL.md) [SP/RJ/MG](ESTADUAIS_SP_RJ_MG_2025_2026_EDITORIAL.md) e [MG/BA/PA](ESTADUAIS_MG_BA_PA_2025_2026_EDITORIAL.md) e [CE](CEARENSE_2025_2026_EDITORIAL.md) e [PE](PERNAMBUCANO_2025_2026_EDITORIAL.md) e [RS/BA/PA 2024](ESTADUAIS_RS_BA_PA_2024_EDITORIAL.md) e [SP 2026 e identidades](IDENTIDADES_ESTADUAIS_2026_EDITORIAL.md) e [PR/SC 2024–2026 e RJ 2024](ESTADUAIS_PR_SC_RJ_2024_2026_EDITORIAL.md) e [SP/MG/PE/CE 2024](ESTADUAIS_SP_MG_PE_CE_2024_EDITORIAL.md) e [GO 2024–2026](GOIANO_2024_2026_EDITORIAL.md) e [AL 2024–2026](ALAGOANO_2024_2026_EDITORIAL.md) e [AM 2024–2026](AMAZONENSE_2024_2026_EDITORIAL.md) e [DF 2024–2026](CANDANGAO_2024_2026_EDITORIAL.md) e [MT 2024–2026](MATO_GROSSENSE_2024_2026_EDITORIAL.md) e [RN 2024–2026](POTIGUAR_2024_2026_EDITORIAL.md) e [SE 2024–2026](SERGIPANO_2024_2026_EDITORIAL.md) e [ES 2024–2026](CAPIXABAO_2024_2026_EDITORIAL.md) e [PB 2024–2026](PARAIBANO_2024_2026_EDITORIAL.md) e [PI 2024–2026](PIAUIENSE_2024_2026_EDITORIAL.md) e [MA 2024–2026](MARANHENSE_2024_2026_EDITORIAL.md) e [MS 2024–2026](SUL_MATO_GROSSENSE_2024_2026_EDITORIAL.md) e [AC 2024–2026](ACREANO_2024_2026_EDITORIAL.md) e [AP 2024–2026](AMAPAENSE_2024_2026_EDITORIAL.md) e [RO 2024–2026](RONDONIENSE_2024_2026_EDITORIAL.md) e [RR 2024–2026](RORAIMENSE_2024_2026_EDITORIAL.md) e [TO 2024–2026](TOCANTINENSE_2024_2026_EDITORIAL.md): resultados esportivos, sem pontos IGFB.", "../OBSERVATORY_CATALOG.md"),
        "serie_a_participation": (f"{modern_presence['accepted_internal_factual_presences']}/{doc['modern_participation_links']} presenças com aceite factual interno (2003–2025); {doc['crosschecked_participations']['occurrences']} também com tabela completa cruzada (2020–2025); {historical['candidates']} históricas ordinárias", "Aceite factual interno moderno; elegibilidade pendente", f"[Recibo moderno](serie-a-modern-factual-presence-470.json). {identity_next}; preservar contextos de 1987 e 2000.", dossier),
        "relegation_a_b": (f"{transitions['observed']} transições 2003–2025; {transitions['primary_rule_verified']} com regra primária da Série A (não é o mesmo conjunto do aceite); em 1996, {exception_1996['effective_descents']} descensos efetivos por cancelamento documentado; {len(context_2000['records'])} contextos excepcionais de 1999–2001 sem resultado ordinário", f"{len(recent_descents_accepted)} transições de 2003–2012 e 2014–2025, mais {len(historical_descents_1988)+len(historical_descents_1989)+len(historical_descents_1990_1991)+len(historical_descents_1993)+len(historical_descents_1994_1995)+len(historical_descents_1997)+len(historical_descents_1998)+len(historical_descents_2001_2002)} de 1988–1991, 1993–1995, 1997–1998 e 2001–2002, com aceite interno", "Preservar a ressalva de 2007: fatos corroborados pelo REC de destino, sem recuperar o REC de origem. Manter os quatro casos de 2013 na [trilha administrativa](REVISAO_ADMINISTRATIVA_SERIE_A_2013.md), com fontes primárias distintas para as sanções e sem homologar o descenso. [Cancelamento de 1996](DESCENSO_CANCELADO_SERIE_A_1996.md). A [transição 1999–2001](TRANSICAO_MODULOS_SERIE_A_1999_2001.md) não equipara módulos a divisões. [1988](ACEITE_DESCENSOS_A_B_1988.md), [1989](ACEITE_DESCENSOS_A_B_1989.md), [1990–1991](ACEITE_DESCENSOS_A_B_1990_1991.md), [1993](ACEITE_DESCENSOS_A_B_1993.md), [1994–1995](ACEITE_DESCENSOS_A_B_1994_1995.md), [1997](ACEITE_DESCENSOS_A_B_1997.md), [1998](ACEITE_DESCENSOS_A_B_1998.md), [2001–2002](ACEITE_DESCENSOS_A_B_2001_2002.md), [2008–2009](ACEITE_DESCENSOS_A_B_2008_2009.md), [2010–2012](ACEITE_DESCENSOS_A_B_2010_2012.md), [2014–2017](ACEITE_DESCENSOS_A_B_2014_2017.md), [2018](ACEITE_DESCENSOS_A_B_2018.md), [2019–2023](ACEITE_DESCENSOS_A_B_2019_2023.md). [2003–2006](ACEITE_DESCENSOS_A_B_2003_2006.md).", "ACEITE_DESCENSOS_A_B_2007.md"),
        "relegation_b_c": (f"{lower['B'] + 78} de 106 na Série B de 2001–2025; 11 de 11 em 1997–1998 e 3 em 1994–1995; 11 nominais confirmados em 1989 (lote parcial)", f"{len(b_c_accepted)-14} de 106 transições de 2001–2025 e 11 de 11 em 1997–1998 e 3 em 1994–1995 com aceite interno; mais {len(load_accepted_b_c_1989())} em 1989 (lote parcial)", "B1997–1998, B2001–2025 e C2009–2025: descensos factuais aceitos; [B1997](ACEITE_DESCENSOS_B_C_1997.md): cinco últimos, 100 jogos de origem e 60 de destino; três ausências sem causa afirmada. [B1994](ACEITE_DESCENSOS_B_C_1994.md): dois últimos, 120 jogos de origem, 24 de destino; 2 pontos/vitória na origem e 3 no destino. [B1995](ACEITE_DESCENSOS_B_C_1995.md): um descenso efetivo, Ponte retida; cinco saídas administrativas não contabilizadas. B1996: três quedas previstas e anuladas, zero efetivas; [B1998](ACEITE_DESCENSOS_B_C_1998.md): 120 jogos de origem e 120 de destino, seis clubes corroborados, sem homologar placares administrativos; [B2001](ACEITE_DESCENSOS_B_C_2001.md): quatro diretos, dois em repescagem, distinguir duas ausências de destino; [B2002](ACEITE_DESCENSOS_B_C_2002.md): seis descensos esportivos, 325 pares, 42 partidas de destino, corte por saldo; desistência Malutrom em contexto separado; [B2003](ACEITE_DESCENSOS_B_C_2003.md): dois descensos, 276 pares, nove deslocados sem rodada inferida, critérios CBF de destino reproduzidos; sanções não alteram corte; [B2004](ACEITE_DESCENSOS_B_C_2004.md): 276 jogos, seis descensos e sanção de Santo André, sem REC original; [B2005](ACEITE_DESCENSOS_B_C_2005.md): seis descensos da primeira fase em turno único, não extrapolar para as demais edições. [B2006](ACEITE_DESCENSOS_B_C_2006.md) com ofício CBF/FIFA de sanção, desempate e correção de placar; REC original não recuperado. [B2007](ACEITE_DESCENSOS_B_C_2007.md) com regra transcrita, FGF e originais RSSSF reconstruídos; REC original não recuperado. [B2008](ACEITE_DESCENSOS_B_C_2008.md) com REC transcrito e coleta CBF parcial, não tabela oficial completa. B/C2009 com REC de destino, originais de origem não recuperados. [C2009](ACEITE_DESCENSOS_C_D_2009.md). [B2009](ACEITE_DESCENSOS_B_C_2009.md). C2013 é a exceção de cinco clubes. [C2010](ACEITE_DESCENSOS_C_D_2010.md). [B2010](ACEITE_DESCENSOS_B_C_2010.md). [C2011](ACEITE_DESCENSOS_C_D_2011.md). [B2011](ACEITE_DESCENSOS_B_C_2011.md). [C2012](ACEITE_DESCENSOS_C_D_2012.md). [B2012](ACEITE_DESCENSOS_B_C_2012.md). [C2013](ACEITE_DESCENSOS_C_D_2013.md). [2013–2014](ACEITE_DESCENSOS_B_C_D_2013_2014.md). [2015](ACEITE_DESCENSOS_B_C_D_2015.md). [2016–2017](ACEITE_DESCENSOS_B_C_D_2016_2017.md). [B1992/1993](CONTEXTO_SERIE_B_1992_1993.md): sem divisão de destino em 1993, 224 jogos da fase inicial e zero descensos efetivos; seletiva para 1994 não é Série C. [B1999/2000](CONTEXTO_SERIE_B_1999_2000.md): 231 partidas, 22 campanhas exatas, cinco marcados presentes no Amarelo e Tuna Luso no Verde; sem equivalência entre módulos e divisões. [B1991/1992](CONTEXTO_SERIE_B_1991_1992.md): 448 jogos e 64 campanhas exatas, nenhuma marca de descenso; indicação, desistência e participação não bastam para afirmar queda. [B1990/1991](CONTEXTO_SERIE_B_1990_1991.md): 120 partidas e 24 campanhas exatas nos grupos; divergência Treze na tabela separada preservada; quatro marcados permaneceram no segundo nível. [B1989](ACEITE_DESCENSOS_B_C_1989.md): América-RJ, Bangu, CSA, Paysandu, América-PE, América-SP, Esportivo-MG, Lagarto EC, Colatina, Atlético-GO e Vila Nova nomeados por imprensa contemporânea e presentes na C1990; 12 outras presenças vinculadas são candidatos, não descensos automaticamente aceitos. [B1988/1989](CONTEXTO_SERIE_B_1988_1989.md): 198 jogos de grupos, 50/51 campanhas exatas; cinco nomes das listas nominais conflitantes retidos, Divisão de Acesso extinta, zero descensos efetivos. Verificar contextos anteriores, sem equiparar módulos; Série D inaugurada em 2009, não inferir C→D anterior. Não estender a exceção C2013. Não inferir acesso em 2018 da tabela de descenso. Manter empates e cadastros por evento. [2018](ACEITE_DESCENSOS_B_C_2018.md). [2022–2023](ACEITE_DESCENSOS_B_C_2022_2023.md), [2024](ACEITE_DESCENSOS_B_C_2024.md), [2025](ACEITE_DESCENSOS_B_C_2025.md).", "ACEITE_DESCENSOS_B_C_2019_2021.md"),
        "relegation_c_d": (f"{lower['C'] + 41} de 69 na Série C de 2009–2025", f"{len(c_d_accepted)} de 69 transições de 2009–2025 com aceite interno", "B1997–1998, B2001–2025 e C2009–2025: descensos factuais aceitos; [B1997](ACEITE_DESCENSOS_B_C_1997.md): cinco últimos, 100 jogos de origem e 60 de destino; três ausências sem causa afirmada. [B1994](ACEITE_DESCENSOS_B_C_1994.md): dois últimos, 120 jogos de origem, 24 de destino; 2 pontos/vitória na origem e 3 no destino. [B1995](ACEITE_DESCENSOS_B_C_1995.md): um descenso efetivo, Ponte retida; cinco saídas administrativas não contabilizadas. B1996: três quedas previstas e anuladas, zero efetivas; [B1998](ACEITE_DESCENSOS_B_C_1998.md): 120 jogos de origem e 120 de destino, seis clubes corroborados, sem homologar placares administrativos; [B2001](ACEITE_DESCENSOS_B_C_2001.md): quatro diretos, dois em repescagem, distinguir duas ausências de destino; [B2002](ACEITE_DESCENSOS_B_C_2002.md): seis descensos esportivos, 325 pares, 42 partidas de destino, corte por saldo; desistência Malutrom em contexto separado; [B2003](ACEITE_DESCENSOS_B_C_2003.md): dois descensos, 276 pares, nove deslocados sem rodada inferida, critérios CBF de destino reproduzidos; sanções não alteram corte; [B2004](ACEITE_DESCENSOS_B_C_2004.md): 276 jogos, seis descensos e sanção de Santo André, sem REC original; [B2005](ACEITE_DESCENSOS_B_C_2005.md): seis descensos da primeira fase em turno único, não extrapolar para as demais edições. [B2006](ACEITE_DESCENSOS_B_C_2006.md) com ofício CBF/FIFA de sanção, desempate e correção de placar; REC original não recuperado. [B2007](ACEITE_DESCENSOS_B_C_2007.md) com regra transcrita, FGF e originais RSSSF reconstruídos; REC original não recuperado. [B2008](ACEITE_DESCENSOS_B_C_2008.md) com REC transcrito e coleta CBF parcial, não tabela oficial completa. B/C2009 com REC de destino, originais de origem não recuperados. [C2009](ACEITE_DESCENSOS_C_D_2009.md). [B2009](ACEITE_DESCENSOS_B_C_2009.md). C2013 é a exceção de cinco clubes. [C2010](ACEITE_DESCENSOS_C_D_2010.md). [B2010](ACEITE_DESCENSOS_B_C_2010.md). [C2011](ACEITE_DESCENSOS_C_D_2011.md). [B2011](ACEITE_DESCENSOS_B_C_2011.md). [C2012](ACEITE_DESCENSOS_C_D_2012.md). [B2012](ACEITE_DESCENSOS_B_C_2012.md). [C2013](ACEITE_DESCENSOS_C_D_2013.md). [2013–2014](ACEITE_DESCENSOS_B_C_D_2013_2014.md). [2015](ACEITE_DESCENSOS_B_C_D_2015.md). [2016–2017](ACEITE_DESCENSOS_B_C_D_2016_2017.md). [B1992/1993](CONTEXTO_SERIE_B_1992_1993.md): sem divisão de destino em 1993, 224 jogos da fase inicial e zero descensos efetivos; seletiva para 1994 não é Série C. [B1999/2000](CONTEXTO_SERIE_B_1999_2000.md): 231 partidas, 22 campanhas exatas, cinco marcados presentes no Amarelo e Tuna Luso no Verde; sem equivalência entre módulos e divisões. [B1991/1992](CONTEXTO_SERIE_B_1991_1992.md): 448 jogos e 64 campanhas exatas, nenhuma marca de descenso; indicação, desistência e participação não bastam para afirmar queda. [B1990/1991](CONTEXTO_SERIE_B_1990_1991.md): 120 partidas e 24 campanhas exatas nos grupos; divergência Treze na tabela separada preservada; quatro marcados permaneceram no segundo nível. [B1989](ACEITE_DESCENSOS_B_C_1989.md): América-RJ, Bangu, CSA, Paysandu, América-PE, América-SP, Esportivo-MG, Lagarto EC, Colatina, Atlético-GO e Vila Nova nomeados por imprensa contemporânea e presentes na C1990; 12 outras presenças vinculadas são candidatos, não descensos automaticamente aceitos. [B1988/1989](CONTEXTO_SERIE_B_1988_1989.md): 198 jogos de grupos, 50/51 campanhas exatas; cinco nomes das listas nominais conflitantes retidos, Divisão de Acesso extinta, zero descensos efetivos. Verificar contextos anteriores, sem equiparar módulos; Série D inaugurada em 2009, não inferir C→D anterior. Não estender a exceção C2013. Preservar grupos da primeira fase e a distinção entre descenso e substituição de vaga. Não inferir cobertura anterior. [2018](ACEITE_DESCENSOS_C_D_2018.md). [2019–2021](ACEITE_DESCENSOS_C_D_2019_2021.md), [2022–2023](ACEITE_DESCENSOS_C_D_2022_2023.md), [2025](ACEITE_DESCENSOS_C_D_2025.md).", "ACEITE_DESCENSOS_C_D_2024.md"),
    }
    if set(specs) != set(WEIGHTS):
        raise ValueError("Famílias da matriz divergem das famílias de pontuação")
    return dict(scope="m07_readiness_only", ranking_authorized=False,
                families=[dict(id=k, outcomes=tuple(WEIGHTS[k]), coverage=v[0], state=v[1],
                               next_check=v[2], source=v[3]) for k,v in specs.items()])


def render_matrix(report):
    rows = "\n".join(
        f"| `{r['id']}` | {', '.join(r['outcomes'])} | {r['coverage']} | "
        f"{r['state']} | {r['next_check']} [Base]({r['source']}) |"
        for r in report["families"]
    )
    n = len(report["families"])
    m = sum(len(x["outcomes"]) for x in report["families"])
    return f"""# IGFB | Matriz de fechamento M07

Inventário reproduzível de **{n} famílias e {m} tipos de resultado** já previstos no motor. Não mede percentual de conclusão, não cria pesos e não alimenta a publicação. O recorte de pontuação termina em {THROUGH_YEAR}; consulta editorial pode ter anos posteriores.

| Família | Tipos de resultado | Evidência disponível | Estado do dado | Próxima verificação |
| --- | --- | --- | --- | --- |
{rows}

**Trilha para fechar:** reaproveitar os lotes com aceite interno, sem nova aprovação manual por registro, sempre que vínculo edição/clube/resultado, fontes e validações permitirem. Fechar as lacunas de formato, identidades e cobertura sem promover candidatos por inferência. Os 54 campeões da Série A na publicação não incluem os 54 vices aceitos internamente. Em 1987, reconhecimento oficial e convenção IGFB continuam em camadas distintas. Cobertura documental, aceite e autorização do ranking são etapas independentes. M07 e M08 continuam abertos.

Reprodução: `python -m igfb_agent.m07_closure_matrix`.
"""


if __name__ == "__main__":
    print(render_matrix(build_matrix()), end="")
