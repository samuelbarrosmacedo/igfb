"""Vínculos documentais isolados para identidades históricas, sem efeito esportivo."""
from collections import Counter
from importlib import import_module
import json
from pathlib import Path

from .candidates import ROOT
from .serie_a_identity_review import CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW
from .serie_a_historical_identity_1988_1990 import SOURCES as LATE_SOURCES
from .serie_a_historical_identity_extension import IDENTITY_SOURCES as EARLY_SOURCES

SOURCES = {
    "santo_andre": "https://ecsantoandre.com.br/futebol/historia.php",
    "catuense": "https://www.fbf.org.br/noticias/detalhe/10152",
    "auto_esporte_pi": "https://www.rsssfbrasil.com/tablesfq/pi1984.htm",
    **{k: LATE_SOURCES[k] for k in ("america_gb", "goias", "nautico", "santa_cruz")},
    "joinville": "https://jec.com.br/o-clube/",
    "paysandu": "https://www.paysandu.com.br/pdf/estatuto_paysandu_2016_ok.pdf#page=4",
    "remo": EARLY_SOURCES["remo"],
    "ponte_preta": "https://pontepreta.com.br/nossa-historia/",
    "america_rn": "https://www.cbf.com.br/a-cbf/noticias/detalhes/arbitragem/cbf-parabeniza-fnf-pelos-107-anos-de-fundacao",
    "csa": "https://www.futeboldealagoas.net/novo/clube/csa",
    "nacional_am": "https://www.fafamazonas.com.br/site/clubes/nacional/",
    "ferroviaria_araraquara": "https://ferroviariasaf.com/sobre-a-ferroviaria/",
    "pinheiros_curitiba": "https://www.curitiba.pr.gov.br/noticias/em-clima-de-copa-do-mundo-conheca-mais-sobre-a-origem-do-futebol-em-curitiba/83565",
    "botafogo_ribeirao": "https://botafogofutebolsa.com.br/wp-content/uploads/2021/05/RTA-219-2021-Botafogo-Futebol-Demonstra%C3%A7%C3%B5es_002.pdf#page=7",
    "juventus_sp": "https://www.juventus.com.br/wp-content/uploads/2022/08/ESTATUTO-2022.pdf#page=4",
    "ferroviario_ce": "https://sapl.fortaleza.ce.leg.br/media/sapl/public/materialegislativa/2025/108180/pl06412025.pdf#page=3",
    "figueirense": "https://figueirense.com.br/wp-content/uploads/2025/07/GUIA-DO-JOGO-FFC-x-ANA.pdf#page=3",
    "america_mg": "https://www.americafc.com.br/o-clube",
    "gama": "https://ffdf.com.br/pt/clubes/view.php?q=324",
    "criciuma": LATE_SOURCES["criciuma"],
    "operario_campo_grande": "https://www.fundesporte.ms.gov.br/wp-content/uploads/2023/05/Justificativa-Serie-D-Operario-2023.pdf#page=2",
    "comercial_campo_grande": "https://www.setesc.ms.gov.br/governo-do-estado-reafirma-compromisso-com-clubes-e-lanca-o-estadual-de-futebol-2023/",
    "anapolina": "https://www.fgf.esp.br/pt/clubes/view.php?q=323",
    "caxias": "https://sercaxias.com.br/o-clube/nossa-historia/",
    "crb": EARLY_SOURCES["crb"],
    "confianca": "https://fsf-se.com.br/times/confianca/",
    "desportiva_es": EARLY_SOURCES["desportiva_es"],
    "uberaba": "https://esumula.fmf.com.br/Estadios/Foto_Laudo_56.pdf#page=2",
    "uberlandia": "https://www.uberlandia.mg.gov.br/2022/11/01/futel-mantem-importantes-parcerias-com-o-uberlandia-esporte-clube/",
    "comercial_ribeirao_preto": "https://futebolpaulista.com.br/Repositorio/Noticia/29216/2949_1.pdf#page=1",
    "francana": "https://futebolpaulista.com.br/Noticias/Detalhe.aspx?Noticia=13225",
    "sao_bento_sorocaba": "https://futebolpaulista.com.br/Repositorio/Institucional/2021/RELAUDI%20S%C3%83O%20BENTO%2031122021.pdf#page=15",
    "inter_limeira": "https://futebolpaulista.com.br/Repositorio/Noticia/16850/16850_3082021142018_2.pdf#page=37",
    "xv_piracicaba": "https://www.futebolpaulista.com.br/Repositorio/Institucional/2023/Relat%C3%B3rio%20final%20XV.pdf#page=14",
    "xv_jau": "https://futebolpaulista.com.br/Repositorio/Noticia/18802/18802_254202219162_3.pdf#page=23",
    "goytacaz": "https://campos.rj.gov.br/exibirNoticia.php?id_noticia=15090",
    "americano_campos": "https://www.campos.rj.gov.br/exibirNoticia.php?id_noticia=75053",
    "america_rio_preto": "https://futebolpaulista.com.br/Repositorio/Noticia/16850/16850_1.pdf#page=18",
    "galicia": "https://www.fbf.org.br/index.php/noticias/detalhe/9976",
    "sao_jose_sp": "https://museudeesportes.sjc.sp.gov.br/conteudo/informacoes/instituicoes/sao-jose-ec/",
    "sobradinho_df": "https://www.ffdf.com.br/pt/clubes/view.php?q=331",
    "sergipe": "https://fsf-se.com.br/tjd-se-julga-processos-do-sergipano-da-serie-a1-2/",
    "alecrim": "https://www.fnf.org.br/alecrim",
    "itabaiana": "https://itabaiana.se.gov.br/lei/lei1759/4080",
    "campinense": "https://campinagrande.pb.gov.br/wp-content/uploads/2025/02/Projeto-de-Lei-Patrocinio-aos-Clubes-de-Futebol-da-Cidade-Com-contrapartidas-sociais.pdf#page=3",
    "botafogo_pb": "https://sapl3.al.pb.leg.br/media/sapl/public/sessaoplenaria/926/ata/926_ata_sessao.pdf#page=7",
    "treze": "https://trezefc.com.br/contato/",
    "abc": "https://www.cbf.com.br/futebol-brasileiro/noticias/competicoes-campeonato-brasileiro-serie-b/a/maior-campeao-estadual-do-brasil-abc-completa-110-anos-de-historia",
    "goiania": "https://www.fgf.esp.br/pt/clubes/view.php?q=232",
    "vila_nova_go": "https://www.fgf.esp.br/assets/uploads/177742039986.pdf?v=17777573246#page=38",
    "moto_club": "https://www.cbf.com.br/futebol-brasileiro/noticias/detalhes/competicoes-campeonato-brasileiro-serie-d/moto-club-celebra-87-anos-de-historia",
    "sampaio_correa": "https://sedihpop.ma.gov.br/uploads/sedihpop/docs/Relat%C3%B3rio_da_COECV_em_2025.pdf#page=5",
    "novo_hamburgo": "https://www.fgf.com.br/noticia/federacao-parabeniza-o-esporte-clube-novo-hamburgo-pelos-109-anos-de-historia",
    "brasil_pelotas": "https://fgf.com.br/noticia/gremio-esportivo-brasil-completa-107-anos",
    "caldense": "https://caldense.com.br/institucional/estatuto-do-clube/",
    "operario_ponta_grossa": "https://operarioferroviario.com.br/wp-content/uploads/2024/02/2022-Relatorio-de-Gestao-Financeira.pdf#page=2",
    "sao_paulo_rio_grande": "https://www.fgf.com.br/noticia/sport-club-sao-paulo-completa-110-anos",
    "villa_nova_mg": "https://www.novalima.mg.gov.br/inicio/noticias/villa_nova_se_tornara_bem_imaterial_de_nova_lima",
    "tuna_luso": "https://www.igepps.pa.gov.br/sites/default/files/2024-06/2024.05.09.DOE_.pdf#page=14",
    "asa": "https://web.arapiraca.al.gov.br/agremiacao-sportiva-arapiraquense-asa/",
    "itumbiara": "https://www.fgf.esp.br/pt/clubes/view.php?q=160",
    "brasilia_ec": "https://www.sinj.df.gov.br/sinj/Diario/40a47a87-223c-3cfb-9226-87ad4a770d54/6e7b4e02.pdf#page=15",
    "river_pi": "https://antigo.pmt.pi.gov.br/2024/01/22/nova-programacao-esportiva-da-radio-fm-cultura-estreia-em-cobertura-de-jogo-entre-river-atletico-clube-e-altos/",
    "taguatinga_df": "https://www.ffdf.com.br/pt/clubes/view.php?q=430",
    "internacional_santa_maria": "https://www.diariosm.com.br/esportes/relembre-o-ano-em-que-inter-sm-e-novo-hamburgo-enfrentaram-o-palmeiras-no-campeonato-brasileiro.15431757",
    "flamengo_pi": "https://www.ffp-pi.com.br/noticias/v/956",
    "colorado_curitiba": "https://www.curitiba.pr.gov.br/noticias/viaduto-do-colorado-ganha-sistema-de-iluminacao-mais-moderno/55792",
    "gremio_maringa": "https://www.cmm.pr.gov.br/?id=5254&inc=noticia",
    "aa_colatina": "https://hemeroteca.ciasc.sc.gov.br/oestadofpolis/1979/EST197919530.pdf#page=9",
    "fluminense_feira": "https://fbf.org.br/documentos/noticia/202603141231reg_serie_B_2026_130326.pdf#page=5",
    "guara_df": "https://www.sinj.df.gov.br/sinj/Diario/4ac89133-4a0b-38fc-8e98-e9a265ac9840/b7d6b91c.pdf#page=14",
    "campo_grande_rj": "https://doweb.rio.rj.gov.br/portal/edicoes/download/5523#page=4",
    "fast_am": "https://www.fafamazonas.com.br/site/wap/clubes/nacional-fast-clube/",
    "rio_negro_am": "https://www.fafamazonas.com.br/site/clubes/atlatico-rio-negro-clube/",
    "maranhao_ac": "https://www.cbf.com.br/futebol-brasileiro/noticias/detalhes/competicoes-campeonato-brasileiro-serie-d/maranhao-completa-92-anos-de-historia",
    "central_caruaru": "https://fpf-pe.com.br/pt/noticias/view.php?q=6351",
    "corumbaense": "https://do.corumba.ms.gov.br/portal/edicoes/download/22#page=1",
    "piaui_ec": "https://www.pi.gov.br/secepi-e-ffp-anunciam-ingressos-gratuitos-para-as-finais-do-campeonato-piauiense-de-futebol/",
    "tiradentes_pi": "https://www.pm.pi.gov.br/set.php",
    "leonico": "https://fbf.org.br/documentos/noticia/202603141231reg_serie_B_2026_130326.pdf#page=5",
    "potiguar_mossoro": "https://www.fnf.org.br/potiguar",
    "itabuna_ec": "https://www.fbf.org.br/index.php/noticias/detalhe/10605",
    "rio_branco_es": "https://www.futebolcapixaba.com/arquivo/historia-9/",
    "londrina": "https://www.londrinaesporteclube.com.br/clube/nossa-historia",
    "avai": "https://avai.com.br/clube/historia/",
    "chapecoense": "https://chapecoense.com/nossa-historia/",
    "atletico_go": "https://www.atleticogoianiense.com.br/o-clube/historia.html",
    **dict.fromkeys(
        ("mixto", "dom_bosco", "operario_varzea_grande"),
        "https://www.apmt.mt.gov.br/en/w/onde-a-arena-vai-mal-mais-um-time-no-nacional-onde-vai-bem-um-time-tamb%C3%A9m",
    ),
}

