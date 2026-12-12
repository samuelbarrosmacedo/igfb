"""Documentary replay of historical Libertadores semifinal groups, never scored."""
import hashlib
import re
from collections import Counter
from html import unescape
from pathlib import Path

from .candidates import ROOT
from .libertadores_1971_1980_final_review import build_review as build_earlier_final_review
from .libertadores_1981_1990_final_review import build_review as build_final_review

ARCHIVE = "docs/evidence/rsssf-libertadores-grupos-semifinais-1987.bin"
RSSSF = "https://www.rsssf.org/sacups/copa87.html"
SHA256 = "c0bf087290d188e48e1799e1d8a0d5b43051cc3a6a517933ff7ed79924f863f3"
SOURCES = (
    "https://arpa.udp.cl/uploads/r/cenfoto-udp/d/7/6/d76c6d8ed00c05b063cbdfb4f1eac5256583da2e458493ccea701a2d5f2d923f/LN_1987_09_24_flat.pdf#page=21",
    "https://1891.uy/campeonatos/11/1987/partidos?order=A&search=",
)
BR_CLUBS = {"Grêmio": "gremio", "Flamengo": "flamengo", "Guarani": "guarani", "Internacional": "internacional",
            "Cruzeiro": "cruzeiro", "Atlético Mineiro": "atletico_mg",
            "Palmeiras": "palmeiras", "São Paulo": "sao_paulo", "Botafogo": "botafogo"}
