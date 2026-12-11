"""Semifinal observations only; never feeds ranking or the public exporter."""
from datetime import date
import json
from pathlib import Path
import re
from urllib.parse import urlparse

from .candidates import ROOT
from .copa_do_brasil_1989_1992_1997_final_acceptance import load_documentary_accepted_copa_do_brasil_1989_1992_1997
from .copa_do_brasil_1998_2000_final_acceptance import load_documentary_accepted_copa_do_brasil_1998_2000
from .copa_do_brasil_2001_2003_2006_final_acceptance import load_documentary_accepted_copa_do_brasil_2001_2003_2006
from .copa_do_brasil_historical_result_overlay import load_overlay as load_historical_finals
from .copa_do_brasil_2008_2010_final_acceptance import load_documentary_accepted_copa_do_brasil_2008_2010
from .copa_do_brasil_2011_2015_final_acceptance import load_documentary_accepted_copa_do_brasil_2011_2015
from .copa_do_brasil_2016_2020_final_acceptance import load_documentary_accepted_copa_do_brasil_2016_2020
from .copa_do_brasil_final_acceptance import load_documentary_accepted_copa_do_brasil_2021_2025
from .copa_do_brasil_final_review import _is_cbf_url, _score_pair

PATH = "config/copa_do_brasil_semifinal_documentary_2024_2025.json"
EARLIER_PATH = "config/copa_do_brasil_semifinal_documentary_2021_2023.json"
HISTORIC_PATH = "config/copa_do_brasil_semifinal_documentary_2018_2020.json"
LEGACY_PATH = "config/copa_do_brasil_semifinal_documentary_2016_2017.json"
EARLY_HISTORICAL_PATH = "config/copa_do_brasil_semifinal_documentary_2005_2007.json"
OLDER_HISTORICAL_PATH = "config/copa_do_brasil_semifinal_documentary_2002_2004.json"
INAUGURAL_PATH = 'config/copa_do_brasil_semifinal_documentary_1989_1994.json'
INAUGURAL_YEARS = tuple(range(1989, 1995))
INAUGURAL_RESULTS = {1989: 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/gremio-o-primeiro-campeao-da-copa-do-brasil', 1990: 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/flamengo-o-campeao-da-copa-do-brasil-de-1990', 1991: 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/criciuma-o-campeao-da-copa-do-brasil-de-1991', 1992: 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/internacional-o-campeao-da-copa-do-brasil-1992', 1993: 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/cruzeiro-o-campeao-da-copa-do-brasil-de-1993', 1994: 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/gremio-o-campeao-da-copa-do-brasil-1994'}
INAUGURAL_TIEBREAKS = {1989: 'https://ge.globo.com/pe/futebol/times/sport/noticia/2024/05/21/sport-se-classificou-em-menos-de-12percent-das-vezes-em-que-perdeu-jogo-de-ida-na-copa-do-brasil-relembre.ghtml', 1990: 'https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1990/11/DIARIO_DA_MANHA_1990_11_08.pdf#page=10', 1993: 'https://www.flashscore.com.br/noticias/futebol-copa-do-brasil-flamengo-x-gremio-semifinalistas-da-copa-do-brasil-tem-retrospecto-de-equilibrio/CAN1jVGF/'}
INAUGURAL_IDENTITIES = {1990: {'id': 'nautico_capibaribe_recife_1990', 'name': 'Clube Náutico Capibaribe', 'locality': 'Recife', 'uf': 'PE', 'scope': 'participant_1990_only_not_catalog', 'source_url': 'https://www.cbf.com.br/a-cbf/noticias/informes/a/nautico-completa-124-anos-nesta-segunda-feira-7'}, 1994: {'id': 'linhares_esporte_clube_es_1994', 'name': 'Linhares Esporte Clube', 'locality': 'Linhares', 'uf': 'ES', 'scope': 'participant_1994_only_not_catalog', 'source_url': 'https://www.futebolcapixaba.com/arquivo/historia-6/'}}
INAUGURAL_SCORES = {
    (1989, 'sport', 'goias'): ([1, 2], [1, 0], False, 'away_goals', None, 'https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1989/08/DIARIO_DA_MANHA_1989_08_20.pdf#page=13', 'https://ge.globo.com/pe/futebol/times/sport/noticia/2024/05/21/sport-se-classificou-em-menos-de-12percent-das-vezes-em-que-perdeu-jogo-de-ida-na-copa-do-brasil-relembre.ghtml'),
    (1989, 'gremio', 'flamengo'): ([2, 2], [6, 1], False, None, None, 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/gremio-o-primeiro-campeao-da-copa-do-brasil', 'https://gremio.net/noticias/detalhes/26575/primeiro-jogo-da-semifinal-da-copa-do-brasil-contra-o-flamengo-sera-na-arena'),
    (1990, 'goias', 'criciuma'): ([0, 1], [1, 0], False, None, [3, 1], 'https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1990/11/DIARIO_DA_MANHA_1990_11_08.pdf#page=10', 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/criciuma-o-campeao-da-copa-do-brasil-de-1991'),
    (1990, 'flamengo', 'nautico_capibaribe_recife_1990'): ([3, 0], [2, 2], True, None, None, 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/flamengo-o-campeao-da-copa-do-brasil-de-1990'),
    (1991, 'criciuma', 'remo'): ([1, 0], [2, 0], False, None, None, 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/criciuma-o-campeao-da-copa-do-brasil-de-1991'),
    (1991, 'gremio', 'coritiba'): ([1, 1], [1, 0], False, None, None, 'https://ge.globo.com/rs/futebol/times/gremio/noticia/veja-o-retrospecto-do-gremio-em-semifinais-de-copa-do-brasil-e-em-mata-matas-contra-o-sao-paulo.ghtml', 'https://www.gremiopedia.com/wiki/Categoria%3AS%C3%BAmulas_Copa_do_Brasil_1991'),
    (1992, 'fluminense', 'sport'): ([2, 1], [1, 1], True, None, None, 'https://ge.globo.com/futebol/times/fluminense/noticia/2022/08/18/fluminense-chega-a-sua-sexta-semifinal-de-copa-do-brasil-na-historia.ghtml'),
    (1992, 'internacional', 'palmeiras'): ([2, 0], [2, 1], False, None, None, 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/internacional-o-campeao-da-copa-do-brasil-1992'),
    (1993, 'cruzeiro', 'vasco'): ([3, 1], [1, 1], True, None, None, 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/cruzeiro-o-campeao-da-copa-do-brasil-de-1993'),
    (1993, 'gremio', 'flamengo'): ([3, 4], [1, 0], False, 'away_goals', None, 'https://gremio.net/noticias/detalhes/26575/primeiro-jogo-da-semifinal-da-copa-do-brasil-contra-o-flamengo-sera-na-arena', 'https://www.flashscore.com.br/noticias/futebol-copa-do-brasil-flamengo-x-gremio-semifinalistas-da-copa-do-brasil-tem-retrospecto-de-equilibrio/CAN1jVGF/'),
    (1994, 'gremio', 'vasco'): ([0, 0], [2, 1], False, None, None, 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/gremio-o-campeao-da-copa-do-brasil-1994'),
    (1994, 'ceara', 'linhares_esporte_clube_es_1994'): ([0, 0], [1, 0], True, None, None, 'https://ge.globo.com/es/futebol/copa-do-brasil/noticia/2024/10/02/veja-como-foi-a-campanha-do-linhares-ec-na-copa-do-brasil-1994.ghtml'),
}
FOUNDING_PATH = 'config/copa_do_brasil_semifinal_documentary_1995_1997.json'
FOUNDING_YEARS = (1995, 1996, 1997)
FOUNDING_RESULTS = {1995: 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/corinthians-o-campeao-da-copa-do-brasil-de-1995', 1996: 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/cruzeiro-o-campeao-da-copa-do-brasil-de-1996', 1997: 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/gremio-o-campeao-da-copa-do-brasil-de-1997'}
FOUNDING_TIEBREAKS = {1995: 'https://www1.folha.uol.com.br/fsp/1995/5/31/esporte/6.html', 1996: 'https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1996/05/DIARIO_DA_MANHA_1996_05_29.pdf#page=15'}
FOUNDING_SCORES = {
    (1995, 'gremio', 'flamengo'): ([1, 2], [1, 0], False, 'away_goals', 'https://gremio.net/noticias/detalhes/26575/primeiro-jogo-da-semifinal-da-copa-do-brasil-contra-o-flamengo-sera-na-arena', 'https://www1.folha.uol.com.br/fsp/1995/5/31/esporte/6.html'),
    (1995, 'corinthians', 'vasco'): ([1, 0], [5, 0], False, None, 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/corinthians-o-campeao-da-copa-do-brasil-de-1995'),
    (1996, 'cruzeiro', 'flamengo'): ([1, 1], [0, 0], False, 'away_goals', 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/cruzeiro-o-campeao-da-copa-do-brasil-de-1996', 'https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1996/06/DIARIO_DA_MANHA_1996_06_06.pdf#page=15'),
    (1996, 'palmeiras', 'gremio'): ([3, 1], [1, 2], True, None, 'https://palmeiras.com.br/noticias/historico-dos-confrontos-entre-palmeiras-x-gremio-2/'),
    (1997, 'gremio', 'corinthians'): ([2, 1], [1, 1], False, None, 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/gremio-o-campeao-da-copa-do-brasil-de-1997', 'https://gremio.net/titulos/titulo/49'),
    (1997, 'flamengo', 'palmeiras'): ([2, 0], [1, 0], True, None, 'https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1997/05/DIARIO_DA_MANHA_1997_05_14.pdf#page=11', 'https://palmeiras.com.br/noticias/palmeiras-x-flamengo-informacoes-estatisticas-e-curiosidades-7/'),
}
CLASSIC_HISTORICAL_PATH = "config/copa_do_brasil_semifinal_documentary_1998_2001.json"
CLASSIC_HISTORICAL_YEARS = (1998, 1999, 2000, 2001)
CLASSIC_RESULTS = {1998: 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/palmeiras-o-campeao-da-copa-do-brasil-de-1998', 1999: 'https://www.cbf.com.br/futebol-brasileiro/noticias/campeonato-brasileiro/serie-d/juventude-completa-112-anos-de-fundacao', 2000: 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/titulos-e-participacoes-a-historia-do-cruzeiro-na-copa-do-brasil', 2001: 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/gremio-o-campeao-da-copa-do-brasil-2001'}
CLASSIC_SCORE_SOURCES = {(1998, 'palmeiras', 'santos'): ('https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/palmeiras-o-campeao-da-copa-do-brasil-de-1998', 'https://palmeiras.com.br/noticias/palmeiras-e-santos-voltam-a-se-enfrentar-na-copa-do-brasil-apos-17-anos/'), (1998, 'cruzeiro', 'vasco'): ('https://www1.uol.com.br/esporte/futebol/copadobrasil98.htm', 'https://netvasco.com.br/historia/jogos/Jogos1998.html'), (1999, 'botafogo', 'palmeiras'): ('https://palmeiras.com.br/noticias/confira-o-retrospecto-do-palmeiras-na-historia-da-copa-do-brasil/', 'https://www.palmeiras.com.br/jogo/?idjogo=1541'), (1999, 'juventude', 'internacional'): ('https://www.juventude.com.br/linha-do-tempo', 'https://www.juventude.com.br/blog/juventude-celebra-21-anos-da-conquista-da-copa-do-brasil'), (2000, 'cruzeiro', 'santos'): ('https://ge.globo.com/futebol/times/cruzeiro/noticia/duelos-pela-copa-do-brasil-embalam-cruzeiro-antes-de-jogo-contra-o-santos.ghtml', 'https://ge.globo.com/ESP/Noticia/Arquivo/0,,AA1132632-4404,00.html'), (2000, 'sao_paulo', 'atletico_mg'): ('https://www.spfcpedia.com.br/ebooks/site/guia-historico-da-copa-do-brasil-2024.pdf#page=28', 'https://www.spfcpedia.com.br/ebooks/site/guia-historico-da-copa-do-brasil-2017.pdf#page=7'), (2001, 'gremio', 'coritiba'): ('https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/gremio-o-campeao-da-copa-do-brasil-2001', 'https://ge.globo.com/google/amp/pr/futebol/times/coritiba/noticia/2024/03/19/coritiba-nunca-virou-um-confronto-mata-mata-apos-perder-na-ida-por-dois-gols-de-diferenca.ghtml'), (2001, 'corinthians', 'ponte_preta_campinas_2001'): ('https://www1.folha.uol.com.br/fsp/esporte/fk0406200103.htm', 'https://www1.folha.uol.com.br/fsp/esporte/fk0706200115.htm')}
ARCHIVAL_1998_APPLICATION = "https://palmeiras.com.br/noticias/palmeiras-e-santos-voltam-a-se-enfrentar-na-copa-do-brasil-apos-17-anos/"
PONTE_2001 = {'id': 'ponte_preta_campinas_2001', 'name': 'Associação Atlética Ponte Preta', 'locality': 'Campinas', 'uf': 'SP', 'scope': 'participant_2001_only_not_catalog', 'source_url': 'https://pontepreta.com.br/27-de-janeiro-nessa-data-teve-hattrick-de-washington-sobre-o-corinthians-em-2001/'}
OLDER_HISTORICAL_YEARS = (2002, 2003, 2004)
EARLY_HISTORICAL_YEARS = (2005, 2006, 2007)
HISTORICAL_AGGREGATE_YEARS = (*OLDER_HISTORICAL_YEARS, *EARLY_HISTORICAL_YEARS)
HISTORICAL_FINAL_OVERLAY_YEARS = (1990, 1991, 2002, 2004, 2005, 2007)
ARCHIVAL_2002_EVIDENCE = {("corinthians", "sao_paulo"): ('https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/corinthians-o-campeao-da-copa-do-brasil-de-2002', 'https://www1.folha.uol.com.br/folha/especial/2002/copadobrasil/chave.shtml'),
                          ("brasiliense", "atletico_mg"): ('https://www1.folha.uol.com.br/folha/especial/2002/copadobrasil/chave.shtml', 'https://jornaisdesergipe.ufs.br/bitstream/123456789/41486/1/Gazeta%20de%20Sergipe%202002.04.26.pdf#page=14')}
QUINZE_2004 = {'id': 'quinze_novembro_campo_bom_2004', 'name': 'Clube 15 de Novembro', 'locality': 'Campo Bom', 'uf': 'RS', 'scope': 'participant_2004_only_not_catalog', 'source_url': 'https://www.campobom.rs.gov.br/turismo/'}
EARLY_HISTORICAL_PHASE = "https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/gremio-iguala-recorde-do-flamengo-de-semifinais-de-copa-do-brasil"
EARLY_HISTORICAL_RESULTS = {2002: 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/corinthians-o-campeao-da-copa-do-brasil-de-2002', 2003: 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/titulos-e-participacoes-a-historia-do-cruzeiro-na-copa-do-brasil', 2004: 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil/copa-brasil-masculino/gremio-iguala-flamengo-como-o-clube-com-mais-finais-de-copa-do-brasil', 2005: 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil/copa-brasil-masculino/gremio-iguala-flamengo-como-o-clube-com-mais-finais-de-copa-do-brasil', 2006: 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/flamengo-o-campeao-da-copa-do-brasil-de-2006', 2007: 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/fluminense-campeao-da-copa-do-brasil-2007'}
IPATINGA_2006 = {'id': 'ipatinga_mg_2006', 'name': 'Ipatinga Futebol Clube', 'locality': 'Ipatinga', 'uf': 'MG', 'scope': 'participant_2006_only_not_saf_equivalence', 'source_url': 'https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/flamengo-o-campeao-da-copa-do-brasil-de-2006'}
ARCHIVAL_2007_RULE = "https://www1.folha.uol.com.br/folha/especial/2007/copadobrasil/regulamento.shtml"
ARCHIVAL_2007_APPLICATION = "https://www.uol.com.br/esporte/futebol/ultimas/2007/05/23/ult59u121435.jhtm"
ARCHIVAL_2008_PATH = "config/copa_do_brasil_semifinal_documentary_2008.json"
ARCHIVAL_2008_EVIDENCE = {
    ("corinthians", "botafogo"): ("https://botafogo.com.br/noticias/eu-vivi-botafogo-1-x-0-palmeiras", "https://www1.folha.uol.com.br/folha/especial/2008/copadobrasil/calendario-maio.shtml"),
    ("sport", "vasco"): ("https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/sport-o-campeao-da-copa-do-brasil-2008", "https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/sport-o-campeao-da-copa-do-brasil-2008"),
}
ARCHIVAL_2009_PATH = "config/copa_do_brasil_semifinal_documentary_2009.json"
ARCHIVAL_2009_RULE = "https://www1.folha.uol.com.br/folha/especial/2009/copadobrasil/regulamento.shtml"
ARCHIVAL_2009_APPLICATION = "https://www.gazetadopovo.com.br/esportes/em-sao-paulo-blsl65uodstho3rufdpuvvhvy/"
ARCHIVAL_2009_CLUB_RETURN = "https://archive.coritiba.com.br/arq/sanfonas/lt/content/2001.html"
ARCHIVAL_2010_PATH = "config/copa_do_brasil_semifinal_documentary_2010.json"
ARCHIVAL_2010_PHASE_SOURCE = "https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/santos-o-campeao-da-copa-do-brasil-2010"
ARCHIVAL_2010_PARTICIPANTS_SOURCE = "https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/gremio-iguala-recorde-do-flamengo-de-semifinais-de-copa-do-brasil"
ARCHIVAL_PATH = "config/copa_do_brasil_semifinal_documentary_2011_2013.json"
ARCHIVAL_YEARS = (2011, 2012, 2013)
ARCHIVAL_2011_PHASE_SOURCE = "https://www.cbf.com.br/futebol-brasileiro/noticias/copa-brasil-masculino/a/vasco-campeao-da-copa-do-brasil-2011"
PRE_LEGACY_PATH = "config/copa_do_brasil_semifinal_documentary_2014_2015.json"
PRE_LEGACY_YEARS = (2014, 2015)
PRE_LEGACY_TIEBREAK = "https://www.palmeiras.com.br/noticias/palmeiras-sofre-reves-para-fluminense-mas-gol-fora-de-casa-deixa-decisao-aberta/"
LEGACY_YEARS = (2016, 2017)
LEGACY_REGULATIONS = {
    2016: "https://futebolcearense.com.br/2010/downloads/arquivos/arquivo_4458.pdf",
    2017: "https://www.srgoool.com.br/downloads.php?id_anexo=1226",
}
LEGACY_PRIMARY_HOSTS = {"www.cbf.com.br", "conteudo.cbf.com.br", "atletico.com.br", "www.flamengo.com.br"}
HISTORIC_YEARS = (2018, 2019, 2020)
MATCHCARD_YEARS = {2003, 2004, *EARLY_HISTORICAL_YEARS, 2008, 2009, 2010, *ARCHIVAL_YEARS, *PRE_LEGACY_YEARS, *HISTORIC_YEARS, 2023}
YEARS = (2024, 2025)
EARLIER_YEARS = (2021, 2022, 2023)
SCOPE = "copa_do_brasil_semifinal_documentary_only"


def validate_semifinals(ledger, finals, catalog, *, years=YEARS, historical_finals=()):
    if (ledger["schema_version"] != 1 or ledger["scope"] != SCOPE
            or type(ledger["approved_results"]) is not int or ledger["approved_results"] != 0
            or ledger["ranking_authorized"] is not False):
        raise ValueError("Semifinais têm escopo somente documental")
    date.fromisoformat(ledger["checked_on"])
    if [row["year"] for row in ledger["editions"]] != list(years):
        raise ValueError("Calendário de semifinais incompleto ou duplicado")
    rows = []
    for edition in ledger["editions"]:
        year = edition["year"]
        eid = f"copa_do_brasil:{year}"
        links = (edition["fixture_url"], edition["result_url"])
        if (edition["edition_id"] != eid or len(set(links)) != 2
                or not all(map(_is_cbf_url, links)) or len(edition["ties"]) != 2):
            raise ValueError("Vínculo das duas chaves, edição ou fontes CBF inválido")
        if year in (*INAUGURAL_YEARS, *FOUNDING_YEARS, *CLASSIC_HISTORICAL_YEARS, *HISTORICAL_AGGREGATE_YEARS, 2008, 2009, 2010, *ARCHIVAL_YEARS, *PRE_LEGACY_YEARS, *LEGACY_YEARS, *HISTORIC_YEARS) and edition.get("independent_url") != f"https://{'www.' if year in INAUGURAL_YEARS else ''}rsssfbrasil.com/tablesae/cbr{year}.htm":
            raise ValueError("Confirmação independente ausente ou de outra edição")
        if year in LEGACY_YEARS and edition.get("regulation_url") != LEGACY_REGULATIONS[year]:
            raise ValueError("Regulamento da edição histórica ausente ou trocado")
        if year in (*INAUGURAL_YEARS, *FOUNDING_YEARS, *CLASSIC_HISTORICAL_YEARS, *HISTORICAL_AGGREGATE_YEARS, 2008, 2009, 2010, *ARCHIVAL_YEARS, *PRE_LEGACY_YEARS) and not re.fullmatch(r"[0-9a-f]{64}", edition.get("independent_sha256", "")):
            raise ValueError("Hash da confirmação independente ausente ou inválido")
        rules = {2007: (ARCHIVAL_2007_RULE, ARCHIVAL_2007_APPLICATION),
                 2009: (ARCHIVAL_2009_RULE, ARCHIVAL_2009_APPLICATION)}
        if year in rules and (edition.get("regulation_reproduction_url"), edition.get("tiebreak_evidence_url")) != rules[year]:
            raise ValueError(f"Evidência do desempate de {year} ausente ou trocada")
        if year == 2015 and edition.get("tiebreak_evidence_url") != PRE_LEGACY_TIEBREAK:
            raise ValueError("Fonte de desempate de 2015 ausente ou trocada")
        if year == 2011 and edition.get("phase_confirmation_url") != ARCHIVAL_2011_PHASE_SOURCE:
            raise ValueError("Confirmação histórica da fase de 2011 ausente ou trocada")
        if year == 2010 and (edition.get("phase_confirmation_url"), edition.get("phase_participants_url")) != (
                ARCHIVAL_2010_PHASE_SOURCE, ARCHIVAL_2010_PARTICIPANTS_SOURCE):
            raise ValueError("Fontes históricas da fase de 2010 ausentes ou trocadas")
        if year in CLASSIC_HISTORICAL_YEARS and (
                edition.get("phase_participants_url") != EARLY_HISTORICAL_PHASE
                or edition["result_url"] != CLASSIC_RESULTS[year]):
            raise ValueError("Fontes institucionais de 1998–2001 ausentes ou trocadas")
        if year in INAUGURAL_YEARS and (
                edition.get("phase_participants_url") != EARLY_HISTORICAL_PHASE
                or edition["result_url"] != INAUGURAL_RESULTS[year]
                or edition.get("tiebreak_evidence_url") != INAUGURAL_TIEBREAKS.get(year)):
            raise ValueError("Fontes históricas de 1989–1994 ausentes ou trocadas")
        if year in FOUNDING_YEARS and (
                edition.get("phase_participants_url") != EARLY_HISTORICAL_PHASE
                or edition["result_url"] != FOUNDING_RESULTS[year]
                or edition.get("tiebreak_evidence_url") != FOUNDING_TIEBREAKS.get(year)):
            raise ValueError("Fontes históricas de 1995–1997 ausentes ou trocadas")
        if year == 1998 and edition.get("tiebreak_evidence_url") != ARCHIVAL_1998_APPLICATION:
            raise ValueError("Aplicação do gol visitante de 1998 ausente ou trocada")
        if year in HISTORICAL_AGGREGATE_YEARS and (
                edition.get("phase_participants_url") != EARLY_HISTORICAL_PHASE
                or edition["result_url"] != EARLY_HISTORICAL_RESULTS[year]):
            raise ValueError("Fontes institucionais do lote histórico ausentes ou trocadas")
        isolated = {**INAUGURAL_IDENTITIES, 2001: PONTE_2001, 2004: QUINZE_2004, 2006: IPATINGA_2006}.get(year)
        if edition.get("isolated_identity") != isolated:
            raise ValueError("Identidade documental isolada de Náutico, Linhares, Ponte Preta, Ipatinga ou 15 de Novembro ausente ou promovida")
        finalists = [f.club for f in finals if f.edition_id == eid and f.approved is True
                    and f.competition == "copa_do_brasil" and f.outcome in ("champion", "runner_up")]
        historical = [f["catalog_club_id"] or f["historical_identity_id"]
                      for f in historical_finals if f["edition_id"] == eid and f["ranking_authorized"] is False]
        if year in HISTORICAL_FINAL_OVERLAY_YEARS:
            if finalists or len(historical) != 2 or len(set(historical)) != 2:
                raise ValueError("Finalistas de edição histórica sem vínculo documental")
            finalists = historical
        eligible_ids = catalog | (set(historical) if year in HISTORICAL_FINAL_OVERLAY_YEARS else set()) | ({isolated["id"]} if isolated else set())
        seen, winners, eliminations = set(), set(), []
        match_links = set()
        primary_links = set()
        for tie in edition["ties"]:
            if year in (*INAUGURAL_YEARS, *FOUNDING_YEARS, *CLASSIC_HISTORICAL_YEARS, *HISTORICAL_AGGREGATE_YEARS, 2008, 2009, 2010, *ARCHIVAL_YEARS, *PRE_LEGACY_YEARS, *LEGACY_YEARS) and type(tie.get("winner_home_first")) is not bool:
                raise ValueError("Mando de ida não documentado")
            if year in LEGACY_YEARS:
                primary = tie.get("primary_urls", [])
                if (not isinstance(primary, list) or len(primary) != 2
                        or not all(isinstance(u, str) for u in primary)):
                    raise ValueError("Fontes primárias de ida e volta inválidas")
                links = {(urlparse(u).netloc, urlparse(u).path.rstrip("/")) for u in primary}
                if (len(links) != 2 or primary_links & links
                        or not all(urlparse(u).scheme == "https" and urlparse(u).netloc in LEGACY_PRIMARY_HOSTS
                                   and urlparse(u).path and not urlparse(u).fragment for u in primary)):
                    raise ValueError("Fontes primárias de ida e volta inválidas")
                primary_links |= links
            documented_club_return = year == 2009 and (tie["winner"], tie["eliminated"]) == ("internacional", "coritiba")
            if tie.get("return_club_archive_url") != (ARCHIVAL_2009_CLUB_RETURN if documented_club_return else None):
                raise ValueError("Fonte oficial do clube para a volta inválida")
            key = (year, tie["winner"], tie["eliminated"])
            classic_sources = CLASSIC_SCORE_SOURCES.get(key)
            archival_urls = tie.get("archival_result_urls", [])
            if year in CLASSIC_HISTORICAL_YEARS and (not isinstance(archival_urls, list)
                    or tuple(archival_urls) != classic_sources):
                raise ValueError("Fontes de placar de 1998–2001 ausentes ou incoerentes")
            if year in FOUNDING_YEARS:
                actual = (tie["first_leg"], tie["return_leg"], tie["winner_home_first"],
                          tie.get("decision"), *archival_urls) if isinstance(archival_urls, list) else None
                if actual != FOUNDING_SCORES.get(key) or actual is None or tie["penalties"] is not None:
                    raise ValueError("Placar, mando, desempate ou fonte de 1995–1997 não confere")
            if year in INAUGURAL_YEARS:
                actual = (tie["first_leg"], tie["return_leg"], tie["winner_home_first"],
                          tie.get("decision"), tie["penalties"], *archival_urls) if isinstance(archival_urls, list) else None
                if actual is None or actual != INAUGURAL_SCORES.get(key):
                    raise ValueError("Placar, mando, desempate ou fonte de 1989–1994 não confere")
            if year not in (*INAUGURAL_YEARS, *FOUNDING_YEARS, *CLASSIC_HISTORICAL_YEARS) and (not isinstance(archival_urls, list)
                    or tuple(archival_urls) != (ARCHIVAL_2002_EVIDENCE.get((tie["winner"], tie["eliminated"])) if year == 2002 else ())):
                raise ValueError("Provas de placar de 2002 ausentes ou incoerentes")
            scorecards = tie.get("match_urls", [])
            required_cards = 1 if documented_club_return else (2 if year in MATCHCARD_YEARS else 0)
            if (not isinstance(scorecards, list) or len(scorecards) != required_cards
                    or not all(_is_cbf_url(url) and f"/{year}/" in urlparse(url).path
                               and "/jogos/copa-do-brasil/" in urlparse(url).path for url in scorecards)):
                raise ValueError("Fichas de ida e volta inválidas ou repetidas")
            match_ids = [urlparse(url).path.rstrip("/").rsplit("/", 1)[-1] for url in scorecards]
            if not all(i.isascii() and i.isdecimal() for i in match_ids) or len(set(match_ids)) != len(match_ids) or match_links & set(match_ids):
                raise ValueError("Fichas de ida e volta inválidas ou repetidas")
            match_links.update(match_ids)
            w, e = tie["winner"], tie["eliminated"]
            pair = {w, e}
            if len(pair) != 2 or seen & pair or not pair <= eligible_ids:
                raise ValueError("Clube duplicado ou identidade sem catálogo")
            seen |= pair
            winners.add(w)
            legs, penalties = (tie["first_leg"], tie["return_leg"]), tie["penalties"]
            if not all(map(_score_pair, legs)):
                raise ValueError("Placares de ida e volta devem conter os gols dos dois clubes")
            goals_w, goals_e = map(sum, zip(*legs))
            if year in (*HISTORICAL_AGGREGATE_YEARS, 2010, *ARCHIVAL_YEARS) and penalties is not None:
                raise ValueError("O lote documental não inclui disputa de pênaltis nesta edição")
            if year == 2008 and (penalties is None or
                    (tie.get("phase_url"), tie.get("penalty_evidence_url")) != ARCHIVAL_2008_EVIDENCE.get((w, e))):
                raise ValueError("Evidência de fase e pênaltis de 2008 ausente ou trocada")
            if year in CLASSIC_HISTORICAL_YEARS and penalties != ([4, 2] if key == (1999, "botafogo", "palmeiras") else None):
                raise ValueError("Pênaltis de 1998–2001 não correspondem à evidência da chave")
            decision = tie.get("decision")
            if (year, w, e) in ((1989, "sport", "goias"), (1993, "gremio", "flamengo"), (1995, "gremio", "flamengo"), (1996, "cruzeiro", "flamengo"), (1998, "palmeiras", "santos"), (2007, "figueirense", "botafogo"), (2009, "corinthians", "vasco")):
                away_w, away_e = ((legs[1][0], legs[0][1]) if tie["winner_home_first"]
                                  else (legs[0][0], legs[1][1]))
                valid = (decision == "away_goals" and penalties is None and goals_w == goals_e
                         and away_w > away_e)
            elif decision is not None:
                raise ValueError("Decisão por gol visitante não sustentada nesta chave")
            elif penalties is None:
                valid = goals_w > goals_e
            else:
                valid = goals_w == goals_e and _score_pair(penalties) and penalties[0] > penalties[1]
                if year in (1990, 1999, 2008, 2015, *LEGACY_YEARS):
                    # All ties in this batch used different grounds, so away goals apply.
                    away_w, away_e = ((legs[1][0], legs[0][1]) if tie["winner_home_first"]
                                      else (legs[0][0], legs[1][1]))
                    valid = valid and away_w == away_e
            if not valid:
                raise ValueError("Agregado ou pênaltis não demonstram o classificado")
            eliminations.append({**tie, "aggregate": [goals_w, goals_e]})
        if len(finalists) != 2 or winners != set(finalists):
            raise ValueError("Classificados divergem dos finalistas já validados")
        rows.append({**edition, "ties": eliminations})
    return {"scope": SCOPE, "editions": rows, "ties_documented": 2 * len(rows),
            "eliminations_documented": 2 * len(rows), "approved_results": 0,
            "ranking_authorized": False}


def build_semifinal_review(root=ROOT):
    root = Path(root)
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    clubs = {row["id"] for row in catalog["clubs"]}
    finals = [*load_documentary_accepted_copa_do_brasil_1989_1992_1997(root),
              *load_documentary_accepted_copa_do_brasil_1998_2000(root),
              *load_documentary_accepted_copa_do_brasil_2001_2003_2006(root),
              *load_documentary_accepted_copa_do_brasil_2008_2010(root),
              *load_documentary_accepted_copa_do_brasil_2011_2015(root),
              *load_documentary_accepted_copa_do_brasil_2016_2020(root),
              *load_documentary_accepted_copa_do_brasil_2021_2025(root)]
    historical_finals = load_historical_finals(root)
    batches = [
        validate_semifinals(json.loads((root / path).read_text(encoding="utf-8")), finals, clubs, years=years, historical_finals=historical_finals)
        for path, years in ((INAUGURAL_PATH, INAUGURAL_YEARS), (FOUNDING_PATH, FOUNDING_YEARS), (CLASSIC_HISTORICAL_PATH, CLASSIC_HISTORICAL_YEARS), (OLDER_HISTORICAL_PATH, OLDER_HISTORICAL_YEARS), (EARLY_HISTORICAL_PATH, EARLY_HISTORICAL_YEARS), (ARCHIVAL_2008_PATH, (2008,)), (ARCHIVAL_2009_PATH, (2009,)), (ARCHIVAL_2010_PATH, (2010,)), (ARCHIVAL_PATH, ARCHIVAL_YEARS), (PRE_LEGACY_PATH, PRE_LEGACY_YEARS), (LEGACY_PATH, LEGACY_YEARS), (HISTORIC_PATH, HISTORIC_YEARS), (EARLIER_PATH, EARLIER_YEARS), (PATH, YEARS))
    ]
    return {"scope": SCOPE, "editions": [e for b in batches for e in b["editions"]],
            "ties_documented": sum(b["ties_documented"] for b in batches),
            "eliminations_documented": sum(b["eliminations_documented"] for b in batches),
            "approved_results": 0, "ranking_authorized": False}
