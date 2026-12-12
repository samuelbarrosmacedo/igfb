"""Finite Libertadores semifinals. Foreign clubs have no IGFB IDs or results."""
from datetime import date
import json
from pathlib import Path
from urllib.parse import urlparse

from .candidates import ROOT
from .copa_do_brasil_final_review import _score_pair
from .libertadores_1981_1990_final_acceptance import load_documentary_accepted_libertadores_1981_1990
from .libertadores_1981_1990_final_review import build_review as build_1981_1990_final_review
from .libertadores_1991_1995_final_acceptance import load_documentary_accepted_libertadores_1991_1995
from .libertadores_1991_1995_final_review import build_review as build_1991_1995_final_review
from .libertadores_1996_2000_final_acceptance import load_documentary_accepted_libertadores_1996_2000
from .libertadores_1996_2000_final_review import build_review as build_1996_2000_final_review
from .libertadores_2001_2005_final_acceptance import load_documentary_accepted_libertadores_2001_2005
from .libertadores_2001_2005_final_review import build_review as build_2001_2005_final_review
from .libertadores_2006_2010_final_acceptance import load_documentary_accepted_libertadores_2006_2010
from .libertadores_2006_2010_final_review import build_review as build_2006_2010_final_review
from .libertadores_2011_2015_final_acceptance import load_documentary_accepted_libertadores_2011_2015
from .libertadores_2011_2015_final_review import build_review as build_early_final_review
from .libertadores_2016_2020_final_acceptance import load_documentary_accepted_libertadores_2016_2020
from .libertadores_2016_2020_final_review import build_review as build_prior_final_review
from .libertadores_final_acceptance import load_documentary_accepted_libertadores_finals
from .libertadores_final_review import build_review as build_final_review

PATH = "config/libertadores_semifinal_documentary_2023_2025.json"
PRIOR_PATH = 'config/libertadores_semifinal_documentary_2019_2020.json'
PRIOR_YEARS = tuple(range(1988, 2021))
PRE_1991_YEARS = (1988, 1989, 1990)
PRE_1991_PATH = "config/libertadores_semifinal_documentary_1988_1990.json"
PRE_1995_YEARS = (1991, 1992, 1993, 1994)
PRE_1995_PATH = "config/libertadores_semifinal_documentary_1991_1994.json"
PRE_1999_YEARS = (1995, 1996, 1997, 1998)
PRE_1999_PATH = "config/libertadores_semifinal_documentary_1995_1998.json"
PRE_2003_YEARS = (1999, 2000, 2001, 2002)
PRE_2003_PATH = "config/libertadores_semifinal_documentary_1999_2002.json"
PRE_2007_YEARS = (2003, 2004, 2005, 2006)
PRE_2007_PATH = "config/libertadores_semifinal_documentary_2003_2006.json"
PRE_2011_YEARS = (2007, 2008, 2009, 2010)
PRE_2011_PATH = "config/libertadores_semifinal_documentary_2007_2010.json"
HISTORIC_YEARS = (2011, 2012, 2013, 2014)
HISTORIC_PATH = "config/libertadores_semifinal_documentary_2011_2014.json"
AWAY_RULE_2011 = 'https://www1.folha.uol.com.br/especial/2011/libertadores/regulamento.shtml'
HISTORIC_PENALTIES = {
    (1989, ('PY', 'Olimpia'), ('BR', 'internacional')): [5, 3],
    (1990, ('PY', 'Olimpia'), ('CO', 'Atlético Nacional')): [2, 1],
    (1990, ('EC', 'Barcelona de Guayaquil'), ('AR', 'River Plate')): [4, 3],
    (1992, ('AR', "Newell's Old Boys"), ('CO', 'América de Cali')): [11, 10],
    (1994, ('BR', 'sao_paulo'), ('PY', 'Olimpia')): [4, 3],
    (1994, ('AR', 'Vélez Sarsfield'), ('CO', 'Junior de Barranquilla')): [5, 4],
    (1995, ('CO', 'Atlético Nacional'), ('AR', 'River Plate')): [8, 7],
    (1997, ('BR', 'cruzeiro'), ('CL', 'Colo Colo')): [4, 1],
    (1998, ('EC', 'Barcelona de Guayaquil'), ('PY', 'Cerro Porteño')): [4, 3],
    (2000, ('BR', 'palmeiras'), ('BR', 'corinthians')): [5, 4],
    (2001, ('AR', 'Boca Juniors'), ('BR', 'palmeiras')): [3, 2],
    (2002, ('PY', 'Olimpia'), ('BR', 'gremio')): [5, 4],
    (2004, ("AR", "Boca Juniors"), ("AR", "River Plate")): [5, 4],
    (2013, ("BR", "atletico_mg"), ("AR", "Newell's Old Boys")): [3, 2]}