# Nome literal + cidade ou localidade impressa + UF + rótulo indexado.
# Nenhuma comparação por semelhança, expansão de siglas ou preenchimento de cidades.
LITERALS = {
    ("América FC", "Rio de Janeiro-RJ", None, "RJ", "América-RJ"): "america_gb",
    ("AMÉRICA Futebol Clube", "Rio de Janeiro-RJ", None, "RJ", "América-RJ"): "america_gb",
    ("AMÉRICA Futebol Clube", None, "Rio de Janeiro", "RJ", "América-RJ"): "america_gb",
    ("Goiás EC", "Goiânia-GO", None, "GO", "Goiás"): "goias",
    ("EC Goiás", "Goiânia-GO", None, "GO", "Goiás"): "goias",
    ("GOIÁS Esporte Clube", None, "Goiânia", "GO", "Goiás"): "goias",
    ("Joinville EC", "Joinville-SC", None, "SC", "Joinville"): "joinville",
    ("JOINVILLE Esporte Clube", None, "Joinville", "SC", "Joinville"): "joinville",
    ("C Náutico Capibaribe", "Recife-PE", None, "PE", "Náutico"): "nautico",
    ("Clube Náutico Capibaribe", "Recife-PE", None, "PE", "Náutico"): "nautico",
    ("Clube NÁUTICO Capibaribe", "Recife-PE", None, "PE", "Náutico"): "nautico",
    ("Clube NÁUTICO Capibaribe", None, "Recife", "PE", "Náutico"): "nautico",
    ("Paysandu SC", "Belém-PA", None, "PA", "Paysandu"): "paysandu",
    ("PAYSANDU Sport Club", None, "Belém", "PA", "Paysandu"): "paysandu",
    ("Clube do Remo", "Belém-PA", None, "PA", "Remo"): "remo",
    ("Clube do REMO", None, "Belém", "PA", "Remo"): "remo",
    ("Associação Atlética PONTE PRETA", None, "Campinas", "SP", "Ponte Preta"): "ponte_preta",
    ("AA Ponte Preta", "Campinas-SP", None, "SP", "Ponte Preta"): "ponte_preta",
    ("América FC", "Natal-RN", None, "RN", "América-RN"): "america_rn",
    ("AMÉRICA Futebol Clube", None, "Natal", "RN", "América-RN"): "america_rn",
    ("Centro Sport. Alagoano - CSA", "Maceió-AL", None, "AL", "CSA"): "csa",
    ("Centro Sportivo Alagoano - CSA", "Maceió-AL", None, "AL", "CSA"): "csa",
    ("Centro Sportivo Alagoano - CSA", None, "Maceió", "AL", "CSA"): "csa",
    ("Centro Sportivo Alagoano", "Maceió-AL", None, "AL", "CSA"): "csa",
    ("Nacional FC", "Manaus-AM", None, "AM", "Nacional"): "nacional_am",
    ("NACIONAL Futebol Clube", None, "Manaus", "AM", "Nacional"): "nacional_am",
    ("NACIONAL Futebol Clube", None, "Manaus", "AM", "Nacional-AM"): "nacional_am",
    ("Ferroviário AC", "Fortaleza-CE", None, "CE", "Ferroviário"): "ferroviario_ce",
    ("FERROVIÁRIO Atlético Clube", None, "Fortaleza", "CE", "Ferroviário"): "ferroviario_ce",
    ("Figueirense FC", "Florianópolis-SC", None, "SC", "Figueirense"): "figueirense",
    ("América FC", "Belo Horizonte-MG", None, "MG", "América-MG"): "america_mg",
    ("SE Gama", "Brasília-DF", None, "DF", "Gama"): "gama",
    ("Sociedade Esportiva do GAMA", None, "Brasília", "DF", "Gama"): "gama",
    ("Criciúma EC", "Criciúma-SC", None, "SC", "Criciúma"): "criciuma",
    ("Criciúma EC", "SC", None, "SC", "Criciúma"): "criciuma",
    ("Santa Cruz FC", "Recife-PE", None, "PE", "Santa Cruz"): "santa_cruz",
    ("SANTA CRUZ Futebol Clube", None, "Recife", "PE", "Santa Cruz"): "santa_cruz",
}

