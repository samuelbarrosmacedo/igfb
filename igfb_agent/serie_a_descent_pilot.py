"""Piloto documental de descenso de 2003 a 2025; sem integrar resultado público."""
from .serie_a_admin_2013 import CBF_2014, STJ_RETROSPECTIVE, STJ_THEME
from .serie_a_identity_review import build_identity_review
from .serie_a_standings_review import ROOT, build_review

CBF = "https://www.cbf.com.br/futebol-brasileiro/"
TABLE_A = CBF + "tabelas/campeonato-brasileiro/serie-a/{}"
TABLE_B = CBF + "tabelas/campeonato-brasileiro/serie-b/{}"
REGULATIONS_MIRROR = "https://www.spfcpedia.com.br/ebooks/site/regulamento-campeonato-brasileiro-{}.pdf#page={}"
REC_2024_LANDING = CBF + "noticias/serie-a/a/campeonato-brasileiro-serie-a-2024-rec-1"
REC_2024 = REGULATIONS_MIRROR.format(2024, 7)
REC_2025 = ("https://objectstorage.sa-saopaulo-1.oraclecloud.com/n/grsa9ybqykir/b/portalcbf/o/"
            "REC%20-%20Brasileiro%20S%C3%A9rie%20A%202025.pdf#page=7")
CBF_2025_EXPLICIT = (
    CBF + "noticias/campeonato-brasileiro-serie-b/a/"
    "ceara-fortaleza-juventude-e-sport-como-estao-na-serie-b-os-quatro-times-que-cairam-da-serie-a-em-2025"
)