CLUBS = {
    "Universitario": ("PE", "Universitario"), "Unión Española": ("CL", "Unión Española"),
    "Millonarios": ("CO", "Millonarios"), "San Lorenzo": ("AR", "San Lorenzo"),
    "Colo Colo": ("CL", "Colo-Colo"), "Huracán": ("AR", "Huracán"),
    "Defensor": ("PE", "Defensor Lima"), "Rosario Central": ("AR", "Rosario Central"),
    "LDU Quito": ("EC", "LDU Quito"), "Alianza": ("PE", "Alianza Lima"),
    "Libertad": ("PY", "Libertad"), "Portuguesa": ("VE", "Portuguesa FC (Acarigua)"),
    "Cerro Porteño": ("PY", "Cerro Porteño"),
    "Boca Juniors": ("AR", "Boca Juniors"), "Palestino": ("CL", "Palestino"),
    "Vélez Sarsfield": ("AR", "Vélez Sarsfield"), "O'Higgins": ("CL", "O'Higgins"),
    "Deportivo Cali": ("CO", "Deportivo Cali"), "Jorge Wilstermann": ("BO", "Jorge Wilstermann"),
    "Tolima": ("CO", "Deportes Tolima"), "Nacional": ("UY", "Nacional"),
    "Atlético": ("VE", "Atlético San Cristóbal"), "Estudiantes": ("AR", "Estudiantes de La Plata"),
    "Universidad Católica": ("CL", "Universidad Católica"),
    "Univ. Los Andes": ("VE", "Universidad de Los Andes"),
    "América": ("CO", "América de Cali"), "Cobreloa": ("CL", "Cobreloa"),
    "Barcelona": ("EC", "Barcelona SC"), "Peñarol": ("UY", "Peñarol"),
    "River Plate": ("AR", "River Plate"), "Independiente": ("AR", "Independiente"),
    "El Nacional": ("EC", "El Nacional"), "Argentinos Jrs.": ("AR", "Argentinos Juniors"),
    "Blooming": ("BO", "Blooming"), "Olimpia": ("PY", "Olimpia"), "Bolívar": ("BO", "Bolívar"),
}
# Standings, retained independently of the match computation; each row is
# (played, wins, draws, losses, goals for, goals against, points).
TABLES = (
    {"América": (4, 2, 2, 0, 9, 3, 6), "Cobreloa": (4, 2, 2, 0, 8, 3, 6),
     "Barcelona": (4, 0, 0, 4, 0, 11, 0)},
    {"Peñarol": (4, 2, 1, 1, 7, 3, 5), "River Plate": (4, 1, 2, 1, 1, 2, 4),
     "Independiente": (4, 1, 1, 2, 4, 7, 3)},
)
EARLIER = {
    1971: {
        "sha256": "054b05be75e19fa4802d2a3b41177ed37e0bd6b6dd99dc285300d69b22f08c9e",
        "credit": "Pablo Ciullini, José Luis Pierrend e Karel Stokkermans / RSSSF",
        "tables": (
            {"Nacional": (4, 3, 1, 0, 9, 1, 7), "Palmeiras": (4, 2, 0, 2, 6, 7, 4),
             "Universitario": (4, 0, 1, 3, 1, 8, 1)},
            {"Estudiantes": (4, 3, 0, 1, 4, 2, 6), "Barcelona": (4, 2, 0, 2, 3, 4, 4),
             "Unión Española": (4, 1, 0, 3, 4, 5, 2)},
        ),
        "sources": (
            ("https://www.auf.org.uy/nacional-campeon-de-la-copa-libertadores-1971/",),
            ("https://gol.conmebol.com/libertadores/es/news/juan-manuel-basurco-el-sacerdote-que-hizo-historia-en-la-conmebol-libertadores",
             "https://estudiantesdelaplata.com/nuestra-historia-con-los-equipos-chilenos/"),
        ),
        "criteria": ("points", "points"),
    },
    1972: {
        "sha256": "171a255f1b24f0b7d720536c2c149eeffb9e84e39d967c99454959cc91d9de9d",
        "credit": "Pablo Ciullini e Karel Stokkermans / RSSSF",
        "tables": (
            {"Universitario": (4, 1, 2, 1, 9, 7, 4), "Nacional": (4, 1, 2, 1, 7, 7, 4),
             "Peñarol": (4, 1, 2, 1, 5, 7, 4)},
            {"Independiente": (4, 2, 1, 1, 4, 2, 5), "São Paulo": (4, 1, 2, 1, 2, 3, 4),
             "Barcelona": (4, 0, 3, 1, 2, 3, 3)},
        ),
        "sources": (
            ("https://universitario.pe/noticias/a-48-anos-de-la-primera-final-de-la-copa-libertadores",
             "https://www.1891.uy/partidos?official=S&order=A&year=1972"),
            ("https://cuantovan.com/edicion/copa-libertadores-1972",
             "https://www.spfcpedia.com.br/ebooks/site/guia-historico-da-conmebol-libertadores-2025.pdf#page=44"),
        ),
        "criteria": ("goal_difference", "points"),
        "interrupted_score_upheld": {2: ("Independiente", "Barcelona", 1, 0)},
    },
    1973: {
        "sha256": "20dd443bed918995460679f33d90f08b3a7225f8ac5868c3f5f69609e41c6d05",
        "credit": "Pablo Ciullini e Martin Harris / RSSSF",
        "tables": (
            {"Independiente": (4, 2, 1, 1, 5, 3, 5), "San Lorenzo": (4, 1, 2, 1, 4, 3, 4),
             "Millonarios": (4, 1, 1, 2, 1, 4, 3)},
            {"Colo Colo": (4, 2, 1, 1, 10, 9, 5), "Cerro Porteño": (4, 2, 0, 2, 8, 9, 4),
             "Botafogo": (4, 1, 1, 2, 8, 8, 3)},
        ),
        "sources": (
            ("https://clubaindependiente.com.ar/futbol/titulos/libertadores1973",),
            ("https://www.memoriachilena.gob.cl/archivos2/pdfs/MC0037377.pdf#page=191",),
        ),
        "criteria": ("points", "points"),
    },
    1974: {
        "sha256": "3e372e1aeb0f5be532406ca16b42917aaeadfd4c111789a69ea8e1c434ce40c1",
        "credit": "John Beuker e Pablo Ciullini / RSSSF",
        "tables": (
            {"Independiente": (4, 2, 2, 0, 8, 4, 6), "Peñarol": (4, 1, 2, 1, 7, 5, 4),
             "Huracán": (4, 0, 2, 2, 2, 8, 2)},
            {"São Paulo": (4, 3, 1, 0, 9, 0, 7), "Millonarios": (4, 2, 1, 1, 5, 5, 5),
             "Defensor": (4, 0, 0, 4, 1, 10, 0)},
        ),
        "sources": (
            ("https://1891.uy/campeonatos/11/1974/partidos",),
            ("https://www.saopaulofc.net/almanaque-relacao-de-jogos-do-masculino/",
             "https://www.spfcpedia.com.br/ebooks/site/jogos-e-gols_chicao.pdf#page=2"),
        ),
        "criteria": ("points", "points"),
    },
    1975: {
        "sha256": "73358a02395e0ec8eed21fd737540a6b42f8c40a596aa9aad0d2261ae5a93d76",
        "credit": "John Beuker e Pablo Ciullini / RSSSF",
        "tables": (
            {"Unión Española": (4, 2, 1, 1, 7, 6, 5), "Universitario": (4, 1, 2, 1, 4, 4, 4),
             "LDU Quito": (4, 1, 1, 2, 5, 6, 3)},
            {"Independiente": (4, 2, 0, 2, 5, 4, 4), "Rosario Central": (4, 2, 0, 2, 5, 5, 4),
             "Cruzeiro": (4, 2, 0, 2, 5, 6, 4)},
        ),
        "sources": (
            ("https://unionespanola.cl/a-50-anos-de-una-noche-historica-el-triunfo-de-union-espanola-en-la-primera-final-de-la-copa-libertadores-1975/",
             "https://www.daleucampeon.com/Libertadores1975.htm"),
            ("https://clubaindependiente.com.ar/futbol/noticias/1591484386_a-45-anos-de-una-gran-hazana-copera",),
        ),
        "criteria": ("points", "goal_difference"),
    },
    1976: {
        "sha256": "06fbfebc4da1c096fc938f9048c965fdf6dd4176adb6ccd30f2f78ec8b92bf56",
        "credit": "John Beuker e Pablo Ciullini / RSSSF",
        "tables": (
            {"Cruzeiro": (4, 4, 0, 0, 18, 3, 8), "LDU Quito": (4, 1, 0, 3, 4, 10, 2),
             "Alianza": (4, 1, 0, 3, 4, 13, 2)},
            {"River Plate": (4, 2, 1, 1, 4, 1, 5), "Independiente": (4, 2, 1, 1, 2, 1, 5),
             "Peñarol": (4, 1, 0, 3, 1, 5, 2)},
        ),
        "sources": (
            ("https://hemeroteca-pdf.bn.gov.br/030678/per030678_1976_07077.pdf#page=8",
             "https://historialblanquiazul.com/1976/05/20/cruzeiro-7-alianza-lima-1/"),
            ("https://todoriver.com.ar/partidos/?tr_match=3354",
             "https://historia.orgullorojo.com/competicion/copa-libertadores-1976"),
        ),
        "criteria": ("points", "won_playoff"),
        "playoffs": {2: ("River Plate", "Independiente", False)},
    },
    1977: {
        "sha256": "936b958b47e8608d1b06341a0f7cf1425a418958c0fba0b4f4d23a79f06ef827",
        "credit": "John Beuker e Pablo Ciullini / RSSSF",
        "tables": (
            {"Boca Juniors": (4, 2, 2, 0, 4, 2, 6), "Deportivo Cali": (4, 0, 3, 1, 3, 4, 3),
             "Libertad": (4, 1, 1, 2, 2, 3, 3)},
            {"Cruzeiro": (4, 3, 1, 0, 7, 1, 7), "Internacional": (4, 1, 1, 2, 2, 5, 3),
             "Portuguesa": (4, 1, 0, 3, 5, 8, 2)},
        ),
        "sources": (
            ("https://mail.historiadeboca.com.ar/copa-libertadores-1977/1977/105.html",),
            ("https://hemeroteca.ciasc.sc.gov.br/oestadofpolis/1977/EST197718754.pdf#page=13",
             "https://bibdig.biblioteca.unesp.br/server/api/core/bitstreams/b6c744d9-4f9e-4729-bf24-fdecf3f76a5a/content#page=12"),
        ),
        "criteria": ("points", "points"),
    },
    1978: {
        "sha256": "d947d8b0896184a423b6590e6598f30665995d67d87885fff0d417e1b94ca506",
        "credit": "John Beuker e Pablo Ciullini / RSSSF",
        "tables": (
            {"Boca Juniors": (4, 3, 1, 0, 7, 2, 7), "River Plate": (4, 1, 1, 2, 1, 3, 3),
             "Atlético Mineiro": (4, 1, 0, 3, 3, 6, 2)},
            {"Deportivo Cali": (4, 3, 1, 0, 12, 4, 7), "Cerro Porteño": (4, 1, 1, 2, 4, 9, 3),
             "Alianza": (4, 1, 0, 3, 7, 10, 2)},
        ),
        "sources": (
            ("https://atletico.com.br/galo-ira-enfrentar-o-river-plate-na-libertadores/",
             "https://mail.historiadeboca.com.ar/copa-libertadores-1978/1978/104.html"),
            ("https://www.abc.com.py/deportes/futbol/la-vergonzosa-eliminacion-del-78-1751115.html",
             "https://historialblanquiazul.com/temporada-1978/"),
        ),
        "criteria": ("points", "points"),
    },
    1979: {
        "sha256": "8a2df8105a8d0725fa85498fcdce3c36abf837402d63dd942ca39c3c9f13cca5",
        "credit": "John Beuker e Pablo Ciullini / RSSSF",
        "tables": (
            {"Boca Juniors": (4, 2, 1, 1, 3, 1, 5), "Independiente": (4, 2, 1, 1, 2, 2, 5),
             "Peñarol": (4, 0, 2, 2, 0, 2, 2)},
            {"Olimpia": (4, 3, 1, 0, 8, 2, 7), "Guarani": (4, 0, 3, 1, 4, 5, 3),
             "Palestino": (4, 0, 2, 2, 2, 7, 2)},
        ),
        "sources": (
            ("https://historiadeboca.com.ar/partido/boca-1-independiente-0-copa-libertadores-1979/1815.html",),
            ("https://hemeroteca.ciasc.sc.gov.br/oestadofpolis/1979/EST197919410A.pdf#page=9",
             "https://repositorio.uchile.cl/bitstream/handle/2250/193479/Tesis%20-%20las-venas-abiertas-de-la-copa-libertadores.pdf?isAllowed=y&sequence=1#page=46"),
        ),
        "criteria": ("won_playoff", "points"),
        "playoffs": {1: ("Boca Juniors", "Independiente", True)},
    },
    1980: {
        "sha256": "c0d908721c3a32531f408432a66eb73dd3c6f11acdb208caa9b35a4e4aeb5141",
        "credit": "John Beuker e Pablo Ciullini / RSSSF",
        "tables": (
            {"Internacional": (4, 2, 2, 0, 4, 1, 6), "América": (4, 0, 4, 0, 0, 0, 4),
             "Vélez Sarsfield": (4, 0, 2, 2, 1, 4, 2)},
            {"Nacional": (4, 3, 1, 0, 5, 1, 7), "Olimpia": (4, 2, 1, 1, 4, 2, 5),
             "O'Higgins": (4, 0, 0, 4, 0, 6, 0)},
        ),
        "sources": (
            ("https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1980/07/DIARIO_DA_MANHA_1980_07_02.pdf#page=21",
             "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1980/06/DIARIO_DA_MANHA_1980_06_26.pdf#page=8"),
            ("https://www.auf.org.uy/nacional-campeon-de-la-copa-libertadores-1980/",),
        ),
        "criteria": ("points", "points"),
        "annotated_venues": {2: (("O'Higgins", "Nacional"), ("O'Higgins", "Olimpia"))},
    },
    1981: {
        "sha256": "f0c3bb4747e663fd0df4bc479c6e5011b7be7d305cb21b3261105218b0d22553",
        "credit": "John Beuker e Pablo Ciullini / RSSSF",
        "tables": (
            {"Flamengo": (4, 4, 0, 0, 10, 2, 8), "Deportivo Cali": (4, 1, 1, 2, 2, 5, 3),
             "Jorge Wilstermann": (4, 0, 1, 3, 3, 8, 1)},
            {"Cobreloa": (4, 3, 1, 0, 9, 5, 7), "Nacional": (4, 0, 3, 1, 5, 6, 3),
             "Peñarol": (4, 0, 2, 2, 4, 7, 2)},
        ),
        "sources": (
            ("https://gol.conmebol.com/libertadores/pt-br/news/la-conmebol-libertadores-1981-el-flamengo-de-zico-rumbo-la-gloria",),
            ("https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1981/10/DIARIO_DA_MANHA_1981_10_02.pdf#page=19",
             "https://1891.uy/partidos?type=I&year=1981"),
        ),
        "criteria": ("points", "points"),
    },
    1982: {
        "sha256": "e51e0eb0d35c9f8b5876b68ce96f0572ad1e70019a6ab1809b40a06f35e81987",
        "credit": "John Beuker e Pablo Ciullini / RSSSF",
        "tables": (
            {"Peñarol": (4, 4, 0, 0, 8, 3, 8), "Flamengo": (4, 2, 0, 2, 7, 4, 4),
             "River Plate": (4, 0, 0, 4, 5, 13, 0)},
            {"Cobreloa": (4, 2, 1, 1, 5, 2, 5), "Olimpia": (4, 1, 2, 1, 4, 3, 4),
             "Tolima": (4, 1, 1, 2, 2, 6, 3)},
        ),
        "sources": (
            ("https://1891.uy/partidos?order=A&type=I&win=G&year=1982",),
            ("https://repositorio.uchile.cl/bitstream/handle/2250/112755/FI-Vidal%20Joaqu%C3%ADn.pdf%3Bsequence%3D1#page=152",
             "https://museocobreloa.blogspot.com/1982/11/1982-copa-libertadores-cobreloa-1.html"),
        ),
        "criteria": ("points", "points"),
    },
    1983: {
        "sha256": "105f3c01e5aed43f47f86c28abe15a1be403d7042a335d0b9ea6d1c89367e504",
        "credit": "John Beuker e Pablo Ciullini / RSSSF",
        "tables": (
            {"Peñarol": (4, 3, 1, 0, 5, 1, 7), "Nacional": (4, 2, 0, 2, 8, 6, 4),
             "Atlético": (4, 0, 1, 3, 2, 8, 1)},
            {"Grêmio": (4, 2, 1, 1, 7, 6, 5), "Estudiantes": (4, 1, 2, 1, 6, 5, 4),
             "América": (4, 1, 1, 2, 2, 4, 3)},
        ),
        "sources": (
            ("https://1891.uy/campeonatos/11/1983/partidos", "https://deportivotachira.com/nuestra-historia/"),
            ("https://gremio.net/titulos/titulo/41", "https://1891.uy/campeonatos/11/1983/partidos"),
        ),
        "criteria": ("points", "points"),
    },
    1984: {
        "sha256": "b194b8c6f1f05b426462f71ed23f9c87f7cfc2294a8774e80d1b62f7ada5572f",
        "credit": "John Beuker e Pablo Ciullini / RSSSF",
        "tables": (
            {"Independiente": (4, 2, 2, 0, 4, 2, 6), "Nacional": (3, 1, 1, 1, 3, 2, 3),
             "Universidad Católica": (3, 0, 1, 2, 1, 4, 1)},
            {"Grêmio": (4, 3, 0, 1, 14, 5, 6), "Flamengo": (4, 3, 0, 1, 9, 7, 6),
             "Univ. Los Andes": (4, 0, 0, 4, 2, 13, 0)},
        ),
        "sources": (
            ("https://clubaindependiente.com.ar/futbol/noticias/1564275044_35-anos-de-la-septima",
             "https://www.chilenosentorneosconmebol.cl/1980/01/partidos-en-competencias-conmebol-1980.html"),
            ("https://gremiopedia.com.br/wiki/Ficha_T%C3%A9cnica%3AGr%C3%AAmio_0_x_0_Flamengo_-_19/07/1984",),
        ),
        "criteria": ("points", "drawn_playoff_then_goal_difference"),
        "unplayed": {1: ("Universidad Católica", "Nacional")},
        "playoffs": {2: ("Grêmio", "Flamengo", False)},
    },
    1985: {
        "sha256": "e9da32cf1fa4451fdc401d1486b5e572e1bb0a1f134b96d025447f2a91e90816",
        "credit": "Pablo Ciullini e Karel Stokkermans / RSSSF",
        "tables": (
            {"América": (4, 2, 1, 1, 10, 3, 5), "El Nacional": (4, 2, 0, 2, 4, 7, 4),
             "Peñarol": (4, 1, 1, 2, 3, 7, 3)},
            {"Argentinos Jrs.": (4, 2, 2, 0, 6, 4, 6), "Independiente": (4, 1, 2, 1, 6, 5, 4),
             "Blooming": (4, 0, 2, 2, 2, 5, 2)},
        ),
        "sources": (
            ("https://1891.uy/partidos?order=D&type=I&year=1985",
             "https://www.winsports.co/futbol-internacional/noticias/conoce-aqui-los-hechos-mas-destacados-de-los-equipos-colombianos-en-la-libertadores-12452"),
            ("https://argentinosjuniors.com.ar/el-club/titulos/",),
        ),
        "criteria": ("points", "points"),
    },
    1986: {
        "playoffs": {1: ("River Plate", "Argentinos Jrs.", True)},
        "sha256": "e693df19ccfcc0cb7d5bed732815e176a8aa75658ffd73074a2b515f96519be0",
        "credit": "Pablo Ciullini, Karel Stokkermans e John Beuker / RSSSF",
        "tables": (
            {"River Plate": (4, 2, 1, 1, 7, 3, 5), "Argentinos Jrs.": (4, 2, 1, 1, 3, 1, 5),
             "Barcelona": (4, 1, 0, 3, 2, 8, 2)},
            {"América": (4, 2, 1, 1, 4, 4, 5), "Olimpia": (4, 1, 2, 1, 5, 4, 4),
             "Bolívar": (4, 1, 1, 2, 5, 6, 3)},
        ),
        "sources": (
            ("https://www.clarin.com/deportes/river-argentinos-juniors-libertadores-recuerdo-partido-historico-1986_0_a3QGr8_Yo.amp.html",
             "https://www.minutouno.com/a-21-la-primera-copa-libertadores-river-n55310"),
            ("https://www.americadecali.com/pages/timeline-club",
             "https://josecarluccio.blogspot.com/2007/09/copa-libertadores-de-amrica-1986.html?m=0"),
        ),
        "criteria": ("drawn_playoff_then_goal_difference", "points"),
    },
}
MATCH = r"^\s*(?:\d{1,2} [A-Za-z]{3}|[A-Za-z]{3}\s+\d{1,2}): (.+?) - (.+?)\s+(\d+)-(\d+)\s*$"