# As coordenadas abaixo foram conferidas somente na edição de 1979.
LITERALS_1979 = {
    ("Operário FC", "Campo Grande-MS", None, "MS", "Operário-MS"): "operario_campo_grande",
    ("EC Comerical", "Campo Grande-MS", None, "MS", "Comercial-MS"): "comercial_campo_grande",
    ("Londrina EC", "Londrina-PR", None, "PR", "Londrina"): "londrina",
    ("Avaí FC", "Florianópolis-SC", None, "SC", "Avaí"): "avai",
    ("A Chapecoense de Futebol", "Chapecó-SC", None, "SC", "Chapecoense"): "chapecoense",
    ("Atlético C Goianiense", "Goiânia-GO", None, "GO", "Atlético-GO"): "atletico_go",
    ("Mixto EC", "Cuiabá-MT", None, "MT", "Mixto"): "mixto",
    ("CE Dom Bosco", "Cuiabá-MT", None, "MT", "Dom Bosco"): "dom_bosco",
    ("EC Operário Varz.", "Várzea Grande-MT", None, "MT", "Operário-MT"): "operario_varzea_grande",
    ("SER Caxias", "Caxias do Sul-RS", None, "RS", "Caxias"): "caxias",
    ("Clube de Regatas Brasil - CRB", "Maceió-AL", None, "AL", "CRB"): "crb",
    ("AD Confiança", "Aracaju-SE", None, "SE", "Confiança"): "confianca",
    ("Assoc. Desportiva FVRD", "Cariacica-ES", None, "ES", "Desportiva"): "desportiva_es",
    ("Uberaba SC", "Uberaba-MG", None, "MG", "Uberaba"): "uberaba",
    ("Uberlândia EC", "Uberlândia-MG", None, "MG", "Uberlândia"): "uberlandia",
    ("Comercial FC", "Ribeirão Preto-SP", None, "SP", "Comercial-SP"): "comercial_ribeirao_preto",
    ("AA Francana", "Franca-SP", None, "SP", "Francana"): "francana",
    ("EC São Bento", "Sorocaba-SP", None, "SP", "São Bento"): "sao_bento_sorocaba",
    ("AA Internacional", "Limeira-SP", None, "SP", "Internacional-SP"): "inter_limeira",
    ("EC XV de Novembro", "Piracicaba-SP", None, "SP", "XV de Novembro/P"): "xv_piracicaba",
    ("EC XV de Novembro de Jaú", "Jaú-SP", None, "SP", "XV de Novembro/J"): "xv_jau",
    ("Goytacaz FC", "Campos-RJ", None, "RJ", "Goytacaz"): "goytacaz",
    ("Americano FC", "Campos-RJ", None, "RJ", "Americano"): "americano_campos",
    ("Sergipe SC", "Aracaju-SE", None, "SE", "Sergipe"): "sergipe",
    ("AO Itabaiana", "Itabaiana-SE", None, "SE", "Itabaiana"): "itabaiana",
    ("Campinense Clube", "Campina Grande-PB", None, "PB", "Campinense"): "campinense",
    ("Botafogo FC", "João Pessoa-PB", None, "PB", "Botafogo-PB"): "botafogo_pb",
    ("Treze FC", "Campina Grande-PB", None, "PB", "Treze"): "treze",
    ("ABC FC", "Natal-RN", None, "RN", "ABC"): "abc",
    ("Goiânia EC", "Goiânia-GO", None, "GO", "Goiânia"): "goiania",
    ("Vila Nova FC", "Goiânia-GO", None, "GO", "Vila Nova-GO"): "vila_nova_go",
    ("Moto Clube", "São Luís-MA", None, "MA", "Moto Clube"): "moto_club",
    ("Sampaio Corrêa FC", "São Luís-MA", None, "MA", "Sampaio Corrêa"): "sampaio_correa",
    ("EC Novo Hamburgo", "Novo Hamburgo-RS", None, "RS", "Novo Hamburgo"): "novo_hamburgo",
    ("GE Brasil", "Pelotas-RS", None, "RS", "Brasil (Pelotas)"): "brasil_pelotas",
    ("AA Caldense", "Poços de Caldas-MG", None, "MG", "Caldense"): "caldense",
    ("Operário FEC", "Ponta Grossa-PR", None, "PR", "Operário-PR"): "operario_ponta_grossa",
    ("SC São Paulo", "Rio Grande-RS", None, "RS", "São Paulo-RS"): "sao_paulo_rio_grande",
    ("Villa Nova AC", "Nova Lima-MG", None, "MG", "Villa Nova-MG"): "villa_nova_mg",
    ("Tuna Luso Brasileira", "Belém-PA", None, "PA", "Tuna Luso"): "tuna_luso",
    ("Agr. Sp. Arapiraq. - ASA", "Arapiraca-AL", None, "AL", "ASA"): "asa",
    ("Itumbiara EC", "Itumbiara-GO", None, "GO", "Itumbiara"): "itumbiara",
    ("Brasília EC", "Brasília-DF", None, "DF", "Brasília"): "brasilia_ec",
    ("River AC", "Teresina-PI", None, "PI", "River"): "river_pi",
    ("Colorado EC", "Curitiba-PR", None, "PR", "Colorado"): "colorado_curitiba",
    ("Grêmio de Esp. Maringá", "Maringá-PR", None, "PR", "Grêmio Maringá"): "gremio_maringa",
    ("AA Colatina", "Colatina-ES", None, "ES", "Colatina"): "aa_colatina",
    ("Fluminense FC", "Feira de Santana-BA", None, "BA", "Fluminense-BA"): "fluminense_feira",
    ("CR Guará", "Brasília-DF", None, "DF", "Guará"): "guara_df",
    ("Campo Grande AC", "Rio de Janeiro-RJ", None, "RJ", "Campo Grande"): "campo_grande_rj",
    ("Nacional Fast Clube", "Manaus-AM", None, "AM", "Fast"): "fast_am",
    ("At. Rio Negro Clube", "Manaus-AM", None, "AM", "Rio Negro"): "rio_negro_am",
    ("Maranhão AC", "São Luís-MA", None, "MA", "Maranhão"): "maranhao_ac",
    ("Central SC", "Caruaru-PE", None, "PE", "Central"): "central_caruaru",
    ("Piauí EC", "Teresina-PI", None, "PI", "Piauí"): "piaui_ec",
    ("SE Tiradentes", "Teresina-PI", None, "PI", "Tiradentes"): "tiradentes_pi",
    ("AD Leônico", "Salvador-BA", None, "BA", "Leônico"): "leonico",
    ("ACD Potiguar", "Mossoró-RN", None, "RN", "Potiguar"): "potiguar_mossoro",
    # Identidades conciliadas sem reescrever a denominação/localidade do roster.
    # Ver docs/evidence/IDENTIDADES_1979_DUAS_DIVERGENCIAS.md.
    ("Itabuna AC", "Itabuna-BA", None, "BA", "Itabuna"): "itabuna_ec",
    ("Rio Branco AC", "Cariacica-ES", None, "ES", "Rio Branco"): "rio_branco_es",
}