FIRST_YEARS = (2015, 2016)
FIRST_PATH = "config/libertadores_semifinal_documentary_2015_2016.json"
OLDER_YEARS = (2017, 2018)
OLDER_PATH = 'config/libertadores_semifinal_documentary_2017_2018.json'
AWAY_RULE_2018 = 'https://cdn.conmebol.com/wp-content/uploads/documents/reglamento-conmebol-libertadores-2018-espanol.pdf#page=31'
PRIOR_SHA256 = {
    1988: 'a1e3fa3e15f612b5662957481f5be084baab4bd703fed4618c98d0cca5bd6e79',
    1989: '0eae12853857340050f3c234b08328fd29da4c28e03983b4c835e6470e8cd2b4',
    1990: '0f68bb8a3a5e584a555d2a2c57e2cd27f2aaa60958cd05571417bdeccf750299',
    1991: 'd4ed667797444939a4f8e7e59e4c0f537cba407d219730f482edda3ae8d7c0d7',
    1992: '025d81e00e322376fd29ca2caa632f0cbb11cdca626bbf3d3d6b633d69e6b518',
    1993: '1803bdda500c726aa435d030af1a97781fc86ec6e534b2564d17cab60f9ad651',
    1994: '8a7fb07c04f465124eb2550c9c51c1eca7d76697c4a4adc90bbd0ce6c0a40f46',
    1995: '6f9612243b16453ef84730b73b3cbe1d1cb8577c618ea347dc9cf1f52bb03b1f',
    1996: '77a65149ce8199a2561f10a463419bc492fa2c7d8f2061e084feb859141ddb9d',
    1997: '2fdf1d963b24d44631632763507c23e3a5eb19877516a359a5e6d5ea90f507f7',
    1998: '9421a31b6d052ba515eea51fb6b277237cf11853b7c34d4b85c192edf70476da',
    1999: '613d018c6234bdde3fb6aea8ad5586023800e936f71ab996350d1b5eaa1bfe1f', 2000: '5776b19577a6fb9a879e5c1e6a94955ca6a134974c3dce9a1bd0782ffab2bffb', 2001: '6175445fb87bc7770448cfae0e187ae727f766c38c1b49891d6412ad9058c04a', 2002: 'e63520b0340a3290023d29d96e422e01ee4a0f7810b8b2936dcbf7bc55197f53', 2003: 'a7814c8fd609fe34fe6201ff703b24862a6200aa11dab4aa5eedf29fec47cefb', 2004: '2debf9d167b47d09322d83051af8aaa64eaa7bdd93113dc80d35209a15463c3d', 2005: '15c5dc4010a61f87ec246e51455fd3993d3d809ce3e4fbf84ebacffe1c0efb66', 2006: '6ca152db3fcb2d17025057772bd9a5bb53ccfbd5a055ea5c4b160b97e4e21285', 2007: '8e0ebce184795258179409594d2b79f98aca80d6000165980049ab0318a61cae', 2008: 'b519d7211a9682f6622d93eb40fe6d472406089a3ae14f48b7400ea25ec38c77', 2009: '987fea9b06a2746e6bd4d3f2f98aa62f6e0c5b4ccb4d3f7854524f8ad343dbaf', 2010: '1b72117aafafa19d4b54877c446799f033f7cc581409abd53cdfff56714e3c5c', 2011: '1c627a9cdb4ddc061aafe7b662dc4af16f807d1f6ceb21d8123a224875a3ce29', 2012: '330961fe8421eaba8071ab3628523f03faf79fc6e92c049bb336c19ebdde4b7b', 2013: 'f0e0c62cb8e54d593b2c448bb5d82359baba964b8b03c20d3fcb7f8d0671de75', 2014: '763844adf5ea66fb5538cb862dc9773990138caf0b833b6fefc4b13c6ea04aba', 2015: '3dd7f6f2c7668895403a0049778b948ce796d4275fc60418ed27fd52184fbf0b', 2016: '17804e5eec6da387d205ff1cc92637d905bf0ee0bda6fbf62030eef9138895cc', 2017: '90526683b581db3759f64b5c6865240125ceff27ab2c6dc23b1e5c6fd998ff61', 2018: '456508c5edfc2e7f7255350fb03881fcb2361b3a0c648e716ac364446ac39ec7', 2019: '30fc0c62d22d973d9d9fcb1bc6e2d846eb890674969b82a443c9a383a002d8ea', 2020: 'bdf3692b1c9918d6f5fe9c6fc8bf7aa71d4d44f520c18aba4e68e97c1a90e217'}