CBF_2015_EXPLICIT = CBF + "noticias/campeonato-brasileiro/a/campeoes-e-rebaixados-do-brasileiro-em-2015"
_B_PRESENCE = {
    2003: {
        "fortaleza": "https://fortaleza1918.com.br/historia/",
        "bahia": "https://fortaleza1918.com.br/historia/",
    },
    2004: {
        "criciuma": "https://www.gremiopedia.com/images/0/01/Crici%C3%BAma_0_x_2_Gr%C3%AAmio_-_15.05.2005.pdf",
        "guarani": "https://guaranifc.com.br/futebol-profissional/gremio-x-guarani-dados-e-informacoes-do-confronto/",
        "vitoria": "https://www.gremiopedia.com/images/2/2e/12_grvi100705s.tif",
        "gremio": "https://guaranifc.com.br/futebol-profissional/gremio-x-guarani-dados-e-informacoes-do-confronto/",
    },
    2005: {
        "coritiba": "https://midia.cearasc.com/noticia/contra-o-coritiba-e-dentro-de-casa-ceara-mantem-se",
        "atletico_mg": "https://atletico.com.br/seja-bem-vindo-professor-levir/",
        "paysandu": CBF + "noticias/campeonato-brasileiro/serie-b/"
                          "paysandu-vence-o-re-pa-pela-serie-b-do-brasileirao-com-gol-de-heroi-improvavel",
        "brasiliense": "https://docs.trt10.jus.br/docs/pub/pub000000763.pdf#page=47",
    },
    2006: {
        "ponte_preta": CBF + "jogos/campeonato-brasileiro/serie-b/2007/gremio-barueri-futebol-ltda-x-ponte-preta/764169",
        "fortaleza": CBF + "jogos/campeonato-brasileiro/serie-b/2007/vitoria-x-fortaleza/764046?view=escalacao",
        "sao_caetano": CBF + "jogos/campeonato-brasileiro/serie-b/2007/sao-caetano-x-crb/764270",
        "santa_cruz": CBF + "jogos/campeonato-brasileiro/serie-b/2007/santa-cruz-x-coritiba/764307?view=escalacao",
    },
    2007: {
        "corinthians": CBF + "jogos/campeonato-brasileiro/serie-b/2008/america-x-corinthians/764688",
        "juventude": CBF + "jogos/campeonato-brasileiro/serie-a/2008/parana-x-juventude/764416?view=escalacao",
        "parana": CBF + "jogos/campeonato-brasileiro/serie-a/2008/parana-x-juventude/764416?view=escalacao",
        "america_rn": CBF + "jogos/campeonato-brasileiro/serie-b/2008/america-x-corinthians/764688",
    },
    2008: {
        "figueirense": CBF + "jogos/campeonato-brasileiro/serie-b/2009/ipatinga-x-figueirense/764885?view=documentos",
        "vasco": CBF + "jogos/campeonato-brasileiro/serie-b/2009/vasco-da-gama-x-guarani/764936?view=documentos",
        "portuguesa": CBF + "jogos/campeonato-brasileiro/serie-b/2009/portuguesa-x-figueirense/764902?view=documentos",
        "ipatinga": CBF + "jogos/campeonato-brasileiro/serie-b/2009/ipatinga-x-figueirense/764885?view=documentos",
    },
    2009: {
        "coritiba": CBF + "jogos/campeonato-brasileiro/serie-b/2010/coritiba-x-parana/765378?view=escala-de-arbitros",
        "santo_andre": CBF + "jogos/undefined/santo-andre-x-nautico/765443",
        "nautico": CBF + "jogos/undefined/santo-andre-x-nautico/765443",
        "sport": CBF + "jogos/campeonato-brasileiro/serie-a/2010/santo-andre-x-sport-recife/765237?view=escalacao",
    },
    2010: {
        "vitoria": CBF + "jogos/campeonato-brasileiro/serie-a/2011/vila-nova-x-vitoria/765649?view=escalacao",
        "guarani": CBF + "jogos/campeonato-brasileiro/serie-a/2011/guarani-x-portuguesa/765683?view=escalacao",
        "goias": CBF + "jogos/campeonato-brasileiro/serie-b/2011/asa-x-goias/765670?view=documentos",
        "gremio_barueri": CBF + "jogos/campeonato-brasileiro/serie-b/2011/gremio-barueri-x-abc-f-c/765806?view=escalacao",
    },
    2011: {
        "athletico_pr": CBF + "jogos/campeonato-brasileiro/serie-b/2012/athletico-paranaense-x-america/766176",
        "ceara": CBF + "jogos/campeonato-brasileiro/serie-a/2012/avai-x-ceara/765978?view=escala-de-arbitros",
        "america_mg": CBF + "jogos/campeonato-brasileiro/serie-b/2012/athletico-paranaense-x-america/766176",
        "avai": CBF + "jogos/campeonato-brasileiro/serie-a/2012/avai-x-ceara/765978?view=escala-de-arbitros",
    },
    2012: {
        "sport": CBF + "jogos/campeonato-brasileiro/serie-b/2013/sport-recife-x-palmeiras/800746",
        "palmeiras": CBF + "jogos/campeonato-brasileiro/serie-b/2013/sport-recife-x-palmeiras/800746",
        "atletico_go": CBF + "jogos/campeonato-brasileiro/serie-b/2013/sport-recife-x-atletico/800914",
        "figueirense": CBF + "jogos/campeonato-brasileiro/serie-a/2013/figueirense-x-atletico/801019?view=escalacao",
    },
    2013: {
        "portuguesa": CBF_2014["Portuguesa"][1],
        "vasco": CBF + "jogos/undefined/vasco-da-gama-x-nautico/802768?view=escalacao",
        "ponte_preta": CBF + "jogos/campeonato-brasileiro/serie-b/2014/ponte-preta-x-boa/802613?view=escalacao",
        "nautico": CBF + "jogos/undefined/vasco-da-gama-x-nautico/802768?view=escalacao",
    },
    2014: {
        "vitoria": CBF + "jogos/campeonato-brasileiro/serie-b/2015/esporte-clube-bahia-x-vitoria/805308",
        "bahia": CBF + "jogos/campeonato-brasileiro/serie-b/2015/esporte-clube-bahia-x-vitoria/805308",
        "botafogo": CBF + "jogos/campeonato-brasileiro/serie-b/2015/botafogo-de-futebol-e-regatas-x-criciuma/804748",
        "criciuma": CBF + "jogos/campeonato-brasileiro/serie-b/2015/botafogo-de-futebol-e-regatas-x-criciuma/804748",
    },
    2015: {
        "avai": CBF + "jogos/campeonato-brasileiro/serie-b/2016/londrina-x-avai/806791",
        "vasco": CBF + "jogos/campeonato-brasileiro/serie-b/2016/vasco-da-gama-x-criciuma/806598",
        "goias": CBF + "jogos/undefined/goias-x-crb/806747?view=escalacao",
        "joinville": CBF + "jogos/campeonato-brasileiro/serie-b/2016/criciuma-x-joinville/806632",
    },
    2016: {
        "internacional": CBF + "jogos/campeonato-brasileiro/serie-b/2017/internacional-x-brasil/809600?view=escalacao",
        "figueirense": CBF + "jogos/campeonato-brasileiro/serie-b/2017/goias-x-figueirense/808627?view=alteracoes",
        "santa_cruz": CBF + "jogos/campeonato-brasileiro/serie-b/2017/america-x-santa-cruz/808711",
        "america_mg": CBF + "jogos/campeonato-brasileiro/serie-b/2017/america-x-santa-cruz/808711",
    },
    2017: {
        "coritiba": CBF + "jogos/campeonato-brasileiro/serie-b/2018/539022/coritiba-x-avai/811679",
        "avai": CBF + "jogos/campeonato-brasileiro/serie-b/2018/539022/coritiba-x-avai/811679",
        "ponte_preta": CBF + "jogos/campeonato-brasileiro/serie-b/2018/ponte-preta-x-avai/810742",
        "atletico_go": CBF + "jogos/campeonato-brasileiro/serie-b/2018/337840/atletico-x-coritiba/811598",
    },
    2018: {
        "sport": CBF + "times/campeonato-brasileiro/serie-b/2019/20010/21853?tab=historico-de-partidas",
        "america_mg": CBF + "jogos/campeonato-brasileiro/serie-b/2019/america-x-vitoria/812855",
        "vitoria": CBF + "jogos/campeonato-brasileiro/serie-b/2019/america-x-vitoria/812855",
        "parana": CBF + "jogos/campeonato-brasileiro/serie-b/2019/america-x-parana/812825",
    },
}
_CBF_2018_A = {"america_mg": (17, 40), "sport": (18, 39), "vitoria": (19, 37), "parana": (20, 23)}
_SPORT_2018_REPORT = (
    "https://jc.uol.com.br/canal/esportes/sport/noticia/2019/04/24/"
    "stjd-pune-sport-por-atrasos-salariais-em-2018-377067.php"
)