# Só as edições conferidas individualmente na fonte institucional e no arquivo.
ANAPOLINA_COORDS = {
    1979: ("AA Anapolina", "Anápolis-GO", None, "GO", "Anapolina"),
    1982: ("Associação Atlética ANAPOLINA", None, "Anápolis", "GO", "Anapolina"),
    1984: ("Associação Atlética ANAPOLINA", None, "Anápolis", "GO", "Anapolina"),
}


# Fixar ocorrência e coordenada documental, inclusive 1981 e 1986 com rotas distintas.
KEY_YEARS = {
    1979: {"america_gb", "goias", "joinville", "nautico", "paysandu", "remo", "santa_cruz"}
    | {"criciuma", "gama", "america_mg", "csa", "ferroviario_ce", "america_rn", "figueirense", "nacional_am"}
    | set(LITERALS_1979.values()) | {"anapolina"},
    1980: {"america_gb", "joinville", "nautico", "remo", "santa_cruz"} | {"america_rn", "ponte_preta", "ferroviario_ce", "gama", "nacional_am"}
    | {"colorado_curitiba", "operario_campo_grande", "crb", "desportiva_es", "flamengo_pi"}
    | {"vila_nova_go", "botafogo_pb", "itabaiana", "mixto", "sao_paulo_rio_grande", "atletico_go",
       "maranhao_ac", "americano_campos", "america_rio_preto"},
    1981: {"goias", "joinville", "nautico", "paysandu", "santa_cruz"}
    | {"ponte_preta", "ferroviario_ce", "csa", "america_rn", "nacional_am",
       "colorado_curitiba", "inter_limeira", "vila_nova_go", "londrina",
       "operario_campo_grande", "galicia", "pinheiros_curitiba", "brasilia_ec", "desportiva_es",
       "mixto", "campinense", "river_pi", "crb", "sampaio_correa", "itabaiana", "uberaba"},
    1982: {"america_gb", "goias", "joinville", "nautico", "paysandu"} | {"nacional_am", "america_rn", "ferroviario_ce", "csa", "ponte_preta", "anapolina", "treze", "sao_jose_sp"}
    | {"gremio_maringa", "taguatinga_df", "xv_jau", "internacional_santa_maria", "londrina"}
    | {"moto_club", "river_pi", "inter_limeira", "itabaiana", "operario_campo_grande", "mixto",
       "desportiva_es", "sao_paulo_rio_grande"},
    1983: {"america_gb", "goias", "joinville", "nautico", "paysandu"} | {"ponte_preta", "america_rn", "csa", "ferroviario_ce", "rio_negro_am", "moto_club", "sergipe", "galicia", "tiradentes_pi",
        "campo_grande_rj", "juventus_sp", "rio_branco_es", "ferroviaria_araraquara", "brasilia_ec", "treze",
        "comercial_campo_grande", "mixto", "vila_nova_go",
        "colorado_curitiba", "uberaba", "americano_campos", "botafogo_ribeirao"},
    1984: {"america_gb", "goias", "nautico", "santa_cruz"} | {"nacional_am", "ferroviario_ce", "anapolina",
        "tuna_luso", "crb", "treze", "abc", "confianca", "operario_campo_grande", "brasilia_ec",
        "brasil_pelotas", "operario_varzea_grande", "moto_club", "santo_andre", "catuense",
        "rio_branco_es", "joinville", "auto_esporte_pi", "uberlandia"},
    1985: {"america_gb", "goias", "joinville", "nautico", "paysandu", "remo", "santa_cruz"} | {"csa", "nacional_am", "ponte_preta",
        "pinheiros_curitiba", "vila_nova_go", "villa_nova_mg", "leonico", "mixto", "sergipe"}
    | {"botafogo_pb", "abc", "flamengo_pi", "sampaio_correa", "brasil_pelotas", "brasilia_ec",
       "desportiva_es", "uberlandia", "corumbaense"},
    1986: {"america_gb", "goias", "nautico", "paysandu", "remo", "santa_cruz", "joinville", "atletico_go", "sergipe",
           "sobradinho_df", "sampaio_correa", "operario_campo_grande"} | {"ponte_preta", "nacional_am", "csa", "criciuma"}
    | {"botafogo_pb", "piaui_ec", "rio_branco_es", "tuna_luso", "operario_varzea_grande",
       "alecrim", "comercial_campo_grande", "treze", "central_caruaru", "inter_limeira"},
}


MATCHDAY_1983 = "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1983/03/DIARIO_DA_MANHA_1983_03_06.pdf#page=24"
JANUARY_1983 = "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1983/01/DIARIO_DA_MANHA_1983_01_27.pdf#page=22"
JANUARY_COORDS_1983 = {
    ("Esporte Clube COMERCIAL", None, "Campo Grande", "MS", "Comercial"): ("comercial_campo_grande", "E"),
    ("MIXTO Esporte Clube", None, "Cuiabá", "MT", "Mixto"): ("mixto", "E"),
    ("VILA NOVA Futebol Clube", None, "Goiânia", "GO", "Vila Nova"): ("vila_nova_go", "F"),
}
MATCHDAY_COORDS_1983 = {
    ("Atlético RIO NEGRO Clube", None, "Manaus", "AM", "Rio Negro"): ("rio_negro_am", "A"),
    ("MOTO CLUBE", None, "São Luís", "MA", "Moto Clube"): ("moto_club", "A"),
    ("Clube Sportivo SERGIPE", None, "Aracaju", "SE", "Sergipe"): ("sergipe", "C"),
    ("Esporte Clube GALÍCIA", None, "Salvador", "BA", "Galícia"): ("galicia", "C"),
    ("Sociedade Esportiva TIRADENTES", None, "Teresina", "PI", "Tiradentes"): ("tiradentes_pi", "D"),
    ("CAMPO GRANDE Atlético Clube", "Rio de Janeiro-RJ", None, "RJ", "Campo Grande"): ("campo_grande_rj", "B"),
    ("CLUBE Atlético JUVENTUS", None, "São Paulo", "SP", "Juventus"): ("juventus_sp", "F"),
    ("RIO BRANCO Atlético Clube", None, "Cariacica", "ES", "Rio Branco"): ("rio_branco_es", "F"),
    ("Associação FERROVIÁRIA de Esportes", None, "Araraquara", "SP", "Ferroviária"): ("ferroviaria_araraquara", "G"),
    ("BRASÍLIA Esporte Clube", None, "Brasília", "DF", "Brasília"): ("brasilia_ec", "G"),
    ("TREZE Futebol Clube", None, "Campina Grande", "PB", "Treze"): ("treze", "H"),
}


SECOND_PHASE_1983 = "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1983/03/DIARIO_DA_MANHA_1983_03_11.pdf#page=15"
LAST_COORDS_1983 = {
    ("COLORADO Esporte Clube", None, "Curitiba", "PR", "Colorado"): ("colorado_curitiba", 1, "G", "state_roster"),
    ("UBERABA Sport Clube", "Uberaba-MG", None, "MG", "Uberaba"): ("uberaba", 2, "K", "current_taca_de_prata_to_second_phase"),
    ("AMERICANO Futebol Clube", "Campos-RJ", None, "RJ", "Americano"): ("americano_campos", 2, "M", "current_taca_de_prata_to_second_phase"),
    ("BOTAFOGO Futebol Clube", "Ribeirão Preto-SP", None, "SP", "Botafogo-SP"): ("botafogo_ribeirao", 2, "O", "current_taca_de_prata_to_second_phase"),
}