def _identity(club):
    if club in BR_CLUBS:
        return {"country": "BR", "club_id": BR_CLUBS[club]}
    country, name = CLUBS[club]
    return {"country": country, "name": name}


def _replay(block, expected, tiebreak, unplayed=None, playoff_teams=None):
    games, seen, tally = [], set(), {c: Counter() for c in expected}
    for a, b, s, t in re.findall(MATCH, block, flags=re.MULTILINE):
        if a not in tally or b not in tally or a == b or (a, b) in seen:
            raise ValueError("Partida duplicada ou clube fora do grupo")
        seen.add((a, b))
        s, t = int(s), int(t)
        for club, own, opp in ((a, s, t), (b, t, s)):
            k = tally[club]
            k["played"] += 1
            k["gf"] += own
            k["ga"] += opp
            k["wins" if own > opp else "draws" if own == opp else "losses"] += 1
            k["points"] += 2 if own > opp else 1 if own == opp else 0
        games.append({"home": _identity(a), "away": _identity(b), "score": [s, t]})
    scheduled = {(a, b) for a in expected for b in expected if a != b}
    omitted = re.findall(r"^[ \t]*(.+?) - (.+?)[ \t]+n/p[ \t]*$", block, flags=re.MULTILINE)
    if omitted != ([unplayed] if unplayed else []) or seen != scheduled.difference(omitted):
        raise ValueError("Grupo incompleto ou partida não disputada sem documentação")
    keys = ("played", "wins", "draws", "losses", "gf", "ga", "points")
    if any(tuple(tally[c][k] for k in keys) != row for c, row in expected.items()):
        raise ValueError("Os jogos não reproduzem a tabela histórica")
    # Only use standings criteria substantiated for these specific groups.
    order = sorted(tally, key=lambda c: (tally[c]["points"], tally[c]["gf"] - tally[c]["ga"]),
                   reverse=True)
    if tiebreak == "won_playoff":
        if not playoff_teams or set(playoff_teams) != set(order[:2]):
            raise ValueError("Equipes do jogo extra divergem das líderes do grupo")
        order[:2] = playoff_teams
    a, b = (tally[c] for c in order[:2])
    by_diff = a["points"] == b["points"] and a["gf"] - a["ga"] > b["gf"] - b["ga"]
    by_points = a["points"] > b["points"]
    if not ((tiebreak in {"goal_difference", "drawn_playoff_then_goal_difference"} and by_diff)
            or (tiebreak == "points" and by_points)
            or (tiebreak == "won_playoff" and a["points"] == b["points"] > tally[order[2]]["points"])):
        raise ValueError("Classificado não confirmado pela evidência do grupo")
    return {"qualifier": _identity(order[0]), "qualification": tiebreak,
            "matches": games, "standings": [{"club": _identity(c), **dict(zip(keys, expected[c]))}
                                            for c in order]}