PRIOR_TIES = {
    (1988, ('UY', 'Nacional de Montevideo'), ('CO', 'América de Cali')): ([1, 0], [1, 1], ['https://nacional.uy/noticias/un-nuevo-aniversario-de-la-conmebol-libertadores-1988']),
    (1988, ('AR', "Newell's Old Boys"), ('AR', 'San Lorenzo')): ([1, 0], [2, 1], ['https://www.lacapital.com.ar/ovacion/la-historia-newells-la-instancia-semifinales-la-copa-libertadores-n433615.html', 'https://contenidos1.sanlorenzo.com.ar/club/historia']),
    (1989, ('CO', 'Atlético Nacional'), ('UY', 'Danubio')): ([0, 0], [6, 0], ['https://atlnacional.com.co/nacional-contra-uruguayos/']),
    (1989, ('PY', 'Olimpia'), ('BR', 'internacional')): ([0, 1], [3, 2], ['https://www.abc.com.py/deportes/futbol/olimpia/2020/05/17/el-dia-que-aparecio-la-estirpe-copera/', 'https://www.abc.com.py/deportes/futbol/olimpia/2021/06/01/olimpia-contra-su-rival-de-octavos/']),
    (1990, ('PY', 'Olimpia'), ('CO', 'Atlético Nacional')): ([2, 1], [2, 3], ['https://www.vssports.com.py/versus/2022/02/24/olimpia-vs-atletico-nacional-una-rivalidad-copera-con-mucha-historia', 'https://cihf.com.ar/wp-content/uploads/2025/06/Boletin5.pdf#page=13']),
    (1990, ('EC', 'Barcelona de Guayaquil'), ('AR', 'River Plate')): ([0, 1], [1, 0], ['https://www.barcelonasc.com.ec/atajada-carlos-luis-morales/']),
    (1991, ('CL', 'Colo Colo'), ('AR', 'Boca Juniors')): ([0, 1], [3, 1], ['https://memoriacolocolina.cl/wp-content/uploads/2021/05/la-epoca-cc-campeon.pdf#page=9']),
    (1991, ('PY', 'Olimpia'), ('CO', 'Atlético Nacional')): ([0, 0], [1, 0], ['https://biblioarchivo.bogota.gov.co/opac-tmpl/IMG_CINEP1/DJ0301-1991-1S-1.pdf#page=71']),
    (1992, ('BR', 'sao_paulo'), ('EC', 'Barcelona de Guayaquil')): ([3, 0], [0, 2], ['https://www.saopaulofc.net/campeao-da-conmebol-libertadores-de-1992/']),
    (1992, ('AR', "Newell's Old Boys"), ('CO', 'América de Cali')): ([1, 1], [1, 1], ['https://digital.la84.org/digital/api/collection/p17103coll31/id/22176/download#page=1', 'https://www.saopaulofc.net/a-primeira-copa-libertadores-do-tricolor/']),
    (1993, ('BR', 'sao_paulo'), ('PY', 'Cerro Porteño')): ([1, 0], [0, 0], ['https://www.saopaulofc.net/campeao-da-conmebol-libertadores-de-1993/']),
    (1993, ('CL', 'Universidad Católica'), ('CO', 'América de Cali')): ([1, 0], [2, 2], ['https://cruzados.cl/news/detail/america-de-cali-vuelve-a-la-copa-luego-de-once-anos/']),
    (1994, ('BR', 'sao_paulo'), ('PY', 'Olimpia')): ([2, 1], [0, 1], ['https://www.saopaulofc.net/enciclopedia-clube-lista-de-jogos/']),
    (1994, ('AR', 'Vélez Sarsfield'), ('CO', 'Junior de Barranquilla')): ([1, 2], [2, 1], ['https://velez.com.ar/junta-historica/notas/2019/08/29/145923_campeon-de-america-25-anos-de-gloria', 'https://velez.com.ar/futbol/notas/2017/10/08/205104_definiciones-desde-el-punto-de-penal']),
    (1995, ('BR', 'gremio'), ('EC', 'Emelec')): ([0, 0], [2, 0], ['https://gremio.net/titulos/titulo/42']),
    (1995, ('CO', 'Atlético Nacional'), ('AR', 'River Plate')): ([1, 0], [0, 1], ['https://www.spfcpedia.com.br/ebooks/2021-05-01_revista-conmebol_042.pdf#page=17']),
    (1996, ('CO', 'América de Cali'), ('BR', 'gremio')): ([0, 1], [3, 1], ['https://ge.globo.com/rs/futebol/times/gremio/noticia/gremio-passou-por-guayaquil-em-semi-que-levou-ao-bi-da-america-veja-historico.ghtml']),
    (1996, ('AR', 'River Plate'), ('CL', 'Universidad de Chile')): ([2, 2], [1, 0], ['https://www.spfcpedia.com.br/ebooks/2021-05-02_revista-conmebol_045.pdf#page=122', 'https://www.udechile.cl/club/historia']),
    (1997, ('BR', 'cruzeiro'), ('CL', 'Colo Colo')): ([1, 0], [2, 3], ['https://www.spfcpedia.com.br/ebooks/2021-05-03_revista-conmebol_050.pdf#page=35']),
    (1997, ('PE', 'Sporting Cristal'), ('AR', 'Racing Club')): ([2, 3], [4, 1], ['https://elcomercio.pe/deporte-total/futbol-peruano/sporting-cristal-vs-racing-copa-libertadores-cristal-y-la-noche-en-la-que-salio-vivo-del-infierno-de-avellaneda-copa-libertadores-1997-noticia/']),
    (1998, ('BR', 'vasco'), ('AR', 'River Plate')): ([1, 0], [1, 1], ['https://vasco.com.br/vasco/libertadores-25-anos-a-forca-da-torcida-em-campanha-quase-perfeita-no-caldeirao/']),
    (1998, ('EC', 'Barcelona de Guayaquil'), ('PY', 'Cerro Porteño')): ([1, 0], [1, 2], ['https://www.spfcpedia.com.br/ebooks/2021-05-04_revista-conmebol_054.pdf#page=19', 'https://www.abc.com.py/deportes/futbol/el-fantasma-de-la-semifinal-1531626.html']),
    (1999, ('BR', 'palmeiras'), ('AR', 'River Plate')): ([0, 1], [3, 0], ['https://palmeiras.com.br/noticias/16-de-junho-de-1999-11-anos-da-conquista-da-copa-libertadores-da-america/']),
    (1999, ('CO', 'Deportivo Cali'), ('PY', 'Cerro Porteño')): ([4, 0], [2, 3], ['https://archivohistoricovenado.com.ar/uploads/r/archivo-historico-digital-de-venado-tuerto/f/a/d/fadd77d88478c95aec7e718e05478475b22ee2dc9033fb64e6ea7ddf882c767b/EI_19990526P.pdf#page=11', 'https://www.dgabc.com.br/Noticia/396595/palmeiras-e-finalista-na-libertadores']),
    (2000, ('BR', 'palmeiras'), ('BR', 'corinthians')): ([3, 4], [3, 2], ['https://www.palmeiras.com.br/noticias/vinte-anos-depois-a-historica-virada-sobre-o-rival-nas-palavras-do-heroi-galeano/']),
    (2000, ('AR', 'Boca Juniors'), ('MX', 'Club América')): ([4, 1], [1, 3], ['https://www.afa.com.ar/11747/posts/una-sana-costumbre']),
    (2001, ('MX', 'Cruz Azul'), ('AR', 'Rosario Central')): ([2, 0], [3, 3], ['https://www.jornada.com.mx/2001/06/08/28an2dep.html', 'https://www.emol.com/noticias/deportes/2001/06/14/57619/cruz-azul-finalista-en-la-copa-libertadores.html']),
    (2001, ('AR', 'Boca Juniors'), ('BR', 'palmeiras')): ([2, 2], [2, 2], ['https://gol.conmebol.com/sudamericana/pt-br/news/como-se-estivesse-em-casa-boca-amplia-sua-lenda-em-solo-brasileiro']),
    (2002, ('BR', 'sao_caetano'), ('MX', 'Club América')): ([2, 0], [1, 1], ['https://www1.folha.uol.com.br/folha/esporte/ult92u44852.shtml']),
    (2002, ('PY', 'Olimpia'), ('BR', 'gremio')): ([3, 2], [0, 1], ['https://www1.folha.uol.com.br/fsp/esporte/fk1807200209.htm']),
    (2003, ('BR', 'santos'), ('CO', 'Independiente Medellín')): ([1, 0], [3, 2], ['https://www.santosfc.com.br/para-manter-a-tradicao/', 'https://www.santosfc.com.br/renato-e-os-299-jogos-com-a-camisa-do-santos-fc/']),
    (2003, ('AR', 'Boca Juniors'), ('CO', 'América de Cali')): ([2, 0], [4, 0], ['https://www.thedailystar.net/2003/06/21/d30621041236.html']),
    (2004, ('CO', 'Once Caldas'), ('BR', 'sao_paulo')): ([0, 0], [2, 1], ['https://www.saopaulofc.net/raio-x-do-rival-once-caldas/']),
    (2004, ('AR', 'Boca Juniors'), ('AR', 'River Plate')): ([1, 0], [1, 2], ['https://www.afa.com.ar/es/posts/historial-en-la-libertadores']),
    (2005, ('BR', 'sao_paulo'), ('AR', 'River Plate')): ([2, 0], [3, 2], ['https://www.saopaulofc.net/o-tricampeonato-da-copa-libertadores/']),
    (2005, ('BR', 'athletico_pr'), ('MX', 'Chivas Guadalajara')): ([3, 0], [2, 2], ['https://ge.globo.com/ESP/Noticia/Arquivo/0%2C%2CAA988230-4407%2C00.html']),
    (2006, ('BR', 'sao_paulo'), ('MX', 'Chivas Guadalajara')): ([1, 0], [3, 0], ['https://www.saopaulofc.net/morumbi-e-decisivo-em-mata-matas/']),
    (2006, ('BR', 'internacional'), ('PY', 'Libertad')): ([0, 0], [2, 0], ['https://internacional.com.br/clube/titulos/campeao-da-libertadores-da-america']),
    (2007, ('BR', 'gremio'), ('BR', 'santos')): ([2, 0], [1, 3], ['https://ge.globo.com/ESP/Noticia/Futebol/Campeonatos/0%2C%2CMUL48387-4277%2C00.html', 'https://www.santosfc.com.br/um-historico-cheio-de-decisoes/']),
    (2007, ('AR', 'Boca Juniors'), ('CO', 'Cúcuta Deportivo')): ([1, 3], [3, 0], ['https://gol.conmebol.com/libertadores/es/news/martin-palermo-conmebol-libertadores-hazanas-boca-juniors-platense']),
    (2008, ('EC', 'LDU Quito'), ('MX', 'Club América')): ([1, 1], [0, 0], ['https://caracol.com.co/radio/2008/05/28/deportes/1211950740_604043.html', 'https://www.eluniverso.com/2008/06/03/0001/15/9C680A2D81F047DAB40B85091944CFC1.html']),
    (2008, ('BR', 'fluminense'), ('AR', 'Boca Juniors')): ([2, 2], [3, 1], ['https://www.fluminense.com.br/noticia/em-2008-flu-elimina-boca-juniors-e-avanca-a-final-da-libertadores']),
    (2009, ('BR', 'cruzeiro'), ('BR', 'gremio')): ([3, 1], [2, 2], ['https://www.uol.com.br/esporte/futebol/campeonatos/libertadores/ultimas-noticias/2009/07/02/ult7249u458.jhtm']),
    (2009, ('AR', 'Estudiantes de La Plata'), ('UY', 'Nacional de Montevideo')): ([1, 0], [2, 1], ['https://test-prf27k.estudiantesdelaplata.com/doce-anos-de-la-libertadores-del-2009/']),
    (2010, ('MX', 'Chivas Guadalajara'), ('CL', 'Universidad de Chile')): ([1, 1], [2, 0], ['https://www.chivasdecorazon.com.mx/es/noticias/10089/Guadalajara-1-1-Universidad-de-Chile', 'https://www.chivasdecorazon.com.mx/es/noticias/10171']),
    (2010, ('BR', 'internacional'), ('BR', 'sao_paulo')): ([1, 0], [1, 2], ['https://www.saopaulofc.net/tricolor-batalha-muito-faz-dois-mas-esta-fora/']),
    (2011, ('BR', 'santos'), ('PY', 'Cerro Porteño')): ([1, 0], [3, 3], ['https://www.santosfc.com.br/a-inesquecivel-conquista-do-tri-da-libertadores/']),
    (2011, ('UY', 'Peñarol'), ('AR', 'Vélez Sarsfield')): ([1, 0], [1, 2], ['https://velez.com.ar/copa/notas/2011/06/03/022255_']),
    (2012, ('BR', 'corinthians'), ('BR', 'santos')): ([1, 0], [1, 1], ['https://www.santosfc.com.br/para-manter-a-tradicao/', 'https://ge.globo.com/jogo/libertadores-2012/20-06-2012/corinthians-santos.html']),
    (2012, ('AR', 'Boca Juniors'), ('CL', 'Universidad de Chile')): ([2, 0], [0, 0], ['https://www.cooperativa.cl/noticias/deportes/futbol/copa-libertadores/u-de-chile-empato-con-boca-juniors-y-se-despidio-de-su-sueno-en-la-copa/2012-06-21/221632.html', 'https://gol.conmebol.com/sudamericana/es/news/boca-juniors-vs-ohiggins-por-los-playoffs-de-los-octavos-de-final-de-la-conmebol-sudamericana']),
    (2013, ('BR', 'atletico_mg'), ('AR', "Newell's Old Boys")): ([0, 2], [2, 0], ['https://atletico.com.br/titulo/copa-libertadores-2013/']),
    (2013, ('PY', 'Olimpia'), ('CO', 'Independiente Santa Fe')): ([2, 0], [0, 1], ['https://www.abc.com.py/deportes/futbol/olimpia-finalista-de-la-copa-libertadores-593813.html', 'https://www.clubolimpia.com.py/historia']),
    (2014, ('AR', 'San Lorenzo'), ('BO', 'Bolívar')): ([5, 0], [0, 1], ['https://sanlorenzo.com.ar/futbol-profesional/noticias/1406159190_el-partido-sonado', 'https://contenidos1.sanlorenzo.com.ar/futbol-profesional/noticias/1406773832_finalistas-de-la-copa-libertadores']),
    (2014, ('PY', 'Nacional'), ('UY', 'Defensor Sporting')): ([2, 0], [0, 1], ['https://www.clubnacional.com.py/historia']),
    (2015, ('AR', 'River Plate'), ('PY', 'Guaraní')): ([2, 0], [1, 1], ['https://www.afa.com.ar/es/posts/triunfo-monumental', 'https://www.youtube.com/watch?v=gcYd0Ul6IME']),
    (2015, ('MX', 'Tigres UANL'), ('BR', 'internacional')): ([1, 2], [3, 1], ['https://ge.globo.com/rs/futebol/libertadores/jogo/15-07-2015/internacional-tigres-uanl/', 'https://www.youtube.com/watch?v=8Yh9_JA_zkM']),
    (2016, ('CO', 'Atlético Nacional'), ('BR', 'sao_paulo')): ([2, 0], [2, 1], ['https://gol.conmebol.com/libertadores/pt-br/news/os-maiores-artilheiros-da-historia-da-conmebol-libertadores']),
    (2016, ('EC', 'Independiente del Valle'), ('AR', 'Boca Juniors')): ([2, 1], [3, 2], ['https://www.independientedelvalle.com/noticias-novedades/independiente-del-valle-derrota-a-boca-jrs-y-sigue-con-paso-firme/', 'https://www.independientedelvalle.com/noticias-novedades/independiente-consigue-victoria-en-la-bombonera/']),
    (2017, ('AR', 'Lanús'), ('AR', 'River Plate')): ([0, 1], [4, 2], ['https://clublanus.com/derrota-en-el-monumental/', 'https://estadisticas.clublanus.com/partidos/lanus-vs-river-plate-2017-10-31']),
    (2017, ('BR', 'gremio'), ('EC', 'Barcelona de Guayaquil')): ([3, 0], [0, 1], ['https://gremio.net/noticias/detalhes/20903/', 'https://portal.gremio.net/noticias/gremio-registra-maior-publico-de-sua-historia-na-arena-04-09-2026']),
    (2018, ('AR', 'River Plate'), ('BR', 'gremio')): ([0, 1], [2, 1], ['https://gremio.net/noticias/detalhes/21937/gremio-vence-o-river-plate-e-tem-vantagem-para-o-jogo-de-volta', 'https://gremio.net/noticias/detalhes/21952/gremio-acaba-superado-pelo-river-plate--na-arena']),
    (2018, ('AR', 'Boca Juniors'), ('BR', 'palmeiras')): ([2, 0], [2, 2], ['https://gol.conmebol.com/sudamericana/pt-br/news/como-se-estivesse-em-casa-boca-amplia-sua-lenda-em-solo-brasileiro']),
    (2019, ('BR', 'flamengo'), ('BR', 'gremio')): ([1, 1], [5, 0], ['https://www.gremio.net/futebol/ficha/3703', 'https://gremio.net/futebol/ficha/3704']),
    (2019, ('AR', 'River Plate'), ('AR', 'Boca Juniors')): ([2, 0], [0, 1], ['https://www.cariverplate.com.ar/docs/socios/memoria-2019-2020-anexo.pdf#page=25']),
    (2020, ('BR', 'palmeiras'), ('AR', 'River Plate')): ([3, 0], [0, 2], ['https://www.palmeiras.com.br/libertadores-2020/']),
    (2020, ('BR', 'santos'), ('AR', 'Boca Juniors')): ([0, 0], [3, 0], ['https://www.youtube.com/watch?v=bysTTgHVBbc', 'https://www.youtube.com/watch?v=CfiS92UpaGQ']),
}
EARLIER_PATH = "config/libertadores_semifinal_documentary_2021_2022.json"
YEARS = (2023, 2024, 2025)
EARLIER_YEARS = (2021, 2022)
AWAY_RULE_2021 = "https://www.conmebol.com/wp-content/uploads/documents/2021-libertadores-esp.pdf#page=50"
EARLIER_LINKS = {
    "https://palmeiras.com.br/noticias/jogo-a-jogo-a-campanha-do-tricampeonato-palestrino/",
    "https://www.flamengo.com.br/noticias/futebol/flamengo-desembarca-em-guyaquil-e-faz-primeiro-trabalho-em-solo-equatoriano",
    "https://gol.conmebol.com/sudamericana/en/news/conmebol-sudamericana-searches-its-top-eight-guide-week-deciders",
    "https://www.palmeiras.com.br/noticias/abel-ferreira-analisa-duelo-com-athletico-pr-no-allianz-parque-pela-libertadores/",
    "https://cdn.conmebol.com/wp-content/uploads/2022/08/Fixture_CONMEBOL-Libertadores_SEMIFINAL-1.pdf#page=1",
}
SCOPE = "libertadores_semifinal_documentary_only"
EXTERNAL = {"Deportivo Cali": "CO", "Cruz Azul": "MX", "Rosario Central": "AR",
            "Independiente Medellín": "CO", "América de Cali": "CO", "Once Caldas": "CO", "Libertad": "PY",
            "Cúcuta Deportivo": "CO", "Club América": "MX", "Estudiantes de La Plata": "AR",
            "Nacional de Montevideo": "UY", "Chivas Guadalajara": "MX",
            "Cerro Porteño": "PY", "Universidad de Chile": "CL", "Newell's Old Boys": "AR",
            "Olimpia": "PY", "Independiente Santa Fe": "CO", "San Lorenzo": "AR",
            "Bolívar": "BO", "Nacional": "PY", "Defensor Sporting": "UY",
            "Guaraní": "PY", "Tigres UANL": "MX", "Atlético Nacional": "CO", "Independiente del Valle": "EC", "Lanús": "AR", "Boca Juniors": "AR", "River Plate": "AR", "Peñarol": "UY",
            "Racing Club": "AR", "LDU Quito": "EC",
            "Vélez Sarsfield": "AR", "Barcelona de Guayaquil": "EC",
            "Emelec": "EC", "Colo Colo": "CL", "Sporting Cristal": "PE",
            "Universidad Católica": "CL", "Junior de Barranquilla": "CO", "Danubio": "UY"}