STANDINGS_1981 = "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1981/02/DIARIO_DA_MANHA_1981_02_07.pdf#page=18"
GROUP_A_COORDS_1981 = {
    ("COLORADO Esporte Clube", None, "Curitiba", "PR", "Colorado"): ("colorado_curitiba", "state_roster"),
    ("Associação Atlética INTERNACIONAL", None, "Limeira", "SP", "Internacional-SP"): ("inter_limeira", "state_roster"),
    ("VILA NOVA Futebol Clube", None, "Goiânia", "GO", "Vila Nova"): ("vila_nova_go", "state_roster"),
    ("LONDRINA Esporte Clube", "Londrina-PR", None, "PR", "Londrina"): ("londrina", "prior_year_taca_de_prata"),
}


STATE_COORDS_1981 = {
    ("OPERÁRIO Futebol Clube", None, "Campo Grande", "MS", "Operário-MS"): ("operario_campo_grande", "B"),
    ("Esporte Clube GALÍCIA", None, "Salvador", "BA", "Galícia"): ("galicia", "B"),
    ("Esporte Clube PINHEIROS", None, "Curitiba", "PR", "Pinheiros"): ("pinheiros_curitiba", "B"),
    ("BRASÍLIA Esporte Clube", None, "Brasília", "DF", "Brasília"): ("brasilia_ec", "B"),
    ("Associação DESPORTIVA Ferroviária", None, "Cariacica", "ES", "Desportiva"): ("desportiva_es", "B"),
    ("MIXTO Esporte Clube", None, "Cuiabá", "MT", "Mixto"): ("mixto", "C"),
    ("CAMPINENSE Clube", None, "Campina Grande", "PB", "Campinense"): ("campinense", "C"),
    ("RIVER Atlético Clube", None, "Teresina", "PI", "River"): ("river_pi", "C"),
    ("Clube de Regatas Brasil - CRB", None, "Maceió", "AL", "CRB"): ("crb", "D"),
    ("SAMPAIO CORRÊA Futebol Clube", None, "São Luís", "MA", "Sampaio Corrêa"): ("sampaio_correa", "D"),
    ("Associação Olímpica de ITABAIANA", None, "Itabaiana", "SE", "Itabaiana"): ("itabaiana", "D"),
}


GROUP_L_1981 = "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1981/03/DIARIO_DA_MANHA_1981_03_12.pdf#page=20"
UBERABA_COORD_1981 = ("UBERABA Sport Club", "Uberaba-MG", None, "MG", "Uberaba")


GUIDE_1984 = "https://placar.com.br/revista/edicao-714/"
UBERLANDIA_1984 = ("UBERLÂNDIA Esporte Clube", "Uberlândia-MG", None, "MG", "Uberlândia")
TACA_CBF_1984_REPORT = "https://placar.com.br/revista/edicao-725/pagina/52/"
GUIDE_COORDS_1984 = {
    ("Esporte Clube SANTO ANDRÉ", None, None, "SP", "Santo André"): ("santo_andre", "D"),
    ("Associação Esportiva CATUENSE", None, "Alagoinhas", "BA", "Catuense"): ("catuense", "D"),
    ("RIO BRANCO Atlético Clube", None, "Cariacica", "ES", "Rio Branco"): ("rio_branco_es", "F"),
    ("JOINVILLE Esporte Clube", None, None, "SC", "Joinville"): ("joinville", "G"),
    ("AUTO ESPORTE Clube", None, "Teresina", "PI", "Auto Esporte"): ("auto_esporte_pi", "H"),
    ("OPERÁRIO Futebol Clube", None, "Campo Grande", "MS", "Operário-MS"): ("operario_campo_grande", "E"),
    ("BRASÍLIA Esporte Clube", None, None, "DF", "Brasília"): ("brasilia_ec", "E"),
    ("Grêmio Esportivo BRASIL", None, "Pelotas", "RS", "Brasil (Pelotas)"): ("brasil_pelotas", "F"),
    ("Clube Esportivo OPERÁRIO Varzeograndense", None, "Várzea Grande", "MT", "Operário-MT"): ("operario_varzea_grande", "G"),
    ("MOTO CLUBE", None, "São Luís", "MA", "Moto Clube"): ("moto_club", "H"),
    ("TUNA LUSO Brasileira", None, "Belém", "PA", "Tuna Luso"): ("tuna_luso", "A"),
    ("Clube de Regatas Brasil - CRB", None, "Maceió", "AL", "CRB"): ("crb", "B"),
    ("TREZE Futebol Clube", None, "Campina Grande", "PB", "Treze"): ("treze", "B"),
    ("ABC Futebol Clube", None, "Natal", "RN", "ABC"): ("abc", "C"),
    ("Associação Desportiva CONFIANÇA", None, "Aracaju", "SE", "Confiança"): ("confianca", "C"),
}


GOIAS_DERBY_1986 = "https://atleticogoianiense.com.br/noticias/atletico-e-goias-no-brasileiro-duelo-de-titas-que-atravessa-a-historia.html"
JOINVILLE_MATCH_1986 = "https://www.spfcpedia.com.br/ebooks/site/guia-historico-do-campeonato-brasileiro-2022.pdf#page=42"
SERGIPE_MATCH_1986 = "https://hemeroteca-pdf.bn.gov.br/325538/per325538_1986_01569.pdf#page=6"
GROUP_A_SPFC_1986 = "https://www.spfcpedia.com.br/ebooks/site/guia-historico-do-campeonato-brasileiro-2026.pdf#page=57"
GROUP_A_OPERARIO_1986 = "https://www.spfcpedia.com.br/ebooks/site/guia-historico-do-campeonato-brasileiro-2020.pdf#page=42"
OPENING_1986 = "https://hemeroteca-pdf.bn.gov.br/581577/per581577_1986_02562.pdf#page=20"
GROUP_C_1986 = "https://hemeroteca-pdf.bn.gov.br/325538/per325538_1986_01553.pdf#page=16"
OCTOBER_1986 = "https://hemeroteca-pdf.bn.gov.br/325538/per325538_1986_01592.pdf#page=16"
MAIN_FIXTURES_1986 = "https://hemeroteca-pdf.bn.gov.br/325538/per325538_1986_01627.pdf#page=16"
IDENTITY_COORDS_1986 = {
    ("Sobradinho EC", "Brasília-DF", None, "DF", "Sobradinho"):
        ("sobradinho_df", "A", "state_roster", GROUP_A_SPFC_1986),
    ("Sampaio Corrêa FC", "São Luís-MA", None, "MA", "Sampaio Corrêa"):
        ("sampaio_correa", "A", "state_roster", GROUP_A_SPFC_1986),
    ("Operário FC", "Campo Grande-MS", None, "MS", "Operário-MS"):
        ("operario_campo_grande", "A", "source_historical_ranking", GROUP_A_OPERARIO_1986),
    ("CS Sergipe", "Aracaju-SE", None, "SE", "Sergipe"):
        ("sergipe", "B", "state_roster", SERGIPE_MATCH_1986),
    ("EC Goiás", "Goiânia-GO", None, "GO", "Goiás"):
        ("goias", "B", "source_historical_ranking", GOIAS_DERBY_1986),
    ("Joinville EC", "SC", None, "SC", "Joinville"):
        ("joinville", "B", "state_roster", JOINVILLE_MATCH_1986),
    ("Atlético C Goianiense", "Goiânia-GO", None, "GO", "Atlético-GO"):
        ("atletico_go", "C", "state_roster", GOIAS_DERBY_1986),
    ("Botafogo FC", "João Pessoa-PB", None, "PB", "Botafogo-PB"):
        ("botafogo_pb", "B", "state_roster", OPENING_1986),
    ("Piauí EC", "Teresina-PI", None, "PI", "Piauí"):
        ("piaui_ec", "C", "state_roster", OPENING_1986),
    ("Rio Branco AC", "Cariacica-ES", None, "ES", "Rio Branco"):
        ("rio_branco_es", "C", "state_roster", GROUP_C_1986),
    ("Tuna Luso Brasileira", "Belém-PA", None, "PA", "Tuna Luso"):
        ("tuna_luso", "C", "prior_taca_de_prata", GROUP_C_1986),
    ("CE Operário Varzea-grandense", "Várzea Grande-MT", None, "MT", "Operário-MT"):
        ("operario_varzea_grande", "C", "state_roster", OPENING_1986),
    ("Alecrim FC", "Natal-RN", None, "RN", "Alecrim"):
        ("alecrim", "D", "state_roster", OPENING_1986),
    ("EC Comercial", "Campo Grande-MS", None, "MS", "Comercial"):
        ("comercial_campo_grande", "D", "state_roster", OCTOBER_1986),
}