def validate_1987(raw, finalists):
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Original RSSSF diferente do documento conferido")
    raw_text = unescape(re.sub(r"<[^>]+>", "", raw.decode("latin1")))
    body = raw_text.split("\nSemi-Finals\n", 1)[1].split("\nFinal ", 1)[0]
    blocks = re.split(r"^Group [12]\s*$", body, flags=re.MULTILINE)
    if len(blocks) != 3:
        raise ValueError("Esperados dois grupos semifinais")
    groups = []
    for i, (block, expected, criterion, source) in enumerate(
            zip(blocks[1:], TABLES, ("goal_difference", "points"), SOURCES, strict=True), 1):
        groups.append({"group": i, "source_urls": [source], **_replay(block, expected, criterion)})
    if {tuple(sorted(c.items())) for c in finalists} != {
            tuple(sorted(g["qualifier"].items())) for g in groups}:
        raise ValueError("Os classificados divergem da final documental de 1987")
    return {"scope": "libertadores_semifinal_groups_documentary_only",
            "editions": [{"year": 1987, "edition_id": "libertadores:1987", "groups": groups,
                          "source_url": RSSSF, "source_sha256": SHA256,
                          "source_credit": "Pablo Ciullini e Karel Stokkermans / RSSSF"}],
            "groups_documented": 2, "groups_expected": 34,
            "matches_documented": sum(len(g["matches"]) for g in groups),
            "approved_results": 0, "ranking_authorized": False}