EXTERNAL_ALIASES = {("UY", "Nacional"): "Nacional de Montevideo",
                    ("EC", "Barcelona SC"): "Barcelona de Guayaquil",
                    ("CL", "Colo-Colo"): "Colo Colo",
                    ("AR", "Newell’s Old Boys"): "Newell's Old Boys"}


def _club_key(club, catalog):
    if isinstance(club, str) and club in catalog:
        return ("BR", club)
    if isinstance(club, dict) and set(club) == {"name", "country"}:
        name, country = club["name"], club["country"]
        if isinstance(name, str) and isinstance(country, str):
            name = EXTERNAL_ALIASES.get((country, name), name)
        if isinstance(name, str) and name in EXTERNAL and EXTERNAL[name] == country:
            return (country, name)
    raise ValueError("Clube sem identidade ou contexto externo inválido")


def _conmebol_url(value):
    if not isinstance(value, str):
        return False
    url = urlparse(value)
    # The Boca historical retrospective is on a second CONMEBOL portal,
    # but explicitly identifies the matches as the 2023 Libertadores.
    return (url.scheme == "https" and url.netloc == "gol.conmebol.com" and not url.fragment
            and (url.path.startswith("/libertadores/")
                 or url.path == "/sudamericana/en/news/home-brazil-boca-add-another-chapter-their-legend-brazilian-soil"))