PARALLEL_COORDS_1986 = {
    ("Treze FC", "Campina Grande-PB", None, "PB", "Treze"): ("treze", "E", None, "I"),
    ("Central SC", "Caruaru-PE", None, "PE", "Central"): ("central_caruaru", "F", "J", "J"),
    ("AA Internacional", "Limeira-SP", None, "SP", "Internacional-SP"): ("inter_limeira", "G", "K", "K"),
}

DRAW_GROUPS_1982 = "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1981/12/DIARIO_DA_MANHA_1981_12_05.pdf#page=18"
STATE_COORDS_1982 = {
    ("MOTO CLUBE", None, "São Luís", "MA", "Moto Clube"): ("moto_club", "A", DRAW_GROUPS_1982),
    ("RIVER Atlético Clube", None, "Teresina", "PI", "River"): ("river_pi", "B", DRAW_GROUPS_1982),
    ("Associação Atlética INTERNACIONAL", None, "Limeira", "SP", "Internacional-SP"):
        ("inter_limeira", "D", DRAW_GROUPS_1982),
    ("Associação Olímpica de ITABAIANA", None, "Itabaiana", "SE", "Itabaiana"):
        ("itabaiana", "D", DRAW_GROUPS_1982),
    ("OPERÁRIO Futebol Clube", None, "Campo Grande", "MS", "Operário-MS"):
        ("operario_campo_grande", "E", DRAW_GROUPS_1982),
    ("MIXTO Esporte Clube", None, "Cuiabá", "MT", "Mixto"): ("mixto", "E", DRAW_GROUPS_1982),
    ("Associação DESPORTIVA Ferroviária", None, "Cariacica", "ES", "Desportiva"):
        ("desportiva_es", "F", DRAW_GROUPS_1982),
    ("GRÊMIO de Esportes MARINGÁ", None, "Maringá", "PR", "Grêmio Maringá"): ("gremio_maringa", "G", DRAW_GROUPS_1982),
    ("TAGUATINGA Esporte Clube", None, "Brasília", "DF", "Taguatinga"): ("taguatinga_df", "G", DRAW_GROUPS_1982),
    ("Esporte Clube XV DE NOVEMBRO", None, "Jaú", "SP", "XV/Novembro (Jaú)"): ("xv_jau", "H", DRAW_GROUPS_1982),
    ("Esporte Clube INTERNACIONAL", None, "Santa Maria", "RS", "Internacional/SM"): ("internacional_santa_maria", "H", DRAW_GROUPS_1982),
    ("LONDRINA Esporte Clube", None, "Londrina", "PR", "Londrina"): ("londrina", "H", DRAW_GROUPS_1982),
    ("TREZE Futebol Clube", None, "Campina Grande", "PB", "Treze"): (
        "treze", "C",
        "https://www.spfcpedia.com.br/ebooks/site/guia-historico-do-campeonato-brasileiro-2020.pdf#page=39"),
    ("SÃO JOSÉ Esporte Clube", None, "São José dos Campos", "SP", "São José"): (
        "sao_jose_sp", "F", SOURCES["sao_jose_sp"]),
}
SAO_PAULO_RS_1982 = ("Sport Club SÃO PAULO", "Rio Grande-RS", None, "RS", "São Paulo-RS")
GROUP_D_1985 = "https://hemeroteca-pdf.bn.gov.br/325538/per325538_1985_01086.pdf#page=9"
MIXTO_SERGIPE_1985 = "https://hemeroteca-pdf.bn.gov.br/581577/per581577_1985_02145.pdf#page=1"
GROUP_C_COORDS_1985 = {
    ("Mixto EC", "Cuiabá-MT", None, "MT", "Mixto"): "mixto",
    ("CS Sergipe", "Aracaju-SE", None, "SE", "Sergipe"): "sergipe",
}
GROUP_D_COORDS_1985 = {
    ("EC Pinheiros", "Curitiba-PR", None, "PR", "Pinheiros"): "pinheiros_curitiba",
    ("Vila Nova FC", "Goiânia-GO", None, "GO", "Vila Nova-GO"): "vila_nova_go",
    ("Villa Nova AC", "Nova Lima-MG", None, "MG", "Villa Nova-MG"): "villa_nova_mg",
    ("AD Leônico", "Salvador-BA", None, "BA", "Leônico"): "leonico",
}
FEBRUARY_1985 = "https://hemeroteca-pdf.bn.gov.br/325538/per325538_1985_01087.pdf#page=9"
MARCH_1985 = "https://hemeroteca-pdf.bn.gov.br/325538/per325538_1985_01120.pdf#page=16"
LAST_COORDS_1985 = {
    ("Botafogo FC", "João Pessoa-PB", None, "PB", "Botafogo-PB"):
        ("botafogo_pb", "C", "state_roster", MARCH_1985),
    ("ABC FC", "Natal-RN", None, "RN", "ABC"): ("abc", "C", "state_roster", FEBRUARY_1985),
    ("Flamengo FC", "Teresina-PI", None, "PI", "Flamengo-PI"): ("flamengo_pi", "C", "state_roster", FEBRUARY_1985),
    ("Sampaio Corrêa FC", "São Luís-MA", None, "MA", "Sampaio Corrêa"):
        ("sampaio_correa", "C", "state_roster", FEBRUARY_1985),
    ("GE Brasil", "Pelotas-RS", None, "RS", "Brasil"): ("brasil_pelotas", "D", "state_roster", MARCH_1985),
    ("Brasília EC", "Brasília-DF", None, "DF", "Brasília"): ("brasilia_ec", "D", "state_roster", FEBRUARY_1985),
    ("Associação Desportiva FVRD", "Cariacica-ES", None, "ES", "Desportiva"):
        ("desportiva_es", "D", "state_roster", FEBRUARY_1985),
    ("Uberlândia EC", "Uberlândia-MG", None, "MG", "Uberlândia"): ("uberlandia", "D", "prior_taca_cbf", FEBRUARY_1985),
    ("Corumbaense FC", "Corumbá-MS", None, "MS", "Corumbaense"):
        ("corumbaense", "D", "state_roster", FEBRUARY_1985),
}