_REGULATION_ARTICLES = {2003: 15, 2004: 18, 2005: 14, 2006: 14, 2007: None, 2008: 14, 2009: 14, 2010: 14, 2011: 12, 2012: 12, 2013: 12, 2014: 12, 2015: 12, 2016: 12, 2017: 13, 2018: 7}
_UNVERIFIED_RULES = {
    2007: ("http://www2.cbf.com.br/regulamento/regulamento_sa2007.pdf",
           "https://www1.folha.uol.com.br/folha/especial/2007/campeonatobrasileiro/regulamento.shtml"),
}
_REC_EARLY_SECONDARY = {
    2003: "https://www.netvasco.com.br/futebol/brasileiro2003/regulamento.html",
    2004: "https://coxanautas.com.br/noticia/brasileirao/regulamento-do-brasileirao-20043/",
    2005: "https://www.netvasco.com.br/futebol/brasileiro2005/regulamento.html",
    2006: "https://www.netvasco.com.br/futebol/brasileiro2006/regulamento.html",
    2008: "https://www.campeoesdofutebol.com.br/regulamento_seriea08.html",
    2009: ("https://www.terra.com.br/esportes/futebol/brasileiro-serie-a/"
           "brasileiro-2009-regulamento-serie-a%2C2008208756eed310VgnCLD200000bbcceb0aRCRD.html"),
}
_REC_B_2008 = (
    "https://web.archive.org/web/20090306071633id_/"
    "http://www.cbf.com.br:80/regulamento/regulamento_sb2008.pdf"
)
_REC_B_2008_DESCENT_ENTRIES = {"america_rn": 1, "corinthians": 2, "juventude": 2, "parana": 2}
_REGULATIONS = {
    2003: ("https://web.archive.org/web/20060512162114id_/http://200.159.15.35:80/cbf/imagens/pdf/regulamento_sa2003.pdf#page=4", None),
    2004: ("https://web.archive.org/web/20060512162040id_/http://200.159.15.35:80/cbf/imagens/pdf/regulamento_sa2004.pdf#page=5", None),
    2005: ("https://web.archive.org/web/20060512162126id_/http://200.159.15.35:80/cbf/imagens/pdf/regulamento_sa2005.pdf#page=4", None),
    2006: ("https://web.archive.org/web/20060512162058id_/http://200.159.15.35:80/cbf/imagens/pdf/regulamento_sa2006.pdf#page=5", None),
    2007: (None, None),
    2008: ("https://web.archive.org/web/20090206000607id_/http://www.cbf.com.br:80/regulamento/regulamento_sa2008.pdf#page=5", None),
    2009: ("https://web.archive.org/web/20090611172121id_/http://www.cbf.com.br:80/regulamento/regulamento_sa2009.pdf#page=5", None),
    2010: ("https://www.campeoesdofutebol.com.br/wp-content/uploads/2026/06/regulamento_seriea2010.pdf#page=5", None),
    2011: ("https://www.futebolcearense.com.br/2010/downloads/arquivos/arquivo_976.pdf#page=5", None),
    2012: ("https://www.campeoesdofutebol.com.br/anexos/regulamento_seriea_2012.pdf#page=5", None),
    2013: ("https://conteudo.cbf.com.br/cdn/201308/1939216081.pdf#page=6", None),
    2014: ("https://conteudo.cbf.com.br/cdn/201403/48489904.pdf#page=6", None),
    2015: ("https://www.srgoool.com.br/downloads.php?id_anexo=1141#page=11", None),
    2016: ("https://www.srgoool.com.br/downloads.php?id_anexo=1189#page=11", None),
    2017: ("https://conteudo.cbf.com.br/cdn/201703/20170313175547_0.pdf#page=10", None),
    2018: ("https://conteudo.cbf.com.br/cdn/201802/20180215120825_0.pdf#page=7",
           TABLE_A.format(2018) + "?documento=Regulamento"),
    2019: (REGULATIONS_MIRROR.format(2019, 7), TABLE_A.format(2019) + "?documento=Regulamento"),
    2020: (REGULATIONS_MIRROR.format(2020, 7), TABLE_A.format(2020) + "?documento=Regulamento"),
    2021: ("https://www.gremiopedia.com/images/e/e0/"
           "Regulamento_do_Campeonato_Brasileiro_de_Futebol_de_2021.pdf#page=6",
           TABLE_A.format(2021) + "?documento=Regulamento"),
    2022: (REGULATIONS_MIRROR.format(2022, 6), TABLE_A.format(2022) + "?documento=Regulamento"),
    2023: (REGULATIONS_MIRROR.format(2023, 6), TABLE_A.format(2023) + "?doc=Regulamento"),
    2024: (REC_2024, REC_2024_LANDING),
    2025: (REC_2025, TABLE_A.format(2025) + "?doc=Regulamento"),
}