def validate_semifinals(ledger, finals, final_review, catalog, *, years=YEARS):
    if (ledger["schema_version"] != 1 or ledger["scope"] != SCOPE
            or type(ledger["approved_results"]) is not int or ledger["approved_results"] != 0
            or ledger["ranking_authorized"] is not False):
        raise ValueError("Semifinais exigem modo documental sem ranking")
    date.fromisoformat(ledger["checked_on"])
    if [e["year"] for e in ledger["editions"]] != list(years):
        raise ValueError("Lote de semifinais incompleto ou duplicado")
    rows, external_ties, brazilian_eliminations = [], 0, 0
    for e in ledger["editions"]:
        year, eid = e["year"], e["edition_id"]
        if eid != f"libertadores:{year}" or len(e["ties"]) != 2:
            raise ValueError("O calendário exige duas chaves por edição")
        independent_slug = f"{year % 100:02d}" if year < 2010 else str(year)
        if year in PRIOR_YEARS and (
                (e.get("independent_url"), e.get("independent_sha256")) != (f"https://www.rsssf.org/sacups/copa{independent_slug}.html", PRIOR_SHA256[year])):
            raise ValueError("Original independente ausente ou trocado")
        final = final_review[eid]
        expected_winners = {
            _club_key(r.club, catalog) for r in finals
            if r.edition_id == eid and r.competition == "libertadores" and r.approved is True
            and r.outcome in ("champion", "runner_up")
        }
        if year in PRIOR_YEARS:
            for field in ("champion", "runner_up"):
                external_finalist = final[field]
                if external_finalist["country"] != "BR":
                    expected_winners.add(_club_key(external_finalist, catalog))
        else:
            external_finalist = final.get("external_runner_up")
            if external_finalist is not None:
                expected_winners.add(_club_key(external_finalist, catalog))
        seen, winners, sources, ties = set(), set(), set(), []
        for tie in e["ties"]:
            w, other = (_club_key(tie[k], catalog) for k in ("winner", "eliminated"))
            if w == other or seen & {w, other}:
                raise ValueError("Clube repetido nas semifinais")
            seen.update((w, other))
            winners.add(w)
            links = tie["source_urls"]
            prior = PRIOR_TIES.get((year, w, other))
            if year in PRIOR_YEARS and (prior is None or prior !=
                    (tie["first_leg"], tie["return_leg"], links) or tie["penalties"] != HISTORIC_PENALTIES.get((year, w, other))):
                raise ValueError("Fonte, placar ou desempate não corresponde ao lote histórico")
            if (not isinstance(links, list) or not 1 <= len(links) <= 2
                    or not all(_conmebol_url(url) or (year in EARLIER_YEARS and isinstance(url, str)
                                                     and url in EARLIER_LINKS) or (prior is not None and url in prior[2]) for url in links) or len(set(links)) != len(links)
                    or sources & set(links)):
                raise ValueError("Fonte primária inválida ou reutilizada entre chaves")
            sources.update(links)
            legs, p = (tie["first_leg"], tie["return_leg"]), tie["penalties"]
            if not all(map(_score_pair, legs)):
                raise ValueError("Placar inválido")
            a, b = map(sum, zip(*legs))
            rule = tie.get("away_goals_tiebreak")
            if rule is not None:
                approved_rules = {
                    # Archival match reporting pins how the rule was applied; it is not a regulation PDF.
                    (2007, ("BR", "gremio"), ("BR", "santos")): ('https://ge.globo.com/ESP/Noticia/Futebol/Campeonatos/0%2C%2CMUL48387-4277%2C00.html', 1),
                    (2008, ("EC", "LDU Quito"), ("MX", "Club América")): ('https://caracol.com.co/radio/2008/05/28/deportes/1211950740_604043.html', 2),
                    (2010, ("BR", "internacional"), ("BR", "sao_paulo")): ('https://www.saopaulofc.net/tricolor-batalha-muito-faz-dois-mas-esta-fora/', 1),
                    (2011, ("UY", "Peñarol"), ("AR", "Vélez Sarsfield")): (AWAY_RULE_2011, 1),
                    (2021, ("BR", "palmeiras"), ("BR", "atletico_mg")): (AWAY_RULE_2021, 1),
                    (2018, ("AR", "River Plate"), ("BR", "gremio")): (AWAY_RULE_2018, 1),
                }
                if (not isinstance(rule, dict) or set(rule) != {"rule_url", "winner_home_leg"}
                        or type(rule["winner_home_leg"]) is not int
                        or approved_rules.get((year, w, other)) != (rule["rule_url"], rule["winner_home_leg"])
                        or a != b or p is not None
                        or legs[2 - rule["winner_home_leg"]][0] <= legs[rule["winner_home_leg"] - 1][1]):
                    raise ValueError("Gols fora não sustentam o vencedor conforme a regra da edição")
            elif ((p is None and a <= b)
                    or (p is not None and (a != b or not _score_pair(p) or p[0] <= p[1]))):
                raise ValueError("Agregado ou pênaltis não sustentam o vencedor")
            brazilian_eliminations += other[0] == "BR"
            external_ties += any(c[0] != "BR" for c in (w, other))
            ties.append({**tie, "aggregate": [a, b]})
        if len(expected_winners) != 2 or winners != expected_winners:
            raise ValueError("Classificados divergem da final documental")
        rows.append({**e, "ties": ties})
    return {"scope": SCOPE, "editions": rows, "ties_documented": 2 * len(rows),
            "external_context_ties": external_ties,
            "brazilian_eliminations_documented": brazilian_eliminations,
            "approved_results": 0, "ranking_authorized": False}