GROUP_A_1980 = "https://hemeroteca-pdf.bn.gov.br/325538/per325538_1980_00814.pdf#page=15"
GROUP_B_1980 = "https://hemeroteca-pdf.bn.gov.br/325538/per325538_1980_00810.pdf#page=16"
GROUPS_C_D_1980 = "https://hemeroteca-pdf.bn.gov.br/325538/per325538_1980_00801.pdf#page=16"
SECOND_PHASE_1980 = "https://hemeroteca.ihgg.org/publicacoes/DIARIO_DA_MANHA/1980/04/DIARIO_DA_MANHA_1980_04_13.pdf#page=17"
STATE_COORDS_1980 = {
    ("COLORADO Esporte Clube", None, "Curitiba", "PR", "Colorado"): ("colorado_curitiba", "A", GROUP_A_1980),
    ("OPERÁRIO Futebol Clube", None, "Campo Grande", "MS", "Operário-MS"): ("operario_campo_grande", "A", GROUP_A_1980),
    ("Clube de Regatas Brasil - CRB", None, "Maceió", "AL", "CRB"): ("crb", "A", GROUP_A_1980),
    ("Associação DESPORTIVA Ferroviária", None, "Cariacica", "ES", "Desportiva"): ("desportiva_es", "B", GROUP_B_1980),
    ("Esporte Clube FLAMENGO", None, "Teresina", "PI", "Flamengo-PI"): ("flamengo_pi", "B", GROUP_B_1980),
    ("VILA NOVA Futebol Clube", None, "Goiânia", "GO", "Vila Nova"): ("vila_nova_go", "B", GROUP_A_1980),
    ("BOTAFOGO Futebol Clube", None, "João Pessoa", "PB", "Botafogo-PB"): ("botafogo_pb", "C", GROUPS_C_D_1980),
    ("Associação Olímpica de ITABAIANA", None, "Itabaiana", "SE", "Itabaiana"): ("itabaiana", "C", GROUPS_C_D_1980),
    ("MIXTO Esporte Clube", None, "Cuiabá", "MT", "Mixto"): ("mixto", "C", GROUPS_C_D_1980),
    ("Sport Club SÃO PAULO", None, "Rio Grande", "RS", "São Paulo-RS"): ("sao_paulo_rio_grande", "C", GROUPS_C_D_1980),
    ("ATLÉTICO Clube Goianiense", None, "Goiânia", "GO", "Atlético-GO"): ("atletico_go", "D", GROUP_A_1980),
    ("MARANHÃO Atlético Clube", None, "São Luís", "MA", "Maranhão"): ("maranhao_ac", "D", GROUPS_C_D_1980),
}
PRATA_COORDS_1980 = {
    ("AMERICANO Futebol Clube", "Campos-RJ", None, "RJ", "Americano"): ("americano_campos", "F"),
    ("AMÉRICA Futebol Clube", "São José do Rio Preto-SP", None, "SP", "América-SP"): ("america_rio_preto", "L"),
}


