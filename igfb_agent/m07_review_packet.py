"""Render the read-only M07 review packet from the documentary summary."""
from .conmebol_mercosul_documentary import CONMEBOL, build_conmebol_mercosul
from .m07_documentary_summary import build_summary
from .supercopa_brasil_documentary import build_supercopa_brasil
from .recopa_historical_documentary import build_historical_recopa


def render_packet(summary):
    if summary["scope"] != "m07_documentary_only":
        raise ValueError("Modo documental obrigatório")
    public = summary["public_baseline"]
    if public["ranking_authorized"] is not False or public["ranked_entries"] != 0:
        raise ValueError("Este roteiro não se aplica a um ranking autorizado")
    history = summary["historical_participations"]
    cross = summary["crosschecked_participations"]
    deferred = (f'As {cross["identity_proposals"]} restantes, referentes a {len(cross["proposed_club_ids"])} clubes, ficam separadas até formalizar seus vínculos de catálogo. Um vínculo ausente não invalida a evidência da participação.'
                if cross["identity_proposals"] else "Os vínculos de catálogo identificam os clubes; não estabelecem elegibilidade esportiva nem alteram a pontuação.")
    cross_rows = "\n".join(
        f"| {year} | {row['occurrences']} | {row['catalog_links']} | {row['identity_proposals']} |"
        for year, row in sorted(cross["by_year"].items(), key=lambda item: int(item[0]))
    )
    prior_placements, recent_placements = (
        summary[k] for k in ("crosschecked_placements_2018_2019", "crosschecked_placements")
    )
    early_placements = summary["crosschecked_placements_2015_2017"]
    archive_placements = summary["crosschecked_placements_2012_2014"]
    first_placements = summary["crosschecked_placements_2003_2011"]
    batches = (first_placements, archive_placements, early_placements, prior_placements, recent_placements)
    placement_editions = [row for batch in batches for row in batch["editions"]]
    placement_count = sum(batch["positions_documented"] for batch in batches)
    if (any(b["approved_results"] != 0 or b["ranking_authorized"] is not False
            or b["positions_documented"] != 2 * len(b["editions"]) for b in batches)
            or [row["year"] for row in placement_editions] != list(range(2003, 2026))):
        raise ValueError("O lote de colocações exige cobertura exata e estado documental")
    placement_rows = "\n".join(
        f"| {row['year']} | {row['third_club_id']} | {row['fourth_club_id']} |"
        for row in placement_editions
    )
    placement_sources = "\n".join(
        f"- {r['year']}: [CBF]({r['cbf_url']}) e [RSSSF]({r['rsssf_url']}); "
        f"SHA-256 do original RSSSF: `{r['rsssf_original_sha256']}`."
        for r in prior_placements["editions"]
    )
    early_sources = "\n".join(
        f"- {r['year']}: [{r['source_label']}]({r['source_url']}) e [RSSSF]({r['rsssf_url']}); "
        f"SHA-256 do original RSSSF: `{r['rsssf_original_sha256']}`."
        + (f" [{r['context'][0]}]({r['context'][1]})." if r["context"] else "")
        for r in first_placements["editions"] + archive_placements["editions"] + early_placements["editions"]
    )
    transitions = summary["transitions"]
    copa, lib = summary["copa_do_brasil"], summary["libertadores"]
    semifinals = summary["copa_do_brasil_semifinals"]
    if semifinals["approved_results"] != 0 or semifinals["ranking_authorized"] is not False:
        raise ValueError("Semifinais deste dossiê não têm autorização de pontuação")
    def score(pair):
        return f"{pair[0]}–{pair[1]}" if pair is not None else "não"
    def semifinal_sources(edition, tie):
        if 1989 <= edition["year"] <= 2001:
            a, *context = tie["archival_result_urls"]
            extra = f"[Contexto adicional]({context[0]}) · " if context else ""
            links = (f"[Registro de placares]({a}) · {extra}"
                     f"[RSSSF Brasil]({edition['independent_url']}) · "
                     f"[Semifinalistas na CBF]({edition['phase_participants_url']})")
            if tie.get("decision") == "away_goals":
                links += f" · [Aplicação do gol visitante]({edition['tiebreak_evidence_url']})"
            if edition["year"] == 1990 and tie.get("penalties"):
                links += f" · [Pênaltis no arquivo contemporâneo]({edition['tiebreak_evidence_url']})"
            if edition.get("isolated_identity", {}).get("id") == tie["eliminated"]:
                links += f" · [Identidade histórica]({edition['isolated_identity']['source_url']})"
            return links
        if edition["year"] == 2002:
            first, second = tie["archival_result_urls"]
            return (f"[Arquivo de placares]({first}) · [Confirmação adicional]({second}) · "
                    f"[RSSSF Brasil]({edition['independent_url']}) · "
                    f"[Semifinalistas na CBF]({edition['phase_participants_url']})")
        if edition["year"] == 2009:
            ida, *cards = tie["match_urls"]
            volta = cards[0] if cards else tie["return_club_archive_url"]
            label = "CBF: volta" if cards else "Arquivo oficial do Coritiba: volta"
            links = (f"[CBF: ida]({ida}) · [{label}]({volta}) · "
                     f"[RSSSF Brasil]({edition['independent_url']})")
            if tie.get("decision") == "away_goals":
                links += (f" · [Regra reproduzida em 2009]({edition['regulation_reproduction_url']})"
                          f" · [Aplicação no confronto]({edition['tiebreak_evidence_url']})")
            return links
        if edition.get("regulation_url"):
            ida, volta = tie["primary_urls"]
            return (f"[Fonte primária: ida]({ida}) · [Fonte primária: volta]({volta}) · "
                    f"[RSSSF Brasil]({edition['independent_url']}) · [Regulamento CBF]({edition['regulation_url']})")
        if edition.get("independent_url"):
            ida, volta = tie["match_urls"]
            links = f"[CBF: ida]({ida}) · [CBF: volta]({volta}) · [RSSSF Brasil]({edition['independent_url']})"
            if edition["year"] == 2008:
                if tie["phase_url"] == tie["penalty_evidence_url"]:
                    links += f" · [CBF: fase e pênaltis]({tie['phase_url']})"
                else:
                    links += (f" · [Clube: fase]({tie['phase_url']})"
                              f" · [Registro contemporâneo: pênaltis]({tie['penalty_evidence_url']})")
            if tie.get("decision") == "away_goals":
                links += (f" · [Regra reproduzida à época]({edition['regulation_reproduction_url']})"
                          f" · [Aplicação no confronto]({edition['tiebreak_evidence_url']})")
            if tie.get("penalties") is not None and edition.get("tiebreak_evidence_url"):
                links += f" · [Contexto do desempate]({edition['tiebreak_evidence_url']})"
            if edition.get("phase_confirmation_url"):
                links += f" · [Confirmação da fase pela CBF]({edition['phase_confirmation_url']})"
            if edition.get("isolated_identity", {}).get("id") == tie["eliminated"]:
                links += f" · [Identidade histórica]({edition['isolated_identity']['source_url']})"
            if edition.get("phase_participants_url"):
                links += f" · [Semifinalistas na CBF]({edition['phase_participants_url']})"
            return links
        main = [f"[CBF: fase]({edition['fixture_url']})", f"[CBF: resultado]({edition['result_url']})"]
        return " · ".join(main + [
            f"[{label}]({url})" for label, url in zip(("Ida", "Volta"), tie.get("match_urls", []))
        ])
    semifinal_rows = "\n".join(
        f"| {e['year']} | {t['winner']} | {t['eliminated']} | {score(t['first_leg'])} | "
        f"{score(t['return_leg'])} | {score(t['aggregate'])} | {score(t['penalties'])} | "
        f"{semifinal_sources(e, t)} |"
        for e in semifinals["editions"] for t in e["ties"]
    )
    lib_semis = summary["libertadores_semifinals"]
    if lib_semis["approved_results"] != 0 or lib_semis["ranking_authorized"] is not False:
        raise ValueError("Semifinais da Libertadores têm escopo somente documental")
    def label(club):
        if isinstance(club, dict) and "club_id" in club:
            name = {"gremio": "Grêmio", "flamengo": "Flamengo",
                    "guarani": "Guarani (Campinas)", "internacional": "Internacional",
                    "atletico_mg": "Atlético-MG", "cruzeiro": "Cruzeiro", "palmeiras": "Palmeiras",
                    "sao_paulo": "São Paulo", "botafogo": "Botafogo"}[club["club_id"]]
            return f"{name} ({club['country']})"
        return club if isinstance(club, str) else f"{club['name']} ({club['country']})"
    def lib_sources(edition, tie):
        links = [f"[Fonte {i}]({url})" for i, url in enumerate(tie["source_urls"], 1)]
        if edition.get("independent_url"):
            links.append(f"[RSSSF]({edition['independent_url']})")
        rule = tie.get("away_goals_tiebreak")
        if rule:
            links.append(f"[Regra de 2021]({rule['rule_url']})")
        return " · ".join(links)
    lib_semifinal_rows = "\n".join(
        f"| {e['year']} | {label(t['winner'])} | {label(t['eliminated'])} | "
        f"{score(t['first_leg'])} | {score(t['return_leg'])} | {score(t['aggregate'])} | "
        f"{score(t['penalties'])} | {lib_sources(e, t)} |"
        for e in lib_semis["editions"] for t in e["ties"]
    )
    groups = summary["libertadores_semifinal_groups"]
    if groups["approved_results"] != 0 or groups["ranking_authorized"] is not False:
        raise ValueError("Grupos semifinais têm escopo apenas documental")
    group_rows = "\n".join(
        f"| {edition['year']} / {g['group']} | {label(g['qualifier'])} | " +
        "; ".join(f"{label(x['club'])}: {x['points']} pts, saldo {x['gf'] - x['ga']:+d}"
                  for x in g["standings"]) + " | " + " · ".join(f"[Fonte {i}]({url})" for i, url in enumerate(g["source_urls"], 1)) + " |"
        for edition in groups["editions"] for g in edition["groups"]
    )
    sul = summary["sul_americana_finals"]
    if sul["approved_results"] != 0 or sul["ranking_authorized"] is not False:
        raise ValueError("Finais da Sul-Americana têm escopo somente documental")
    sul_rows = "\n".join(
        f"| {e['year']} | {e['winner']} | {e['runner_up']} | {score(e['score'])} | "
        f"{' / '.join(score(leg) for leg in e['legs']) if e['legs'] else 'jogo único'} | "
        f"{score(e['penalties'])} | {score(e['away_goals'])} | [Fonte primária]({e['source_url']}) |"
        for e in sul["editions"]
    )
    exc = summary["sul_americana_exceptional_finals"]
    if exc["approved_results"] != 0 or exc["ranking_authorized"] is not False:
        raise ValueError("As finais excepcionais têm escopo somente documental")
    interrupted, administrative = exc["editions"]
    if ((interrupted["year"], interrupted["resolution"]) != (2012, "interrupted_return_leg")
            or (administrative["year"], administrative["resolution"]) != (2016, "administrative_award_without_play")):
        raise ValueError("A edição e o tipo de cada exceção devem permanecer separados")
    completed_years = [e["year"] for e in sul["editions"]]
    coverage = completed_years + [interrupted["year"], administrative["year"]]
    if sorted(coverage) != list(range(2002, 2026)):
        raise ValueError("Cada edição de 2002 a 2025 exige um único registro")
    recopa = summary["recopa_finals"]
    if recopa["approved_results"] != 0 or recopa["ranking_authorized"] is not False:
        raise ValueError("A Recopa deste dossiê tem escopo somente documental")
    recopa_rows = "\n".join(
        f"| {e['year']} | {e['rsssf_label']} | {e['champion']} | {e['runner_up']} | "
        f"{score(e['first_leg'])}{' / ' + score(e['return_leg']) if e['return_leg'] is not None else ' (jogo único)'} | {score(e['aggregate'])} | "
        f"{score(e['penalties'])} | "
        + " · ".join(f"[Fonte {i}]({url})" for i, url in enumerate(e["sources"], 1)) + " |"
        for e in recopa["editions"]
    )
    historic_recopa = build_historical_recopa()
    historic_rows = "\n".join(
        f"| {e['afa_label']} | {e['rsssf_label']} | {e['played_year']} | "
        f"{e['champion']} | {e['runner_up']} | "
        f"{' / '.join(score(x) for x in e['legs'])} | {score(e['penalties'])} | [Fonte]({e['source']}) |"
        for e in historic_recopa["played_editions"]
    )
    recopa_award = historic_recopa["awarded_edition"]
    supercopa = build_supercopa_brasil()
    supercopa_rows = "\n".join(
        f"| {e['year']} | {e['champion']} | {e['runner_up']} | "
        f"{' / '.join(score(x) for x in e['legs'])} | {score(e['penalties'])} | [Fonte primária]({e['source']})"
        + (f" · [RSSSF]({e['corroboration']})" if e['corroboration'] else "") + " |"
        for e in supercopa["editions"]
    )
    old_cups = build_conmebol_mercosul()
    old_cup_rows = "\n".join(
        f"| {'CONMEBOL' if e['cup'] == CONMEBOL else 'Mercosul'} | {e['year']} | "
        f"{e['decided_year']} | {e['champion']} | {e['runner_up']} | "
        f"{' / '.join(score(x) for x in e['legs'])} | {score(e['penalties'])} | "
        + " · ".join(f"[Fonte {i}]({url})" for i, url in enumerate(e["primary"], 1))
        + f" · [RSSSF]({e['archive']}) |"
        for e in old_cups["editions"]
    )
    contextual = summary["separate_2000_module_context"]
    verde, amarelo = (summary["separate_1987_module_context"][k] for k in ("verde", "amarelo"))
    priority = sorted(history["by_year"].items(), key=lambda kv: (-kv[1]["unresolved"], int(kv[0])))[:5]
    gap_rows = "\n".join(
        f"| {year} | {data['candidates']} | {data['canonical_links']} | "
        f"{data['identity_proposals']} | {data['unresolved']} |" for year, data in priority
    )
    missing = ", ".join(str(y) for y in transitions["rule_years_pending"]) or "nenhum"
    return f"""# IGFB | Dossiê de revisão M07

Roteiro documental. Sua geração não homologa dados, não atribui notas e não libera o ranking.
Para reproduzir: `python -m igfb_agent.m07_review_packet`.

## Ponto de partida

A base publicada tem {public["datasets"]} conjuntos de dados e {public["approved_results"]}
resultados homologados, correspondentes ao lote de campeões sem controvérsia, excluída a edição de 1987.
O ranking permanece desautorizado e vazio. A cobertura de pesquisa abaixo não é cobertura de
dados homologados. Brasileiro a partir de 1971; torneios anteriores ficam fora do cálculo.

| Dimensão | Evidência disponível para revisão | O que exige decisão ou evidência |
| --- | --- | --- |
| Campeões da Série A | [Lote homologado](REVISAO_CAMPEOES_SERIE_A.md), sem estender a aprovação ao restante. | 1987 é tratado à parte: convenção metodológica Flamengo não equivale à atribuição oficial/legal a Sport. |
| Vices da Série A | {summary["serie_a_runners_up_reviewed"]} [resultados conferidos](FILA_VICES_SERIE_A.md), dos quais {summary["serie_a_runners_up_accepted_internal"]} com aceite documental interno reproduzido. | 1987 segue separado. A cobertura interna não altera a base pública, a pontuação ou o ranking. |
| Participação ordinária | {summary["modern_participation_links"]} vínculos modernos e {history["candidates"]} ocorrências históricas: {history["canonical_links"]} vínculos existentes, {history["identity_proposals"]} propostas, {history["unresolved"]} em aberto. | Validar identidades e elegibilidade; não converter vínculos nem propostas em participações homologadas. |
| [Descensos Série A → B](PILOTO_DESCENSO_2006_2007.md) | {transitions["primary_next_tier_presence"]}/{transitions["observed"]} presenças seguintes com fonte primária; {transitions["primary_rule_verified"]} casos com regulamento original da A, {transitions["rule_corroborated_only_by_next_tier_regulation"]} corroborados somente pelo regulamento da B seguinte. | Regulamento original da A ainda pendente: {missing}. Decidir os casos administrativos e a regra da penalidade separadamente. |
| [Copa do Brasil](FILA_FINAIS_COPA_DO_BRASIL.md) | {copa["validated_internal_finals"]} finais e {copa["validated_internal_results"]} resultados validados internamente (1989–2025). São {copa["finals_with_catalog_ids"]} finais com IDs de catálogo para ambos os clubes e {copa["finals_with_internal_identity"]} finais do lote separado com [vínculos editoriais verificados](COPA_DO_BRASIL_FINAIS_HISTORICAS_IDENTIDADES_PENDENTES.md). | Os vínculos não promovem resultado ao ranking. Nenhuma pontuação ou publicação de ranking autorizada. |
| [Libertadores](LIBERTADORES_FINAIS_1971_1980.md) | {lib["finals_documented"]} finais no acervo e {lib["accepted_internal_results"]} resultados de clubes brasileiros com aceite interno reproduzido ({lib["accepted_internal_outcomes"]["champion"]} campeões e {lib["accepted_internal_outcomes"]["runner_up"]} vices). | O total de finais no acervo não equivale ao total de clubes brasileiros. Sem publicação, pontos ou mudança de ranking. |

## Semifinais da Copa do Brasil

{semifinals["ties_documented"]}/{2 * len(semifinals["editions"])} chaves documentadas de {semifinals["editions"][0]["year"]} a {semifinals["editions"][-1]["year"]}. Cada placar é orientado **classificado × eliminado**, independentemente do mando. Pênaltis não entram no agregado. A lista de classificados confere com as finais já validadas. Em 1989–1994, nove chaves foram decididas no agregado, duas pelo gol visitante (Sport em 1989 e Grêmio em 1993) e uma nos pênaltis (Goiás, 3–1 em 1990). Náutico Capibaribe e Linhares Esporte Clube ficam como identidades documentais da edição; o Linhares Futebol Clube atual não é a mesma entidade. Divergências de datas da chave de 1994 não são usadas para inferir mando: a ida foi em Fortaleza e a volta em Linhares. Em 1995–1997, quatro chaves foram decididas no agregado. Grêmio (1995) e Cruzeiro (1996) avançaram por gol visitante contra o Flamengo, em chaves distintas. Em 1998–2001, seis chaves foram decididas no agregado. Palmeiras avançou pelo gol visitante após 3–3 contra o Santos em 1998; Botafogo avançou por 4–2 nos pênaltis após 2–2 contra o Palmeiras em 1999. Ponte Preta de Campinas permanece isolada documentalmente na edição de 2001. Em 2002–2004, os seis confrontos foram decididos pelo agregado. Para 2002, o dossiê usa retrospecto da CBF, placares contemporâneos e arquivo independente; não trata esses links como fichas de jogo. Em 2004, o 15 de Novembro de Campo Bom permanece uma identidade documental isolada e mandou a volta no Olímpico, em Porto Alegre. Em 2005–2007, cinco confrontos foram decididos pelo agregado. O Figueirense avançou pelo gol visitante em 2007, após 3–3 no agregado. Paulista de Jundiaí e Figueirense foram conferidos com as finais documentais já aceitas; Ipatinga fica como identidade histórica isolada, sem equivalência com a SAF. Em 2006, a classificação do Vasco é confirmada pelas duas fichas e pela final; um retrospecto posterior da CBF inverte o classificado no texto. Em 2008, Corinthians e Sport avançaram por 5–4 nos pênaltis, com gols visitantes iguais em cada chave. Na ida Botafogo–Corinthians, a ficha CBF e a imprensa contemporânea registram 20/05, enquanto o RSSSF indica 21/05; os placares e o desfecho coincidem. Em 2009, o Corinthians avançou pelo gol visitante após 1–1 no agregado; o Internacional avançou por 3–2 no agregado. A ficha de volta do Coritiba é do arquivo oficial do clube. As oito chaves de 2010 a 2013 foram decididas no agregado. As fichas de 2010 não rotulam a fase; o retrospecto da CBF, seu levantamento de semifinalistas e o arquivo independente suprem essa lacuna. A ficha Avaí–Vasco não exibe a fase; o retrospecto oficial da CBF confirma a semifinal. No Palmeiras–Fluminense de 2015, cada time marcou um gol fora; a volta foi 2–1 e a disputa de pênaltis, 4–1. Em 2016 e 2017, os regulamentos previam gols fora antes dos pênaltis, com exceções; nenhuma destas quatro chaves foi decidida por esse critério. Na volta do Cruzeiro–Grêmio de 2017, a súmula registra 1–0 e 3–2 nos pênaltis, separadamente.

| Edição | Classificado | Eliminado | Ida | Volta | Agregado | Pênaltis | Fontes |
| --- | --- | --- | --- | --- | --- | --- | --- |
{semifinal_rows}

As dez eliminações não duplicam os finalistas nem atribuem pontos. As fontes CBF são citadas, sem espelhar o HTML. Edições anteriores a 2021 não foram avaliadas neste lote.

## Semifinais da Libertadores

{lib_semis["ties_documented"]} de 76 chaves de mata-mata documentadas; o recorte de mata-mata cobre 1988–2025. A leitura estrutural da [RSSSF](https://www.rsssf.org/sacups/copalib.html) separa 76 chaves (1988–2025) de 34 grupos semifinais (1971–1987). Ela define o que falta revisar, mas não valida resultados por si só. São {lib_semis["brazilian_eliminations_documented"]} eliminações brasileiras. Em 2024 e 2025, os quatro clubes eliminados eram estrangeiros. As chaves reconciliam com os finalistas já documentados. Em 1988, o Nacional de Montevidéu é uruguaio. Em 1989, o Olimpia eliminou o Internacional por 5–3 nos pênaltis. Em 1990, Olimpia e Barcelona SC avançaram por 2–1 e 4–3 nos pênaltis. A ida de Olimpia–Atlético Nacional segue o RSSSF e o relato paraguaio (2–1 para o Olimpia), não o 1–0 que um retrospecto de El Tiempo atribuiu ao Nacional. Em 1991, os arquivos contemporâneos La Época e El Tiempo confirmam as chaves de Colo-Colo e Olimpia. Em 1992, Newell’s avançou por 11–10 nos pênaltis após dois empates, resultado distinto do desempate da final. Em 1994, São Paulo avançou por 4–3 nos pênaltis contra o Olimpia e Vélez por 5–4 contra o Junior; o 5–3 pertence à final. Em 1995, 1997 e 1998, a revista da CONMEBOL e a cobertura dos confrontos permitem separar os desempates da semifinal: Atlético Nacional por 8–7, Cruzeiro por 4–1 e Barcelona SC por 4–3 nos pênaltis. A revista confirma 3–2 para o Colo Colo na volta de 1997, ao contrário da inversão em retrospecto posterior. Barcelona SC é o mesmo clube equatoriano referido como Barcelona de Guayaquil em 2017. Em 1999, o placar da volta de Deportivo Cali–Cerro Porteño é 2–3: o relato contemporâneo do Diário do Grande ABC, o placar na íntegra preservada pelo Footballia e o RSSSF concordam; o Diário da Manhã publicou 2–4, que não foi usado. Em 2000, 2001 e 2002, Palmeiras–Corinthians, Boca–Palmeiras e Olimpia–Grêmio avançaram por 5–4, 3–2 e 5–4 nos pênaltis, respectivamente; são resultados de semifinais, não das finais. Em 2003, o América eliminado pelo Boca era o de Cali; a ida e a volta foram registradas pela Reuters em cobertura contemporânea. Em 2004, a AFA confirma 5–4 nos pênaltis de Boca–River depois do 2–2 no agregado. Esse desfecho não usa a regra de gols fora de outras edições. Em 2005, a semifinal Athletico–Chivas está em cobertura direta; em 2006, Chivas–São Paulo e Libertad–Internacional estão nos arquivos dos clubes. Em 2007, Grêmio avançou pelo gol visitante contra o Santos após 3–3; em 2008, LDU avançou pelo mesmo critério no 1–1 contra o América mexicano, com mando da volta; em 2010, Internacional avançou no 2–2 contra o São Paulo. Os relatos dessas chaves documentam a aplicação do critério sem substituir o regulamento. Em 2009, o Nacional eliminado pelo Estudiantes é o de Montevidéu; não é o Nacional paraguaio de 2014. Em 2011, Peñarol avançou com um gol fora após 2–2 no agregado, conforme o relato do Vélez e a regra da edição reproduzida à época pela Folha. Em 2012, a cobertura direta do ge e da Cooperativa confirma placares sem equivaler a súmula. Em 2013, Atlético-MG passou por 3–2 nos pênaltis contra o Newell’s, não os 4–3 da final. O Nacional de 2014 é paraguaio, não uruguaio. Em 2015, a ida Internacional–Tigres foi conferida na cobertura direta do ge, não em uma súmula oficial; a volta está no canal oficial da CONMEBOL. Em 2016, Independiente del Valle–Boca é contexto integralmente estrangeiro. Em 2017, Lanús–River é contexto integralmente estrangeiro. Em 2018, River eliminou o Grêmio por gols fora no agregado de 2–2, conforme o art. 29 do regulamento da edição, sem confundir o critério esportivo com eventuais decisões disciplinares. Em 2019, River–Boca é contexto integralmente estrangeiro; em 2020, as semifinais foram jogadas em janeiro de 2021, sem mudar o ano da edição. Clubes estrangeiros são contexto e não recebem ID nem resultado no IGFB.

| Edição | Classificado | Eliminado | Ida | Volta | Agregado | Pênaltis | Fontes |
| --- | --- | --- | --- | --- | --- | --- | --- |
{lib_semifinal_rows}

O placar segue a ordem classificado × eliminado. Em 2021, o Palmeiras avançou pelo gol fora: venceu o desempate por 1–0 após 1–1 no agregado, sem pênaltis. Esse critério pertence ao manual daquela edição, não à pontuação do IGFB. Não confundir o Boca–Palmeiras de 2023 com 2000 ou 2001; o relato da CONMEBOL identifica a competição e a edição. Não há novos pontos, homologação esportiva nem cobertura de edições anteriores neste lote.

### Grupos semifinais da Libertadores (1971–1987)

{groups["groups_documented"]} de {groups["groups_expected"]} grupos conferidos em trilha separada, com {groups["matches_documented"]} resultados de jogos de grupo recontados (incluindo {groups["interrupted_scores_upheld"]} partida interrompida com placar mantido), {groups["playoffs_documented"]} desempates fora das tabelas e os classificados reconciliados com as finais de 1971 a 1987. Não são chaves de mata-mata. Os originais de [1971](rsssf-libertadores-grupos-semifinais-1971.bin) e [1972](rsssf-libertadores-grupos-semifinais-1972.bin) são de Pablo Ciullini e Karel Stokkermans / RSSSF, com José Luis Pierrend em 1971; o de [1973](rsssf-libertadores-grupos-semifinais-1973.bin) é de Pablo Ciullini e Martin Harris / RSSSF. A recontagem de [1974](rsssf-libertadores-grupos-semifinais-1974.bin), [1975](rsssf-libertadores-grupos-semifinais-1975.bin), [1976](rsssf-libertadores-grupos-semifinais-1976.bin), [1977](rsssf-libertadores-grupos-semifinais-1977.bin), [1978](rsssf-libertadores-grupos-semifinais-1978.bin), [1979](rsssf-libertadores-grupos-semifinais-1979.bin), [1980](rsssf-libertadores-grupos-semifinais-1980.bin), [1981](rsssf-libertadores-grupos-semifinais-1981.bin), [1982](rsssf-libertadores-grupos-semifinais-1982.bin), [1983](rsssf-libertadores-grupos-semifinais-1983.bin) e [1984](rsssf-libertadores-grupos-semifinais-1984.bin) usa os originais de John Beuker e Pablo Ciullini / RSSSF. Em 1972, o 1–0 de Independiente sobre Barcelona SC foi mantido após a interrupção, não um jogo completo nem um placar presumido. Universitario avançou pelo saldo num grupo em que todos tiveram quatro pontos. Em 1975, Independiente passou pelo saldo com os três clubes empatados em pontos, sem jogo extra. Em 1976, River Plate venceu o Independiente por 1–0 no jogo extra. Em 1977, a Portuguesa do grupo do Cruzeiro era o clube venezuelano de Acarigua. Em 1979, Boca Juniors e Independiente empataram em pontos, e o Boca passou por vencer o jogo extra por 1–0 após prorrogação, não pelo saldo. Em 1980, duas anotações sobre a sede das partidas não alteram os resultados. Em 1984, Universidad Católica–Nacional não foi disputado; o 0–0 de Grêmio–Flamengo foi jogo extra, com classificação do Grêmio pelo saldo da fase (+9 contra +2). Em 1983, Atlético San Cristóbal era distinto do Deportivo Táchira. O lote seguinte usa os originais da RSSSF de Pablo Ciullini e Karel Stokkermans, com John Beuker no acervo de 1986: [1985](rsssf-libertadores-grupos-semifinais-1985.bin), [1986](rsssf-libertadores-grupos-semifinais-1986.bin) e [1987](rsssf-libertadores-grupos-semifinais-1987.bin). Em 1986, River e Argentinos empataram em pontos; só após o 0–0 no desempate, com prorrogação, valeu o saldo do grupo (+4 contra +2). As fontes divergem na data desse jogo e nenhuma data é imputada. Em 1987, América de Cali passou pelo saldo (+6 contra +5 do Cobreloa), e Peñarol pelos pontos. Não se aplica essa regra aos outros anos sem conferir a documentação da edição.

| Edição / grupo | Classificado | Tabela recontada | Fonte complementar |
| --- | --- | --- | --- |
{group_rows}

## Finais da Copa Sul-Americana

Cobertura documental de {len(coverage)}/24 edições de 2002 a 2025: {len(completed_years)} finais disputadas até o fim e dois casos excepcionais abaixo. São {sul["brazilian_results_documented"]} resultados de clubes brasileiros; Ponte Preta ainda tem apenas identificação documental, fora do catálogo público. A fonte histórica é o [acervo da RSSSF](https://rsssf.org/sacups/sudamcup.html), preparado por Karel Stokkermans e [preservado com atribuição](rsssf-sul-americana-finais.bin). O placar da partida única ou o agregado da ida e volta fica separado dos pênaltis, sempre orientado campeão × vice. A final da edição de 2020 foi disputada em janeiro de 2021. Clubes estrangeiros aparecem apenas como contexto.

| Edição | Campeão | Vice | Placar ou agregado | Ida / volta | Pênaltis | Gols fora | Evidência |
| --- | --- | --- | --- | --- | --- | --- | --- |
{sul_rows}

Em 2005, o placar de ida segue o Boca Juniors e o acervo histórico (1–1); o retrospecto da [AFA](https://www.afa.com.ar/a/posts/todos-los-campeones-argentinos-de-la-copa-sudamericana-) diverge nessa linha. Em 2007, o Arsenal foi campeão com 4–4 no agregado e 3–2 em gols fora; não houve pênaltis. O desempate está restrito àquela edição.

Este lote não homologa resultados públicos nem altera pontos. Os casos históricos abaixo não entram nessa contagem de partidas completas.

### Finais excepcionais: 2012 e 2016

- **2012:** São Paulo campeão diante do Tigre. Ida {score(interrupted["first_leg_score"])}; a volta foi encerrada com {score(interrupted["observed_return_leg_score"])} no placar, sem segundo tempo. O marcador observado não vira uma partida íntegra. [São Paulo]({interrupted["sources"][0]}) · [CONMEBOL]({interrupted["sources"][1]}).
- **2016:** Chapecoense campeã por atribuição da CONMEBOL, a pedido do Atlético Nacional. A final não foi disputada: não há placar nem resultado esportivo imputado à outra equipe. [CONMEBOL]({administrative["sources"][0]}).

São registros documentais. Não mudam elegibilidade, pontuação ou ranking.

## Finais da Recopa Sul-Americana

{len(recopa["editions"])}/23 edições no recorte moderno 2003–2025, com {len(recopa["brazilian_results"])} resultados brasileiros internos. A edição segue a denominação dos clubes ou da CONMEBOL. A [RSSSF]({recopa["rsssf"]}) usa o ciclo de classificação como rótulo neste recorte. Isso não constitui uma regra para os anos antigos. Os placares seguem a ordem campeão × vice, com pênaltis fora do agregado. A RSSSF complementa os placares das fontes primárias. Algumas finais não tiveram clube brasileiro. Em 2003 e 2004 houve jogo único; o empate de 2004 foi decidido por pênaltis. Em 2013, as notícias do São Paulo confirmam que o vice foi o São Paulo FC do Brasil, apesar do país incorreto no histórico da AFA. A Chapecoense foi vice da Recopa em 2017, disputada em campo, distinta da Sul-Americana de 2016.

| Edição | Rótulo RSSSF | Campeão | Vice | Ida / volta | Agregado | Pênaltis | Fontes primárias |
| --- | --- | --- | --- | --- | --- | --- | --- |
{recopa_rows}

O torneio disputado em 2026 não integra este lote, ainda que apareça com rótulo RSSSF 2025. Clubes estrangeiros aparecem só como contexto. O lote não altera resultados homologados, pontos ou ranking.

### Primeiro ciclo da Recopa

{len(historic_recopa["played_editions"])} finais disputadas e uma edição sem jogo. O ano da [AFA]({historic_recopa["afa"]}), o rótulo de ciclo da [RSSSF]({historic_recopa["rsssf"]}) e o ano em que os jogos ocorreram são campos separados. Esta tabela é documental e não escolhe um ano para a pontuação.

| Edição na AFA | Ciclo na RSSSF | Ano de jogo | Campeão | Vice | Jogos (campeão × vice) | Pênaltis | Fonte primária |
| --- | --- | --- | --- | --- | --- | --- | --- |
{historic_rows}

- **Olimpia:** edição {recopa_award["afa_label"]} na AFA e ciclo {recopa_award["rsssf_label"]} na RSSSF. O título decorreu da conquista dos dois torneios classificatórios; sem final, placar ou vice.
- **São Paulo × Cruzeiro:** um jogo de 1993 também valeu pelo Brasileirão, segundo o São Paulo. Não são duas partidas físicas. O placar continua separado da disputa por pênaltis.
- **Cruzeiro × River:** a edição rotulada 1998 na AFA e 1997 na RSSSF foi disputada em 1999; a RSSSF registra os jogos também na Mercosul. Não registrar outro título por essa diferença. O hiato é tratado na convenção de cada fonte, sem inventar edições sem jogo.

## Finais da Supercopa do Brasil masculina

{len(supercopa["editions"])}/9 edições documentadas até 2026 (1990, 1991 e 2020–2026). A [CBF]({supercopa["history"]}) registra a mudança de nome para Supercopa Rei em 2024. Não é a Recopa nem a Supercopa continental. Em 1990, os dois jogos também valeram pela fase de grupos da Libertadores: são dois jogos compartilhados, não quatro partidas distintas nem uma final continental. Placar em ordem campeão × vice; pênaltis separados. Escopo documental, sem inclusão no ranking.

| Edição | Campeão | Vice | Jogos | Pênaltis | Evidência |
| --- | --- | --- | --- | --- | --- |
{supercopa_rows}

## Finais da Copa CONMEBOL e da Copa Mercosul

{len(old_cups["editions"])}/12 edições (oito CONMEBOL, quatro Mercosul), com {sum(e["brazilian_results"] for e in old_cups["editions"])} resultados brasileiros documentados. Os torneios têm identificadores distintos, inclusive em 1998 e 1999, e não se confundem com Merconorte, Recopa ou Sul-Americana. Placar em ordem campeão × vice. As edições 1998 e 2000 da Mercosul tiveram terceiro jogo decisivo; a edição 2001 terminou em janeiro de 2002. Pênaltis fora do placar. A RSSSF complementa as fontes primárias por edição, com atribuição a Karel Stokkermans. Escopo documental, sem mudança no ranking.

| Copa | Edição | Ano da decisão | Campeão | Vice | Jogos | Pênaltis | Evidência |
| --- | --- | --- | --- | --- | --- | --- | --- |
{old_cup_rows}

## Terceiro e quarto lugares da Série A

{placement_count}/46 colocações conferidas no recorte de 2003 a 2025. Os nomes são IDs do catálogo. O [registro factual reproduzível](colocacoes-documentais-serie-a-2003-2025.json) inclui a procedência de cada edição e confere que nenhum terceiro ou quarto coincide com o campeão ou o vice. De 2020 a 2025, foram cruzadas as tabelas finais completas; o [registro factual de presenças](presencas-documentais-serie-a-2020-2025.json) lista as fontes por edição. De 2018 a 2019, foram cruzadas apenas as duas linhas de interesse, com sete campos numéricos além da posição. Os hashes identificam fontes, não aprovações esportivas.

| Temporada | 3º lugar na tabela final | 4º lugar na tabela final |
| --- | --- | --- |
{placement_rows}

Fontes dos lotes de 2003–2017:
{early_sources}

Em 2003, os 74 pontos do São Caetano incluem três pontos atribuídos administrativamente após a partida contra o Paysandu; a linha publicada não é reconstruída apenas por vitórias e empates. Em 2007, as duas fontes preservam Flamengo em 3º e Fluminense em 4º com os mesmos 61 pontos.

Em 2014, Internacional e Corinthians fecharam com 69 pontos; a ordem publicada é Internacional em 3º (21 vitórias) e Corinthians em 4º (19).

Em 2016, as fontes concordam no 4º lugar e nos 62 pontos do Atlético-MG. A RSSSF conta 37 partidas disputadas e 50 gols sofridos. A FGF conta 38 registros e 53 gols sofridos incluindo o W.O. duplo com a Chapecoense. A partida não foi jogada. As duas linhas ficam separadas.

Fontes do lote de 2018–2019:
{placement_sources}

Em 2019, a análise do arquivo RSSSF fica restrita à tabela final da Série A: o mesmo documento também inclui Série B e tabelas parciais.

O denominador cobre as 23 edições de 2003 a 2025. O recorte de 1971 a 2002 fica fora deste lote, com formatos e situações administrativas a examinar por edição. As auditorias de [1994 a 1996](AUDITORIA_TERCEIRO_QUARTO_SERIE_A_1994_1996.md), [1997 a 1999](AUDITORIA_TERCEIRO_QUARTO_SERIE_A_1997_1999.md) e [2000 a 2002](AUDITORIA_TERCEIRO_QUARTO_SERIE_A_2000_2002.md) distinguem fase alcançada, classificação para a Libertadores e ordem final da edição. Contextos especiais e decisões administrativas devem ser tratados antes de estender o lote. Nenhuma colocação desta tabela entrou na pontuação.

As 44 ocorrências de 1980 têm vínculo ou proposta após o [fechamento da Taça de Ouro](PILOTO_PARTICIPACOES_SERIE_A_1980.md#fechamento-de-identidade); outras cinco de 1982 foram cruzadas nos [grupos G e H](IDENTIDADES_SERIE_A_1982_GRUPOS_G_H.md). As 54 ocorrências únicas de 1976 têm identidade existente ou proposta, após cruzar as [agendas e partidas documentadas](VINCULOS_HISTORICOS_1975_1976.md#fechamento-das-identidades-de-1976) com a imprensa contemporânea. As 48 ocorrências de 1986 foram conferidas no [dossiê de ingressos](IDENTIDADES_SERIE_A_1986_INGRESSOS.md), separando os quatro clubes que avançaram do paralelo. A [revisão de 1985](PILOTO_PARTICIPACOES_SERIE_A_1985.md#fechamento-de-identidade) também identificou as 44 ocorrências e preservou a rota do Uberlândia pela Taça CBF. Encerradas também as lacunas documentais de [1982](IDENTIDADES_SERIE_A_1982_GRUPOS_G_H.md#fechamento-da-edição) e de [1993 e 1995](IDENTIDADES_SERIE_A_1993_1995.md). Nenhum vínculo altera elegibilidade.

## Fila finita de participação ordinária: 2020–2025

Conferência documental: {cross["occurrences"]} ocorrências clube-temporada em {len(cross["by_year"])} tabelas finais ([2020](PILOTO_PARTICIPACAO_2020_CBF.md), [2021](PILOTO_PARTICIPACAO_2021_CBF_RSSSF.md), [2022–2023](PILOTO_PARTICIPACAO_2022_2023_CBF.md), [2024](PILOTO_PARTICIPACAO_2024_CBF.md) e [2025](PILOTO_PARTICIPACAO_2025_CBF.md)). A concordância entre CBF e RSSSF comprova a presença na edição, não altera o aceite de elegibilidade.

| Temporada | Presenças conferidas | Vínculos no catálogo | Identidades propostas |
| --- | ---: | ---: | ---: |
{cross_rows}

{cross["catalog_links"]} ocorrências já têm vínculo no catálogo e podem seguir para a checagem dos critérios de elegibilidade vigentes. {deferred} Nenhuma linha desta fila altera pontos, trata automaticamente descenso ou autoriza publicação.

O [registro factual versionado](presencas-documentais-serie-a-2020-2025.json) identifica somente os pares edição/clube e os dois documentos confrontados por edição. SHA-256 distingue bytes originais do acervo de transcrições versionadas. Para reproduzir: `python -m igfb_agent.serie_a_documentary_crosscheck`. O registro não inclui elegibilidade decidida, homologação esportiva nem pontuação.

## Contextos que ficam fora da participação ordinária

- [1987](PILOTO_CONTEXTO_MODULOS_1987.md): Verde, {verde["played_clubs"]} clubes e {verde["first_stage_matches"]} jogos na fase inicial; Amarelo, {amarelo["played_clubs"]} e {amarelo["first_stage_matches"]}. Não equiparar presença modular a participação ordinária.
- [2000](PILOTO_COPA_JOAO_HAVELANGE_2000.md): Azul, {contextual["blue_clubs"]} clubes e {contextual["blue_matches"]} jogos; {contextual["round_of_16_clubs"]} nas oitavas gerais, {contextual["distinct_clubs_in_both_scopes"]} distintos nos dois recortes. Não somar membros e classificados como se fossem a mesma lista.

## Fila de identidade histórica

Cinco temporadas com mais ocorrências não resolvidas. A prioridade abaixo é documental e não
tem efeito sobre pontuação. Vincular só com prova de identidade da época; manter o resto em aberto.

| Temporada | Ocorrências | Vínculos | Propostas | Em aberto |
| --- | ---: | ---: | ---: | ---: |
{gap_rows}

## Regra de aceite

Registrar dimensão, versão do lote, linhas incluídas, exclusões, fontes e critério de validação.
Lotes com evidência suficiente não exigem aprovação manual. Aceites parciais não se propagam para outros lotes. M07 continua pendente de homologação das dimensões aplicáveis.
A análise de sensibilidade real de M08 deve usar somente dados homologados; a publicação do
ranking definitivo depende de aceite explícito adicional. Este relatório não é uma aprovação.

**Aceite interno posterior — Copa do Brasil 1989–2025:** a trilha documental acima permanece intacta. As 74 eliminações foram reproduzidas dos 37 originais independentes licenciados e conciliadas aos finalistas e identidades, incluindo cinco vínculos restritos à edição. Ver [lote de aceite](ACEITE_SEMIFINAIS_COPA_DO_BRASIL_1989_2025.md). Não é autorização de ranking ou pontuação pública.

**Aceite interno posterior — Libertadores 1971–1987:** [nove eliminações brasileiras](ACEITE_GRUPOS_SEMIFINAIS_LIBERTADORES_1971_1987.md) obtidas da reprodução dos 34 grupos semifinais e das finais conciliadas. Os classificados não são duplicados; clubes estrangeiros não recebem registros. M07/M08 e o ranking continuam fechados.

**Aceite interno posterior — Libertadores 1988–2025:** [19 eliminações brasileiras nas chaves semifinais](ACEITE_SEMIFINAIS_LIBERTADORES_1988_2025.md) confrontadas com 37 originais licenciados RSSSF de 1988–2024 e o dossiê institucional de 76 chaves. Não se afirma replay independente das 76 chaves. Em 2025, original RSSSF indisponível; os dois finalistas brasileiros excluem novas eliminações BR nesse ano. Não duplicar finalistas nem alterar pontuação ou elegibilidade.

**Aceite interno posterior — Série B 2007:** [quatro descensos](ACEITE_DESCENSOS_B_C_2007.md) reproduzidos a partir de 380 partidas, corroboração institucional FGF e 48 partidas em quatro grupos efetivos da Série C 2008. Marília teve seis pontos descontados; tabela impressa RSSSF do Ituano registra 20 derrotas, enquanto os placares geram 21, sem mudança de pontos ou corte. Sem original REC, sem novo ranking e sem confundir C2008 com a C2009.

**Aceite interno posterior — Série B 2006:** [quatro descensos](ACEITE_DESCENSOS_B_C_2006.md) reconstituídos de 380 partidas, fonte institucional FGF e 48 de destino. Ofício CBF DT-0475/06 e referência FIFA 050548 visualmente conferidos, com desconto de três pontos do Guarani e data impressa divergente preservada. Ituano–Vila Nova, rodada 22, placar 1–1 corroborado; original RSSSF preservado. São Raimundo-AM identificado separadamente de PA e RR; não publicar pontuação.

**Contexto documental — Série B 1988/1989:** [Divisão de Acesso extinta](CONTEXTO_SERIE_B_1988_1989.md): 198 jogos de grupos, 50/51 campanhas reconciliadas. Quatro quedas previstas, conflito Pelotas/Central; todos os cinco nomes efetivamente retidos na B1989. Zero descensos efetivos, nenhum resultado novo.

**Aceite interno parcial — Série B 1989:** [onze descensos nominalmente confirmados](ACEITE_DESCENSOS_B_C_1989.md), América-RJ, Bangu, CSA, Paysandu, América-PE, América-SP, Esportivo-MG, Lagarto EC, Colatina, Atlético-GO e Vila Nova. 480 jogos de grupos e 62 partidas de chaves; 60 partidas de destino. Cinco novas identidades históricas e dois IDs reaproveitados no segundo adendo; outras 12 presenças vinculadas permanecem candidatas. Não homologar a edição como completa.

**Contexto documental — Série B 1990/1991:** [marcas nominais e permanência](CONTEXTO_SERIE_B_1990_1991.md), 120 partidas e 24 campanhas dos grupos; divergência Treze na tabela de descenso preservada. Os quatro marcados disputaram B1991; zero descensos efetivos entre eles, sem novo resultado.

**Contexto documental — Série B 1991/1992:** [reorganização e indicações](CONTEXTO_SERIE_B_1991_1992.md), 448 jogos, 64 campanhas exatas e 16 classificados. Sampaio Corrêa: liderança de grupo, desistência do segundo nível e participação no terceiro nível de 1992; não inferir descenso. Sem novo resultado.

**Contexto documental — Série B 1992/1993:** [sem descenso efetivo](CONTEXTO_SERIE_B_1992_1993.md), ausência de divisão de destino; 224 jogos da primeira fase e uma divergência de gols em Itaperuna, sem efeito na conclusão. Seletiva para B1994 não equivale a divisão em 1993. Sem novos resultados.

**Aceite interno posterior — Série B 1994:** [dois descensos](ACEITE_DESCENSOS_B_C_1994.md), Fortaleza e Tiradentes-DF. Ambos presentes na C1995; regra de dois pontos por vitória na origem.

**Aceite interno posterior — Série B 1995:** [um descenso efetivo](ACEITE_DESCENSOS_B_C_1995.md), Democrata-GV. Ponte permaneceu na B1996; cinco saídas administrativas são contexto, sem resultados.

**Aceite interno posterior — Série B 1997:** [cinco descensos](ACEITE_DESCENSOS_B_C_1997.md), 100 partidas de origem e 60 de destino. Dois participantes da C1998, três ausências sem causa afirmada. Três descensos previstos na edição 1996 foram cancelados; zero resultados canônicos para 1996.

**Aceite interno posterior — Série B 1998:** [seis descensos](ACEITE_DESCENSOS_B_C_1998.md), 120 partidas de origem e 120 de destino. UOL e Folha confirmam os seis clubes; quatro divergências GF/GA no destino não mudam presença nem descenso. Juventus-SP cadastrado sem pontos/escudo.

**Contexto documental — Série B 1999/2000:** [módulos excepcionais](CONTEXTO_SERIE_B_1999_2000.md). 231 pares, 22 campanhas exatas; cinco dos seis marcados em 1999 jogaram no Amarelo e Tuna Luso no Verde. Nenhuma equivalência ordinária inferida e nenhum novo resultado.

**Aceite interno posterior — Série B 2001:** [seis descensos](ACEITE_DESCENSOS_B_C_2001.md), quatro diretos e dois em repescagem. 364 partidas de grupos, quatro jogos de repescagem, 62 partidas de destino/contexto. Desportiva desistente, Serra sem presença em 2002. Sem equiparar módulos de 2000 ou inferir participação.

**Aceite interno posterior — Série B 2002:** [seis descensos esportivos](ACEITE_DESCENSOS_B_C_2002.md) reconstruídos em 325 partidas e 42 de destino. Náutico e Americano iguais em pontos e vitórias, saldo +3 contra −2. Malutrom desistente anterior ao início, Guarany substituto; não inferir sétimo descenso. Duas fichas sem pontos/escudo.

**Aceite interno posterior — Série B 2003:** [dois descensos](ACEITE_DESCENSOS_B_C_2003.md) confirmados pelos critérios da CBF de destino reproduzidos em imprensa, 276 partidas, 24 jogos dos dois grupos. Nove deslocados sem rodada inferida; diferenças administrativas Náutico/Joinville e Anapolina/América-RN preservadas, sem impacto no corte.

**Aceite interno posterior — Série B 2004:** [seis descensos](ACEITE_DESCENSOS_B_C_2004.md), 276 jogos de origem e 72 de destino, FGF e imprensa; Santo André 41 em campo menos 12, corte 27 contra 26, sem afirmar REC ou decisão STJD original. Continuidade esportiva do Londrina sem fusão jurídica.

**Aceite interno posterior — Série B 2005:** [seis descensos da primeira fase](ACEITE_DESCENSOS_B_C_2005.md), com 22 clubes em turno único, 231 partidas, 72 nos seis grupos de destino e confirmação nominal FGF/imprensa; empate Sport–Vitória a 27 pontos resolvido por 8 contra 7 vitórias. Associação histórica Anapolina não confundida com a SAF. Sem extrapolar formato, inferir elegibilidade ou publicar pontos.
"""


if __name__ == "__main__":
    print(render_packet(build_summary()), end="")