# ID, posição A, pontos A, posição B na fase de pontos (sem inferir causalidade isoladamente).
_EARLY_FORMAT = {2003: (24, 46), 2004: (24, 46), 2005: (22, 42)}
_EARLY_PRESENCE_KINDS = {
    (2003, "fortaleza"): "club_primary", (2003, "bahia"): "club_primary",
    (2004, "criciuma"): "cbf_match_record_facsimile", (2004, "vitoria"): "cbf_match_record_facsimile",
    (2004, "gremio"): "club_primary", (2004, "guarani"): "club_primary",
    (2005, "coritiba"): "club_primary", (2005, "atletico_mg"): "club_primary",
    (2005, "paysandu"): "cbf_institutional_retrospective", (2005, "brasiliense"): "stjd_published_match_record",
}
_OBSERVATIONS = {
    2003: (
        ("fortaleza", 23, 49, None), ("bahia", 24, 46, None),
    ),
    2004: (
        ("criciuma", 21, 50, None), ("guarani", 22, 49, None),
        ("vitoria", 23, 48, None), ("gremio", 24, 39, None),
    ),
    2005: (
        ("coritiba", 19, 49, None), ("atletico_mg", 20, 47, None),
        ("paysandu", 21, 41, None), ("brasiliense", 22, 41, None),
    ),
    2006: (
        ("ponte_preta", 17, 39, None), ("fortaleza", 18, 38, None),
        ("sao_caetano", 19, 36, None), ("santa_cruz", 20, 28, None),
    ),
    2007: (
        ("corinthians", 17, 44, None), ("juventude", 18, 41, None),
        ("parana", 19, 41, None), ("america_rn", 20, 17, None),
    ),
    2008: (
        ("figueirense", 17, 44, None), ("vasco", 18, 40, None),
        ("portuguesa", 19, 38, None), ("ipatinga", 20, 35, None),
    ),
    2009: (
        ("coritiba", 17, 45, None), ("santo_andre", 18, 41, None),
        ("nautico", 19, 38, None), ("sport", 20, 31, None),
    ),
    2010: (
        ("vitoria", 17, 42, None), ("guarani", 18, 37, None),
        ("goias", 19, 33, None), ("gremio_barueri", 20, 28, None),
    ),
    2011: (
        ("athletico_pr", 17, 41, None), ("ceara", 18, 39, None),
        ("america_mg", 19, 37, None), ("avai", 20, 31, None),
    ),
    2012: (
        ("sport", 17, 41, None), ("palmeiras", 18, 34, None),
        ("atletico_go", 19, 30, None), ("figueirense", 20, 30, None),
    ),
    2013: (
        ("portuguesa", 17, 44, None), ("vasco", 18, 44, None),
        ("ponte_preta", 19, 37, None), ("nautico", 20, 20, None),
    ),
    2014: (
        ("vitoria", 17, 38, None), ("bahia", 18, 37, None),
        ("botafogo", 19, 34, None), ("criciuma", 20, 32, None),
    ),
    2015: (
        ("avai", 17, 42, None), ("vasco", 18, 41, None),
        ("goias", 19, 38, None), ("joinville", 20, 31, None),
    ),
    2016: (
        ("internacional", 17, 43, None), ("figueirense", 18, 37, None),
        ("santa_cruz", 19, 31, None), ("america_mg", 20, 28, None),
    ),
    2017: (
        ("coritiba", 17, 43, None), ("avai", 18, 43, None),
        ("ponte_preta", 19, 39, None), ("atletico_go", 20, 36, None),
    ),
    2018: (
        ("sport", 17, 42, None), ("america_mg", 18, 40, None),
        ("vitoria", 19, 37, None), ("parana", 20, 23, None),
    ),
    2019: (
        ("cruzeiro", 17, 36, 11), ("csa", 18, 32, 5),
        ("chapecoense", 19, 32, 1), ("avai", 20, 20, 9),
    ),
    2020: (
        ("vasco", 17, 41, 10), ("goias", 18, 37, 2),
        ("coritiba", 19, 31, 3), ("botafogo", 20, 27, 1),
    ),
    2021: (
        ("gremio", 17, 43, 2), ("bahia", 18, 43, 3),
        ("sport", 19, 38, 7), ("chapecoense", 20, 15, 14),
    ),
    2022: (
        ("ceara", 17, 37, 11), ("atletico_go", 18, 36, 4),
        ("avai", 19, 35, 13), ("juventude", 20, 22, 2),
    ),
    2023: (
        ("santos", 17, 43, 1), ("goias", 18, 38, 6),
        ("coritiba", 19, 30, 12), ("america_mg", 20, 24, 8),
    ),
    2024: (
        ("athletico_pr", 17, 42, 2), ("criciuma", 18, 38, 5),
        ("atletico_go", 19, 30, 11), ("cuiaba", 20, 30, 10),
    ),
    2025: (
        ("ceara", 17, 43, 16), ("fortaleza", 18, 43, 4),
        ("juventude", 19, 35, 2), ("sport", 20, 17, 9),
    ),
}