def build_semifinal_review(root=ROOT):
    root = Path(root)
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    final_review = {e["edition_id"]: e["final"] for e in build_final_review(root=root)["editions"]}
    final_review.update({e["edition_id"]: e["final"] for e in build_prior_final_review(root=root)["editions"]
                         if e["year"] in PRIOR_YEARS})
    final_review.update({e["edition_id"]: e["final"] for e in build_early_final_review(root=root)["editions"]
                         if 2011 <= e["year"] <= 2015})
    final_review.update({e["edition_id"]: e["final"] for e in build_2006_2010_final_review(root=root)["editions"]
                         if 2006 <= e["year"] <= 2010})
    final_review.update({e["edition_id"]: e["final"] for e in build_2001_2005_final_review(root=root)["editions"]
                         if 2001 <= e["year"] <= 2005})
    final_review.update({e["edition_id"]: e["final"] for e in build_1996_2000_final_review(root=root)["editions"]
                         if 1996 <= e["year"] <= 2000})
    final_review.update({e["edition_id"]: e["final"] for e in build_1991_1995_final_review(root=root)["editions"]
                         if 1991 <= e["year"] <= 1995})
    final_review.update({e["edition_id"]: e["final"] for e in build_1981_1990_final_review(root=root)["editions"]
                         if 1988 <= e["year"] <= 1990})
    finals = [*load_documentary_accepted_libertadores_finals(root),
              *load_documentary_accepted_libertadores_2016_2020(root),
              *load_documentary_accepted_libertadores_2011_2015(root),
              *load_documentary_accepted_libertadores_2006_2010(root),
              *load_documentary_accepted_libertadores_2001_2005(root),
              *load_documentary_accepted_libertadores_1996_2000(root),
              *load_documentary_accepted_libertadores_1991_1995(root),
              *load_documentary_accepted_libertadores_1981_1990(root)]
    club_ids = {c["id"] for c in catalog["clubs"]}
    batches = [
        validate_semifinals(json.loads((root / path).read_text(encoding="utf-8")), finals,
                            final_review, club_ids, years=years)
        for path, years in ((PRE_1991_PATH, PRE_1991_YEARS), (PRE_1995_PATH, PRE_1995_YEARS), (PRE_1999_PATH, PRE_1999_YEARS), (PRE_2003_PATH, PRE_2003_YEARS), (PRE_2007_PATH, PRE_2007_YEARS), (PRE_2011_PATH, PRE_2011_YEARS), (HISTORIC_PATH, HISTORIC_YEARS), (FIRST_PATH, FIRST_YEARS), (OLDER_PATH, OLDER_YEARS), (PRIOR_PATH, (2019, 2020)),
                            (EARLIER_PATH, EARLIER_YEARS), (PATH, YEARS))
    ]
    keys = ("ties_documented", "external_context_ties", "brazilian_eliminations_documented")
    return {"scope": SCOPE, "editions": [e for b in batches for e in b["editions"]],
            **{key: sum(b[key] for b in batches) for key in keys},
            "approved_results": 0, "ranking_authorized": False}