def build_overlay(reports, archive_hashes, catalog_ids):
    seen_years, rows, proposals = set(), [], []
    for report in reports:
        year = report["year"]
        if (year not in KEY_YEARS or year in seen_years
                or report["edition_id"] != f"brasileirao:{year}"
                or report["evidence_id"] != f"rsssf-a-{year}"
                or report["archived_sha256"] != archive_hashes[year]
                or report["approved_results"] != 0 or report["ranking_authorized"] is not False):
            raise ValueError("Escopo, arquivo ou autorização divergente")
        seen_years.add(year)
        found = set()
        mapped = set()
        for row in report["participants"]:
            if row["approved"] is not False:
                raise ValueError("Registro-base já aprovado")
            raw = row.get("entry_roster_literal", row)
            label = row.get("source_table_name") or row.get("match_name") or row.get("group_match_label")
            coord = (raw.get("source_name"), raw.get("source_location"), raw.get("source_city"),
                     raw.get("source_uf"), label)
            slot = LITERALS.get(coord) or (LITERALS_1979.get(coord) if year == 1979 else None)
            if coord == ANAPOLINA_COORDS.get(year):
                slot = "anapolina"
            if year == 1979 and slot in ("itabuna_ec", "rio_branco_es") and (
                row.get("entry_phase") != 1 or
                row.get("entry_group") != {"itabuna_ec": "C", "rio_branco_es": "G"}[slot]
            ):
                raise ValueError("Grupo das identidades conciliadas de 1979 divergente")
            matchday_anchor = None
            if year == 1980 and coord in STATE_COORDS_1980:
                new_slot, group, anchor = STATE_COORDS_1980[coord]
                if slot not in (None, new_slot) or (
                    row.get("entry_phase"), row.get("entry_group"), row.get("entry_route"),
                    row.get("source_group"), row.get("group_match_label"),
                ) != (1, group, "state_roster", group, label):
                    raise ValueError("Coordenada de ingresso de 1980 divergente")
                slot, matchday_anchor = new_slot, anchor
            if year == 1980 and coord in PRATA_COORDS_1980:
                new_slot, group = PRATA_COORDS_1980[coord]
                if slot not in (None, new_slot) or (
                    row.get("entry_phase"), row.get("entry_group"), row.get("entry_route"),
                    row.get("source_group"), row.get("group_match_label"),
                ) != (2, group, "taca_de_prata_to_second_phase", group, label):
                    raise ValueError("Coordenada de ingresso da Taça de Prata de 1980 divergente")
                slot, matchday_anchor = new_slot, SECOND_PHASE_1980
            if year == 1982 and coord in STATE_COORDS_1982:
                new_slot, group, anchor = STATE_COORDS_1982[coord]
                match_label = "XV de Novembro" if new_slot == "xv_jau" else label
                if slot not in (None, new_slot) or (
                    row.get("entry_phase"), row.get("entry_group"), row.get("entry_route"),
                    row.get("group_match_label")
                ) != (1, group, "state_roster", match_label):
                    raise ValueError("Coordenada de ingresso de 1982 divergente")
                slot, matchday_anchor = new_slot, anchor
            if year == 1982 and coord == SAO_PAULO_RS_1982:
                if slot is not None or (row.get("entry_phase"), row.get("entry_group"),
                        row.get("entry_route"), row.get("group_match_label")) != (
                            2, "M", "current_taca_de_prata_to_second_phase", "São Paulo-RS"):
                    raise ValueError("Coordenada de ingresso do São Paulo-RS em 1982 divergente")
                slot, matchday_anchor = "sao_paulo_rio_grande", "https://placar.com.br/revista/edicao-616/"
            if year == 1985 and (coord in GROUP_C_COORDS_1985 or coord in GROUP_D_COORDS_1985):
                group_c = coord in GROUP_C_COORDS_1985
                new_slot = (GROUP_C_COORDS_1985 if group_c else GROUP_D_COORDS_1985)[coord]
                if slot not in (None, new_slot) or (
                    row.get("source_group"), row.get("entry_route"), row.get("match_name")
                ) != ("C" if group_c else "D", "state_roster", label):
                    raise ValueError("Coordenada de ingresso de 1985 divergente")
                slot, matchday_anchor = new_slot, MIXTO_SERGIPE_1985 if group_c else GROUP_D_1985
            if year == 1985 and coord in LAST_COORDS_1985:
                new_slot, group, route, anchor = LAST_COORDS_1985[coord]
                if slot not in (None, new_slot) or (
                    row.get("source_group"), row.get("entry_route"), row.get("match_name")
                ) != (group, route, label):
                    raise ValueError("Coordenada de ingresso de 1985 divergente")
                slot, matchday_anchor = new_slot, anchor
            if year == 1986 and coord in IDENTITY_COORDS_1986:
                new_slot, group, route, anchor = IDENTITY_COORDS_1986[coord]
                table_label = "Rio Branco-ES" if new_slot == "rio_branco_es" else label
                if slot not in (None, new_slot) or (row.get("entry_level"), row.get("main_entry_phase"),
                                        row.get("source_initial_group"), row.get("entry_route"),
                                        row.get("source_initial_table_name")) != ("main", 1, group, route, table_label):
                    raise ValueError("Coordenada de ingresso de 1986 divergente")
                slot, matchday_anchor = new_slot, anchor
            if year == 1986 and coord in PARALLEL_COORDS_1986:
                new_slot, parallel, main, derived = PARALLEL_COORDS_1986[coord]
                if slot not in (None, new_slot) or (
                    row.get("entry_level"), row.get("entry_route"), row.get("main_entry_phase"),
                    row.get("source_parallel_group"), row.get("source_main_group"), row.get("derived_main_group"),
                ) != ("parallel", "parallel_to_main", 2, parallel, main, derived):
                    raise ValueError("Coordenada de ingresso do paralelo de 1986 divergente")
                slot, matchday_anchor = new_slot, MAIN_FIXTURES_1986
            if year == 1983 and (coord in MATCHDAY_COORDS_1983 or coord in JANUARY_COORDS_1983):
                january = coord in JANUARY_COORDS_1983
                matchday_slot, group = (JANUARY_COORDS_1983 if january else MATCHDAY_COORDS_1983)[coord]
                route = ("prior_taca_de_prata_year_disputed" if matchday_slot == "campo_grande_rj"
                         else "state_roster")
                if slot is not None or (row.get("entry_phase"), row.get("entry_group"),
                                       row.get("entry_route"), row.get("group_match_label")) != (
                                           1, group, route, label):
                    raise ValueError("Coordenada de ingresso de 1983 divergente")
                slot, matchday_anchor = matchday_slot, JANUARY_1983 if january else MATCHDAY_1983
            if year == 1983 and coord in LAST_COORDS_1983:
                matchday_slot, phase, group, route = LAST_COORDS_1983[coord]
                if slot is not None or (row.get("entry_phase"), row.get("entry_group"),
                                       row.get("entry_route"), row.get("group_match_label")) != (
                                           phase, group, route, label):
                    raise ValueError("Coordenada de ingresso de 1983 divergente")
                slot, matchday_anchor = matchday_slot, SECOND_PHASE_1983
            if year == 1981 and coord in GROUP_A_COORDS_1981:
                matchday_slot, route = GROUP_A_COORDS_1981[coord]
                if slot is not None or (row.get("entry_phase"), row.get("entry_group"),
                                       row.get("entry_route"), row.get("group_match_label")) != (1, "A", route, label):
                    raise ValueError("Coordenada de ingresso de 1981 divergente")
                slot, matchday_anchor = matchday_slot, STANDINGS_1981
            if year == 1981 and coord in STATE_COORDS_1981:
                matchday_slot, group = STATE_COORDS_1981[coord]
                if slot is not None or (row.get("entry_phase"), row.get("entry_group"),
                                       row.get("entry_route"), row.get("group_match_label")) != (
                                           1, group, "state_roster", label):
                    raise ValueError("Coordenada de ingresso de 1981 divergente")
                slot, matchday_anchor = matchday_slot, STANDINGS_1981
            if year == 1981 and coord == UBERABA_COORD_1981:
                if slot is not None or (row.get("entry_phase"), row.get("entry_group"),
                                       row.get("entry_route"), row.get("group_match_label")) != (
                                           2, "L", "current_taca_de_prata_to_second_phase", label):
                    raise ValueError("Coordenada de ingresso do Uberaba em 1981 divergente")
                slot, matchday_anchor = "uberaba", GROUP_L_1981
            if year == 1984 and coord in GUIDE_COORDS_1984:
                guide_slot, group = GUIDE_COORDS_1984[coord]
                match_label = "Brasil" if guide_slot == "brasil_pelotas" else label
                if slot is not None or (row.get("entry_phase"), row.get("entry_group"),
                                       row.get("entry_route"), row.get("group_match_label")) != (
                                           1, group, "state_roster", match_label):
                    raise ValueError("Coordenada de ingresso de 1984 divergente")
                slot, matchday_anchor = guide_slot, GUIDE_1984
            if year == 1984 and coord == UBERLANDIA_1984:
                if slot is not None or (row.get("entry_phase"), row.get("entry_group"),
                                       row.get("entry_route"), row.get("group_match_label")) != (
                                           3, "Q", "current_taca_cbf_to_third_phase", label):
                    raise ValueError("Coordenada de ingresso do Uberlândia em 1984 divergente")
                slot, matchday_anchor = "uberlandia", TACA_CBF_1984_REPORT
            cid = row["club_id"]
            if coord == ("Criciúma EC", "SC", None, "SC", "Criciúma") and (
                year != 1986 or row.get("entry_route") != "parallel_to_main"
                or row.get("source_parallel_group") != "H" or row.get("source_main_group") != "L"
            ):
                raise ValueError("Coordenada de ingresso de Criciúma divergente")
            if cid is not None and (cid not in catalog_ids or cid in mapped or slot is not None):
                raise ValueError("Vínculo canônico divergente")
            if cid is not None:
                mapped.add(cid)
            new_id = f"historical:{slot}" if slot is not None else None
            rows.append({"year": year, "club_id": cid, "club_id_candidate": new_id, "approved": False})
            if not slot:
                continue
            if slot in found or slot in catalog_ids or new_id in catalog_ids:
                raise ValueError("Proposta duplicada ou em catálogo")
            found.add(slot)
            proposals.append({**rows[-1], "edition_id": report["edition_id"],
                              "evidence_id": report["evidence_id"], "archived_sha256": report["archived_sha256"],
                              "source_name": coord[0], "source_location": coord[1], "source_city": coord[2],
                              "source_uf": coord[3], "source_label": coord[4], "identity_source_url": SOURCES[slot],
                              **({"source_entry_1980": {key: row.get(key) for key in (
                                  "entry_phase", "entry_group", "source_group", "entry_route")}}
                                 if year == 1980 and (coord in STATE_COORDS_1980 or coord in PRATA_COORDS_1980) else {}),
                              **({"source_entry_1982": {key: row.get(key) for key in ("entry_phase", "entry_group", "entry_route")}}
                                 if year == 1982 and (coord in STATE_COORDS_1982 or coord == SAO_PAULO_RS_1982) else {}),
                              **({"source_entry_1985": {key: row.get(key) for key in ("source_group", "entry_route")}}
                                 if year == 1985 and coord in LAST_COORDS_1985 else {}),
                              **({"source_entry_1986": {key: row.get(key) for key in (
                                  "entry_level", "main_entry_phase", "entry_route", "source_initial_group",
                                  "source_initial_table_name", "source_parallel_group", "source_main_group",
                                  "derived_main_group")}}
                                 if year == 1986 and (coord in IDENTITY_COORDS_1986 or coord in PARALLEL_COORDS_1986) else {}),
                              **({"identity_fixture_url": matchday_anchor} if matchday_anchor else {})})
        if found != KEY_YEARS[year] or len(mapped) != report["mapped_count"]:
            raise ValueError("Cobertura ou coordenada literal divergente")
    if seen_years != KEY_YEARS.keys():
        raise ValueError("Cobertura anual do lote divergente")
    return {"schema_version": 1, "scope": "candidate_identity_only", "rows": rows, "proposals": proposals,
            "proposed_count": len(proposals), "coverage": dict(Counter(p["club_id_candidate"] for p in proposals)),
            "approved_results": 0, "ranking_authorized": False}


def build_review(*, root=ROOT):
    root = Path(root)
    catalog = json.loads((root / "config/observatory.json").read_text(encoding="utf-8"))
    evidence = json.loads((root / "config/evidence_inventory.json").read_text(encoding="utf-8"))
    archives = {x["year"]: x["sha256"] for x in evidence["evidence"] if x["year"] in KEY_YEARS
                and x["evidence_id"] == f"rsssf-a-{x['year']}"}
    reports = [import_module(f".serie_a_participation_{y}", __package__).build_review(root=root) for y in KEY_YEARS]
    return build_overlay(reports, archives, {c["id"] for c in catalog["clubs"]} - CATALOG_REGISTERED_AFTER_HISTORICAL_REVIEW)


if __name__ == "__main__":
    print(json.dumps(build_review(), ensure_ascii=False, indent=2))