def reconcile(tables, identities):
    """Confronta candidatos existentes com transcrições, sem emitir decisão."""
    editions = []
    for year, expected in _OBSERVATIONS.items():
        selected = [t for t in tables if t["year"] == year]
        source_kind, evidence_id = (
            ("cbf_normalized_final_table", f"cbf-a-final-{year}") if year in (2019, 2021)
            else ("archived_rsssf", f"rsssf-a-{year}")
        )
        if (len(selected) != 1 or selected[0].get("approved") is not False
                or selected[0].get("evidence_id") != evidence_id
                or selected[0].get("source_kind") != source_kind):
            raise ValueError(f"Fonte candidata inesperada em {year}")
        table = selected[0]
        expected_club_count, expected_games = _EARLY_FORMAT.get(year, (20, 38))
        if year in _EARLY_FORMAT:
            marked = {r["position"] for r in table["rows"] if r.get("relegation_label") is True}
            if (len(table["rows"]) != expected_club_count
                    or marked != {position for _, position, _, _ in expected}
                    or (year == 2004 and table.get("normalization") != "archived_fixture_recount_for_single_field")):
                raise ValueError(f"Formato, marcas ou normalização inesperados em {year}")
        rows = []
        for club, position, points, b_position in expected:
            source = [r for r in table["rows"] if r["position"] == position]
            matches = [r for r in identities if r["year"] == year and r["position"] == position]
            if (len(source) != 1 or source[0]["points"] != points or source[0]["played"] != expected_games
                    or len(matches) != 1 or matches[0].get("approved") is not False
                    or matches[0].get("source_evidence_id") != evidence_id
                    or matches[0].get("source_kind") != source_kind
                    or matches[0]["source_club"] != source[0]["source_club"]
                    or matches[0]["club_id_candidate"] != club):
                raise ValueError(f"Divergência documental em {year}, posição {position}")
            cbf_position, cbf_points = (
                (None, None) if year <= 2017
                else _CBF_2018_A[club] if year == 2018 else (position, points)
            )
            rows.append({
                "club_id_candidate": club,
                "serie_a_position": position,
                "serie_a_points": points,
                "serie_a_cbf_observed_position": cbf_position,
                "serie_a_cbf_observed_points": cbf_points,
                "next_serie_b_observed_position": b_position,
                "next_serie_b_participation_evidence_url": _B_PRESENCE.get(year, {}).get(club),
                "next_serie_b_participation_source_kind": (
                    _EARLY_PRESENCE_KINDS[(year, club)] if year in _EARLY_FORMAT
                    else "cbf_match_or_club_record" if year in _B_PRESENCE else "cbf_standings"
                ),
                "next_serie_b_cbf_entry_indexed_unverified_url": None,
                "status": (
                    "observed_serie_b_administrative_review" if year == 2013 and club == "portuguesa"
                    else "documentary_candidate_rule_primary_text_unverified" if year in _UNVERIFIED_RULES
                    else "documentary_candidate"
                ),
                "approved": False,
            })
        if year == 2007 and {r["club_id_candidate"] for r in rows} != _REC_B_2008_DESCENT_ENTRIES.keys():
            raise ValueError("O REC da Série B de 2008 não corrobora os mesmos clubes do arquivo de 2007")
        editions.append({
            "year": year,
            "candidate_archive_evidence_id": evidence_id if source_kind == "archived_rsssf" else None,
            "candidate_source_kind": source_kind,
            "candidate_source_evidence_id": evidence_id,
            "serie_a_cbf_table_url": TABLE_A.format(year) if year >= 2018 else None,
            "next_serie_b_year": year + 1,
            "next_serie_b_cbf_table_url": (None if year in _B_PRESENCE else
                                          TABLE_B.format(year + 1) + ("/2009" if year == 2025 else "")),
            "regulation": {
                "article": _REGULATION_ARTICLES.get(year, 8),
                "document_url": _REGULATIONS[year][0],
                "cbf_listing_url": _REGULATIONS[year][1],
                "primary_text_verified": year not in _UNVERIFIED_RULES,
                "article_number_in_secondary_transcription": {2003: 15, 2004: 18, 2005: 14, 2006: 14, 2008: 14}.get(year),
                "unverified_cited_cbf_document_url": _UNVERIFIED_RULES.get(year, (None, None))[0],
                "secondary_rule_transcription_url": _REC_EARLY_SECONDARY.get(
                    year, _UNVERIFIED_RULES.get(year, (None, None))[1]),
                "next_tier_primary_corroboration": {
                    "year": 2008, "competition": "serie_b",
                    "document_url": _REC_B_2008 + "#page=1",
                    "entry_criterion": {"article": 2, "clause": "b", "page": 1, "bottom_clubs": 4},
                    "named_entries_article": 3, "named_entries_by_page": dict(_REC_B_2008_DESCENT_ENTRIES),
                    "not_the_original_serie_a_regulation": True,
                } if year == 2007 else None,
            },
            "cbf_direct_descent_report_url": {2015: CBF_2015_EXPLICIT, 2025: CBF_2025_EXPLICIT}.get(year),
            "administrative_sanctions_review": (
                "see_separate_2013_dossier_no_sporting_classification" if year == 2013
                else "reported_reversal_primary_record_unverified" if year == 2014
                else "reported_plenary_decision_primary_record_unverified" if year in (2010, 2016)
                else "reported_commission_decision_final_outcome_unverified" if year == 2018
                else "out_of_scope_not_determined"
            ),
            "reported_administrative_observation": ({
                "club_id_candidate": "sport",
                "commission_decision_date_reported": "2019-04-24",
                "points_change_reported": -3,
                "secondary_report_url": _SPORT_2018_REPORT,
                "descent_causality_established": False,
            } if year == 2018 else {
                "club_id_candidate": "santa_cruz",
                "plenary_decision_date_reported": "2017-06-01",
                "points_change_reported": -3,
                "points_after_deduction_reported": 28,
                "secondary_report_url": ("https://gauchazh.clicrbs.com.br/esportes/noticia/2017/06/"
                                         "santa-cruz-perde-pontos-no-brasileirao-2016-por-atraso-salarial-9805836.html"),
                "descent_causality_established": False,
            } if year == 2016 else {
                "club_id_candidate": "criciuma",
                "case_reference": "STJD 138/2014",
                "initial_commission_decision_date": "2014-06-10",
                "initial_points_change_reported": -3,
                "suspensive_effect_documented": True,
                "suspensive_effect_federation_url": "https://fcf.com.br/delfim-peixoto-filho-acompanha-criciuma-no-stjd/",
                "plenary_reversal_date_reported": "2014-08-07",
                "secondary_report_url": ("https://www.dgabc.com.br/Noticia/784701/"
                                         "criciuma-convence-stjd-e-recupera-pontos-no-brasileiro"),
                "descent_causality_established": False,
            } if year == 2014 else {
                "club_id_candidate": "gremio_barueri",
                "plenary_decision_date_reported": "2010-08-19",
                "points_before_deduction_computed_as_3w_plus_d": 31,
                "points_change_reported": -3,
                "points_after_deduction_in_archive": 28,
                "deduction_already_reflected_in_archive": True,
                "secondary_report_url": ("https://ge.globo.com/futebol/brasileirao-serie-a/noticia/2010/08/"
                                         "prudente-perde-tres-pontos-no-brasileiro-e-cai-para-penultimo-lugar.html"),
                "descent_causality_established": False,
            } if year == 2010 else None),
            "separate_administrative_review": ({
                "dossier_module": "serie_a_admin_2013",
                "stj_theme_url": STJ_THEME,
                "stj_retrospective_url": STJ_RETROSPECTIVE,
                "observed_2014_divisions": {club: {"division": division, "url": url}
                                            for club, (division, url) in CBF_2014.items()},
                "sporting_classification_authorized": False,
            } if year == 2013 else None),
            "reported_competition_level_observation": ({
                "scope": "annulled_and_replayed_fixtures",
                "annulled_fixtures": 11,
                "primary_judicial_summary_url": ("https://static.trf2.jus.br/nas-internet/documento/consultas/"
                                                 "jurisprudencia/infojur/informativo_194.pdf#page=9"),
                "contemporary_report_url": "https://ge.globo.com/ESP/Noticia/Arquivo/0,,AA1045950-4276,00.html",
                "uses_archived_final_table_only": True,
                "descent_causality_established": False,
            } if year == 2005 else None),
            "rows": rows,
        })
    return {"schema_version": 1, "editions": editions, "approved_results": 0,
            "candidates_with_verified_primary_rule_text": sum(
                len(e["rows"]) for e in editions if e["regulation"]["primary_text_verified"]
            ),
            "candidates_with_unverified_primary_rule_text": sum(
                len(e["rows"]) for e in editions if not e["regulation"]["primary_text_verified"]
            ),
            "candidates_with_primary_serie_b_presence": sum(
                r["next_serie_b_participation_source_kind"] != "contemporary_secondary"
                for e in editions for r in e["rows"]
            ),
            "candidates_with_secondary_only_serie_b_presence": sum(
                r["next_serie_b_participation_source_kind"] == "contemporary_secondary"
                for e in editions for r in e["rows"]
            ),
            "observed_serie_b_cases_with_separate_administrative_review": sum(
                r["status"] == "observed_serie_b_administrative_review" for e in editions for r in e["rows"]
            ),
            "ranking_authorized": False}


def build_descent_pilot(root=ROOT):
    return reconcile(build_review(root)["tables"], build_identity_review(root)["rows"])
