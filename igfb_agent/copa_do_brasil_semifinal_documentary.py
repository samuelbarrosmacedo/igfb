"""Semifinal observations only; never feeds ranking or the public exporter."""
from datetime import date
import json
from pathlib import Path
import re
from urllib.parse import urlparse

from .candidates import ROOT
from .copa_do_brasil_2008_2010_final_acceptance import load_documentary_accepted_copa_do_brasil_2008_2010
from .copa_do_brasil_2011_2015_final_acceptance import load_documentary_accepted_copa_do_brasil_2011_2015
from .copa_do_brasil_2016_2020_final_acceptance import load_documentary_accepted_copa_do_brasil_2016_2020
from .copa_do_brasil_final_acceptance import load_documentary_accepted_copa_do_brasil_2021_2025
from .copa_do_brasil_final_review import _is_cbf_url, _score_pair

PATH = "config/copa_do_brasil_semifinal_documentary_2024_2025.json"
EARLIER_PATH = "config/copa_do_brasil_semifinal_documentary_2021_2023.json"
HISTORIC_PATH = "config/copa_do_brasil_semifinal_documentary_2018_2020.json"
LEGACY_PATH = "config/copa_do_brasil_semifinal_documentary_2016_2017.json"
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
MATCHCARD_YEARS = {2008, 2009, 2010, *ARCHIVAL_YEARS, *PRE_LEGACY_YEARS, *HISTORIC_YEARS, 2023}
YEARS = (2024, 2025)
EARLIER_YEARS = (2021, 2022, 2023)
SCOPE = "copa_do_brasil_semifinal_documentary_only"


def validate_semifinals(ledger, finals, catalog, *, years=YEARS):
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
        if year in (2008, 2009, 2010, *ARCHIVAL_YEARS, *PRE_LEGACY_YEARS, *LEGACY_YEARS, *HISTORIC_YEARS) and edition.get("independent_url") != f"https://rsssfbrasil.com/tablesae/cbr{year}.htm":
            raise ValueError("Confirmação independente ausente ou de outra edição")
        if year in LEGACY_YEARS and edition.get("regulation_url") != LEGACY_REGULATIONS[year]:
            raise ValueError("Regulamento da edição histórica ausente ou trocado")
        if year in (2008, 2009, 2010, *ARCHIVAL_YEARS, *PRE_LEGACY_YEARS) and not re.fullmatch(r"[0-9a-f]{64}", edition.get("independent_sha256", "")):
            raise ValueError("Hash da confirmação independente ausente ou inválido")
        if year == 2009 and (edition.get("regulation_reproduction_url"), edition.get("tiebreak_evidence_url")) != (
                ARCHIVAL_2009_RULE, ARCHIVAL_2009_APPLICATION):
            raise ValueError("Evidência do desempate de 2009 ausente ou trocada")
        if year == 2015 and edition.get("tiebreak_evidence_url") != PRE_LEGACY_TIEBREAK:
            raise ValueError("Fonte de desempate de 2015 ausente ou trocada")
        if year == 2011 and edition.get("phase_confirmation_url") != ARCHIVAL_2011_PHASE_SOURCE:
            raise ValueError("Confirmação histórica da fase de 2011 ausente ou trocada")
        if year == 2010 and (edition.get("phase_confirmation_url"), edition.get("phase_participants_url")) != (
                ARCHIVAL_2010_PHASE_SOURCE, ARCHIVAL_2010_PARTICIPANTS_SOURCE):
            raise ValueError("Fontes históricas da fase de 2010 ausentes ou trocadas")
        finalists = [f.club for f in finals if f.edition_id == eid and f.approved is True
                    and f.competition == "copa_do_brasil" and f.outcome in ("champion", "runner_up")]
        seen, winners, eliminations = set(), set(), []
        match_links = set()
        primary_links = set()
        for tie in edition["ties"]:
            if year in (2008, 2009, 2010, *ARCHIVAL_YEARS, *PRE_LEGACY_YEARS, *LEGACY_YEARS) and type(tie.get("winner_home_first")) is not bool:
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
            if len(pair) != 2 or seen & pair or not pair <= catalog:
                raise ValueError("Clube duplicado ou identidade sem catálogo")
            seen |= pair
            winners.add(w)
            legs, penalties = (tie["first_leg"], tie["return_leg"]), tie["penalties"]
            if not all(map(_score_pair, legs)):
                raise ValueError("Placares de ida e volta devem conter os gols dos dois clubes")
            goals_w, goals_e = map(sum, zip(*legs))
            if year in (2010, *ARCHIVAL_YEARS) and penalties is not None:
                raise ValueError("O lote documental de 2010–2013 não inclui disputa de pênaltis")
            if year == 2008 and (penalties is None or
                    (tie.get("phase_url"), tie.get("penalty_evidence_url")) != ARCHIVAL_2008_EVIDENCE.get((w, e))):
                raise ValueError("Evidência de fase e pênaltis de 2008 ausente ou trocada")
            decision = tie.get("decision")
            if year == 2009 and (w, e) == ("corinthians", "vasco"):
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
                if year in (2008, 2015, *LEGACY_YEARS):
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
    finals = [*load_documentary_accepted_copa_do_brasil_2008_2010(root),
              *load_documentary_accepted_copa_do_brasil_2011_2015(root),
              *load_documentary_accepted_copa_do_brasil_2016_2020(root),
              *load_documentary_accepted_copa_do_brasil_2021_2025(root)]
    batches = [
        validate_semifinals(json.loads((root / path).read_text(encoding="utf-8")), finals, clubs, years=years)
        for path, years in ((ARCHIVAL_2008_PATH, (2008,)), (ARCHIVAL_2009_PATH, (2009,)), (ARCHIVAL_2010_PATH, (2010,)), (ARCHIVAL_PATH, ARCHIVAL_YEARS), (PRE_LEGACY_PATH, PRE_LEGACY_YEARS), (LEGACY_PATH, LEGACY_YEARS), (HISTORIC_PATH, HISTORIC_YEARS), (EARLIER_PATH, EARLIER_YEARS), (PATH, YEARS))
    ]
    return {"scope": SCOPE, "editions": [e for b in batches for e in b["editions"]],
            "ties_documented": sum(b["ties_documented"] for b in batches),
            "eliminations_documented": sum(b["eliminations_documented"] for b in batches),
            "approved_results": 0, "ranking_authorized": False}