def validate_earlier(year, raw, finalists):
    record = EARLIER[year]
    if hashlib.sha256(raw).hexdigest() != record["sha256"]:
        raise ValueError("Original RSSSF diferente do documento conferido")
    raw_text = unescape(re.sub(r"<[^>]+>", "", raw.decode("latin1")))
    body = raw_text.split("\nSemi-Finals\n", 1)[1].split("\nFinal ", 1)[0]
    blocks = re.split(r"^Group [12]\s*$", body, flags=re.MULTILINE)
    if len(blocks) != 3:
        raise ValueError("Esperados dois grupos semifinais")
    groups = []
    for i, (block, table, rule, sources) in enumerate(zip(
            blocks[1:], record["tables"], record["criteria"], record["sources"], strict=True), 1):
        ordinary, marker, playoff = block.partition("First Place Playoff")
        if bool(marker) != (rule in {"drawn_playoff_then_goal_difference", "won_playoff"}):
            raise ValueError("Jogo extra não corresponde ao formato conferido")
        unplayed = record.get("unplayed", {}).get(i)
        for home, away in record.get("annotated_venues", {}).get(i, ()):
            pattern = rf"({re.escape(home)} - {re.escape(away)}[ \t]+\d+-\d+)[ \t]+\[in Santiago\]"
            ordinary, count = re.subn(pattern, r"\1", ordinary)
            if count != 1:
                raise ValueError("Anotação de local não confirmada")
        interruption = record.get("interrupted_score_upheld", {}).get(i)
        if interruption:
            home, away, hg, ag = interruption
            token = (rf"({re.escape(home)} - {re.escape(away)})[ \t]+abd[ \t]+"
                     rf"\[{re.escape(away)} abandoned at {hg}-{ag}; result stood\][ \t]*$")
            ordinary, count = re.subn(token, rf"\g<1> {hg}-{ag}", ordinary, flags=re.MULTILINE)
            if count != 1:
                raise ValueError("Resultado mantido da partida interrompida não confirmado")
        playoff_config = record.get("playoffs", {}).get(i)
        group = _replay(ordinary, table, rule, unplayed, playoff_config[:2] if playoff_config else None)
        if interruption:
            affected = [g for g in group["matches"] if g["home"] == _identity(home) and g["away"] == _identity(away)]
            if len(affected) != 1 or affected[0]["score"] != [hg, ag]:
                raise ValueError("Partida interrompida não reconciliada com a tabela")
            affected[0]["status"] = "interrupted_score_upheld"
        if unplayed:
            group["unplayed"] = {"home": _identity(unplayed[0]), "away": _identity(unplayed[1])}
        if marker and rule == "won_playoff":
            a, b, after_extra_time = playoff_config
            extra = r"[ \t]+aet" if after_extra_time else ""
            pattern = rf"{re.escape(a)} - {re.escape(b)}[ \t]+1-0{extra}[ \t]*$"
            if not re.search(pattern, playoff, re.MULTILINE) or group["qualifier"] != _identity(a):
                raise ValueError("Vitória no jogo extra não confirmada")
            key = "score_after_extra_time" if after_extra_time else "score"
            group["playoff"] = {"teams": [_identity(a), _identity(b)],
                                key: [1, 0], "qualifier": _identity(a)}
        elif marker:
            a, b, after_extra_time = playoff_config
            extra = r" \(aet\)" if after_extra_time else ""
            pattern = (rf"{re.escape(a)} - {re.escape(b)}[ \t]+0-0{extra}\s*"
                       rf"{re.escape(a)} qualify due to better goal difference in group")
            if not re.search(pattern, playoff) or group["qualifier"] != _identity(a):
                raise ValueError("Desempate ou classificado não confirmado")
            score_key = "score_after_extra_time" if after_extra_time else "score"
            group["playoff"] = {"teams": [_identity(a), _identity(b)],
                                score_key: [0, 0], "qualifier": _identity(a)}
        groups.append({"group": i, "source_urls": list(sources), **group})
    if {tuple(sorted(c.items())) for c in finalists} != {
            tuple(sorted(g["qualifier"].items())) for g in groups}:
        raise ValueError("Os classificados divergem da final documental")
    return {"year": year, "edition_id": f"libertadores:{year}", "groups": groups,
            "source_url": f"https://www.rsssf.org/sacups/copa{year % 100:02d}.html",
            "source_sha256": record["sha256"], "source_credit": record["credit"]}


def build_semifinal_group_review(root=ROOT):
    root = Path(root)
    finals = {e["year"]: [e["final"][role] for role in ("champion", "runner_up")]
              for review in (build_earlier_final_review, build_final_review)
              for e in review(root=root)["editions"]}
    report = validate_1987((root / ARCHIVE).read_bytes(), finals[1987])
    report["editions"][:0] = [
        validate_earlier(year, (root / ARCHIVE.replace("1987", str(year))).read_bytes(), finals[year])
        for year in EARLIER
    ]
    groups = [g for e in report["editions"] for g in e["groups"]]
    report["groups_documented"] = len(groups)
    report["matches_documented"] = sum(len(g["matches"]) for g in groups)
    report["interrupted_scores_upheld"] = sum(
        match.get("status") == "interrupted_score_upheld" for g in groups for match in g["matches"]
    )
    report["playoffs_documented"] = sum("playoff" in g for g in groups)
    return report
