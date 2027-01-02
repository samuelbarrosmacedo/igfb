"""Occurrence-scoped historical identity links, separate from scoring eligibility."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from .candidates import ROOT

# These aliases are only applied to the listed historical occurrences.
GROUPS = {
    'olaria': ('Rio de Janeiro','RJ',(1973, 1974),{'olaria', 'historical:olaria'},{'Olaria'}),
    'campo_grande_rj': ('Rio de Janeiro','RJ',(1979, 1983),{'campo_grande_rj', 'historical:campo_grande_rj'},{'Campo Grande'}),
    'operario_varzea_grande': ('Várzea Grande','MT',(1979, 1984, 1986),{'operario_varzea_grande', 'historical:operario_varzea_grande'},{'Operário-MT'}),
    'noroeste_bauru': ('Bauru','SP',(1978,),{'noroeste_bauru', 'historical:noroeste_bauru'},{'Noroeste'}),
    'auto_esporte_pi': ('Teresina','PI',(1984,),{'auto_esporte_pi', 'historical:auto_esporte_pi'},{'Auto Esporte'}),
    'guara_df': ('Brasília','DF',(1979,),{'guara_df', 'historical:guara_df'},{'Guará'}),
    'taguatinga_df': ('Taguatinga','DF',(1982,),{'taguatinga_df', 'historical:taguatinga_df'},{'Taguatinga'}),
    'itabuna_ec': ('Itabuna','BA',(1978, 1979),{'itabuna_ec', 'historical:itabuna_ec'},{'Itabuna'}),
    'corumbaense_historico': ('Corumbá','MS',(1985,),{'corumbaense', 'historical:corumbaense'},{'Corumbaense'}),

    'gremio_maringa': ('Maringá','PR',(1978, 1979, 1982),{'gremio_maringa', 'historical:gremio_maringa'},{'Grêmio Maringá'}),
    'novo_hamburgo': ('Novo Hamburgo','RS',(1979,),{'novo_hamburgo', 'historical:novo_hamburgo'},{'Novo Hamburgo'}),
    'caldense': ('Poços de Caldas','MG',(1979,),{'caldense', 'historical:caldense'},{'Caldense'}),
    'itumbiara': ('Itumbiara','GO',(1979,),{'itumbiara', 'historical:itumbiara'},{'Itumbiara'}),
    'goiania': ('Goiânia','GO',(1979,),{'goiania', 'historical:goiania'},{'Goiânia'}),
    'francana': ('Franca','SP',(1979,),{'francana', 'historical:francana'},{'Francana'}),
    'xv_jau': ('Jaú','SP',(1979, 1982),{'xv_jau', 'historical:xv_jau'},{'XV/Novembro (Jaú)', 'XV de Novembro/J'}),
    'internacional_santa_maria': ('Santa Maria','RS',(1982,),{'internacional_santa_maria', 'historical:internacional_santa_maria'},{'Internacional/SM'}),
    'galicia': ('Salvador','BA',(1981, 1983),{'galicia', 'historical:galicia'},{'Galícia'}),
    'leonico': ('Salvador','BA',(1979, 1985),{'leonico', 'historical:leonico'},{'Leônico'}),
    'potiguar_mossoro': ('Mossoró','RN',(1979,),{'potiguar_mossoro', 'historical:potiguar_mossoro'},{'Potiguar'}),

    'tiradentes_pi': ('Teresina','PI',(1973, 1974, 1975, 1979, 1983),
        {'tiradentes_pi', 'historical:tiradentes_pi'}, {'Tiradentes'}),
    'flamengo_pi': ('Teresina','PI',(1976, 1977, 1978, 1980, 1985),
        {'flamengo_pi', 'historical:flamengo_pi'}, {'Flamengo-PI'}),
    'ceub': ('Brasília','DF',(1973, 1974, 1975),
        {'ceub', 'historical:ceub'}, {'CEUB'}),
    'villa_nova_mg': ('Nova Lima','MG',(1978, 1979, 1985),
        {'villa_nova_mg', 'historical:villa_nova_mg'}, {'Villa Nova-MG'}),
    'dom_bosco': ('Cuiabá','MT',(1977, 1978, 1979),
        {'dom_bosco', 'historical:dom_bosco'}, {'Dom Bosco'}),
    'sao_paulo_rio_grande': ('Rio Grande','RS',(1979, 1980, 1982),
        {'sao_paulo_rio_grande', 'historical:sao_paulo_rio_grande'}, {'São Paulo-RS'}),
    'pinheiros_curitiba': ('Curitiba','PR',(1981, 1985),
        {'pinheiros_curitiba', 'historical:pinheiros_curitiba'}, {'Pinheiros'}),

    'brasilia_ec': ('Brasília','DF',(1978,1979,1981,1983,1985),
        {'brasilia_ec','historical:brasilia_ec'}, {'Brasília'}),
    'uberaba': ('Uberaba','MG',(1978,1979,1981,1983),
        {'uberaba','historical:uberaba'}, {'Uberaba'}),
    'fluminense_feira': ('Feira de Santana','BA',(1976,1977,1979),
        {'fluminense_feira','historical:fluminense_feira'}, {'Fluminense-BA'}),
    'goytacaz': ('Campos dos Goytacazes','RJ',(1977,1978,1979),
        {'goytacaz','historical:goytacaz'}, {'Goytacaz'}),
    'comercial_ribeirao_preto': ('Ribeirão Preto','SP',(1978,1979),
        {'comercial_ribeirao_preto','historical:comercial_ribeirao_preto'}, {'Comercial-SP'}),
    'comercial_campo_grande': ('Campo Grande','MS',(1975,1978,1979,1983,1986),
        {'comercial_campo_grande','historical:comercial_campo_grande'}, {'Comercial','Comercial-MT','Comercial-MS'}),

    'rio_negro_am': ('Manaus','AM',(1973,1974,1975,1976,1979,1983),
        {'rio_negro_am','historical:rio_negro_am'}, {'Rio Negro'}),
    'colorado_curitiba': ('Curitiba','PR',(1978,1979,1980,1981,1983),
        {'colorado_curitiba','historical:colorado_curitiba'}, {'Colorado'}),
    'uberlandia': ('Uberlândia','MG',(1978,1979,1984,1985),
        {'uberlandia','historical:uberlandia'}, {'Uberlândia'}),
    'fast_am': ('Manaus','AM',(1977,1978,1979),
        {'fast_am','historical:fast_am'}, {'Fast'}),

    'anapolina_go_historico': ('Anápolis','GO',(1978,1979,1982,1984),
        {'anapolina','historical:anapolina'}, {'Anapolina'}),
    'america_sp': ('São José do Rio Preto','SP',(1978,1980),
        {'america_rio_preto','historical:america_rio_preto'}, {'América-SP'}),
    'rio_branco_es': ('Vitória','ES',(1976,1978,1979,1983,1984,1986),
        {'rio_branco_es','historical:rio_branco_es'}, {'Rio Branco','Rio Branco-ES'}),
    'americano_campos': ('Campos dos Goytacazes','RJ',(1975,1976,1977,1978,1979,1980,1983),
        {'americano_campos','historical:americano_campos'}, {'Americano'}),
    'gama_df': ('Gama','DF',(1979,1980,2001,2002), {'historical:gama'}, {'Gama'}),
    'america_mg': ('Belo Horizonte', 'MG', (1971,1972,1973,1974,1975,1976,1977,1978,1979,1993,2001),
        {'america_mg','historical:america_mg'}, {'América-MG'}),
    'goias': ('Goiânia', 'GO', (1973,1975,1976,1977,1978,1979,1981,1982,1983,1984,1985,1986,1988,1989,1990,1991,1992,1993,1996,1997,2001,2002),
        {'goias','historical:goias'}, {'Goiás'}),
    'avai': ('Florianópolis', 'SC', (1974,1976,1977,1979),
        {'avai','historical:avai'}, {'Avaí'}),
    'chapecoense': ('Chapecó', 'SC', (1978,1979),
        {'chapecoense','historical:chapecoense'}, {'Chapecoense'}),
    'atletico_go': ('Goiânia', 'GO', (1979,1980,1986),
        {'historical:atletico_go'}, {'Atlético-GO'}),
    'criciuma': ('Criciúma', 'SC', (1979,1988,1993,1997),
        {'historical:criciuma'}, {'Criciúma'}),
    'abc_rn': ('Natal', 'RN', (1972, 1976, 1977, 1978, 1979, 1984, 1985),
        {'abc_rn', 'historical:abc'}, {'ABC'}),
    'alecrim': ('Natal', 'RN', (1986,),
        {'historical:alecrim'}, {'Alecrim'}),
    'america_gb': ('Rio de Janeiro', 'RJ', (1971, 1972, 1973, 1974, 1975, 1976, 1977, 1978, 1979, 1980, 1982, 1983, 1984, 1985, 1986, 1988),
        {'america_gb', 'historical:america_gb'}, {'América', 'América-RJ', 'América-GB'}),
    'america_rn': ('Natal', 'RN', (1973, 1974, 1975, 1976, 1977, 1978, 1979, 1980, 1981, 1982, 1983, 1997),
        {'america_rn', 'historical:america_rn'}, {'América-RN', 'América/RN'}),
    'asa': ('Arapiraca', 'AL', (1979,),
        {'historical:asa'}, {'ASA'}),
    'bangu': ('Rio de Janeiro', 'RJ', (1978,),
        {'bangu'}, {'Bangu'}),
    'botafogo_pb': ('João Pessoa', 'PB', (1976, 1977, 1978, 1979, 1980, 1985, 1986),
        {'botafogo_pb', 'historical:botafogo_pb'}, {'Botafogo-PB'}),
    'botafogo_sp': ('Ribeirão Preto', 'SP', (1976, 1977, 1978, 1983, 1999, 2001),
        {'botafogo_sp', 'historical:botafogo_ribeirao', 'historical:botafogo_sp'}, {'Botafogo-SP', 'Botafogo/SP'}),
    'brasil_pelotas': ('Pelotas', 'RS', (1978, 1979, 1984, 1985),
        {'brasil_pelotas', 'historical:brasil_pelotas'}, {'Brasil', 'Brasil (Pelotas)'}),
    'campinense_pb': ('Campina Grande', 'PB', (1975, 1978, 1979, 1981),
        {'campinense', 'historical:campinense'}, {'Campinense'}),
    'caxias': ('Caxias do Sul', 'RS', (1976, 1977, 1978, 1979),
        {'caxias', 'historical:caxias'}, {'Caxias'}),
    'central_pe': ('Caruaru', 'PE', (1979, 1986),
        {'historical:central_caruaru'}, {'Central'}),
    'colatina_aa': ('Colatina', 'ES', (1979,),
        {'historical:aa_colatina'}, {'Colatina'}),
    'confianca': ('Aracaju', 'SE', (1976, 1977, 1978, 1979, 1984),
        {'confianca', 'historical:confianca'}, {'Confiança'}),
    'crb': ('Maceió', 'AL', (1972, 1973, 1976, 1977, 1978, 1979, 1980, 1981, 1984),
        {'crb', 'historical:crb'}, {'CRB'}),
    'csa': ('Maceió', 'AL', (1974, 1975, 1976, 1977, 1978, 1979, 1981, 1982, 1983, 1985, 1986),
        {'csa', 'historical:csa'}, {'CSA'}),
    'desportiva_es': ('Cariacica', 'ES', (1973, 1974, 1975, 1976, 1977, 1978, 1979, 1980, 1981, 1982, 1985),
        {'desportiva_es', 'historical:desportiva_es'}, {'Desportiva'}),
    'ferroviaria_sp': ('Araraquara', 'SP', (1983,),
        {'historical:ferroviaria_araraquara'}, {'Ferroviária'}),
    'ferroviario_ce': ('Fortaleza', 'CE', (1979, 1980, 1981, 1982, 1983, 1984),
        {'historical:ferroviario_ce'}, {'Ferroviário'}),
    'figueirense': ('Florianópolis', 'SC', (1973, 1975, 1976, 1978, 1979, 2002),
        {'figueirense', 'historical:figueirense'}, {'Figueirense'}),
    'inter_limeira': ('Limeira', 'SP', (1979, 1981, 1982, 1986, 1989, 1990),
        {'historical:inter_limeira', 'historical:internacional_limeira_sp'}, {'Internacional-SP'}),
    'itabaiana_se': ('Itabaiana', 'SE', (1974, 1979, 1980, 1981, 1982),
        {'historical:itabaiana', 'itabaiana_se'}, {'Itabaiana'}),
    'joinville': ('Joinville', 'SC', (1978, 1979, 1980, 1981, 1982, 1983, 1985),
        {'historical:joinville', 'joinville'}, {'Joinville'}),
    'juventus_sp': ('São Paulo', 'SP', (1983,),
        {'historical:juventus_sp'}, {'Juventus'}),
    'londrina': ('Londrina', 'PR', (1978, 1979, 1981, 1982),
        {'historical:londrina', 'londrina'}, {'Londrina'}),
    'maranhao_ac': ('São Luís', 'MA', (1979, 1980),
        {'historical:maranhao_ac'}, {'Maranhão'}),
    'mixto': ('Cuiabá', 'MT', (1976, 1978, 1979, 1980, 1981, 1982, 1983, 1985),
        {'historical:mixto', 'mixto'}, {'Mixto'}),
    'moto_club': ('São Luís', 'MA', (1973, 1975, 1978, 1979, 1982, 1983, 1984),
        {'historical:moto_club', 'moto_club', 'moto_club_ma'}, {'Moto Clube'}),
    'nacional_am': ('Manaus', 'AM', (1972, 1973, 1974, 1975, 1976, 1977, 1978, 1979, 1980, 1981, 1982, 1984, 1985, 1986),
        {'historical:nacional_am', 'nacional_am'}, {'Nacional', 'Nacional-AM'}),
    'nautico': ('Recife', 'PE', (1972, 1973, 1974, 1975, 1976, 1977, 1978, 1979, 1980, 1981, 1982, 1983, 1984, 1985, 1986, 1989, 1990, 1991, 1992, 1993, 1994),
        {'historical:nautico', 'nautico'}, {'Náutico'}),
    'operario_campo_grande': ('Campo Grande', 'MS', (1974, 1976, 1977, 1978, 1979, 1980, 1981, 1982, 1984, 1986),
        {'operario_campo_grande','historical:operario_campo_grande'}, {'Operário-MS','Operário/CG','Operário/CG-MT'}),
    'operario_pr': ('Ponta Grossa', 'PR', (1979,),
        {'historical:operario_ponta_grossa'}, {'Operário-PR'}),
    'parana': ('Curitiba', 'PR', (1993, 1994, 1996, 1997, 2001, 2002),
        {'historical:parana'}, {'Paraná'}),
    'paysandu': ('Belém', 'PA', (1973, 1974, 1975, 1976, 1977, 1978, 1979, 1981, 1982, 1983, 1985, 1986, 1992, 1993, 1994, 2002),
        {'historical:paysandu', 'paysandu'}, {'Paysandu'}),
    'piaui_ec': ('Teresina', 'PI', (1979, 1986),
        {'historical:piaui_ec'}, {'Piauí'}),
    'ponte_preta': ('Campinas', 'SP', (1976, 1977, 1978, 1980, 1981, 1982, 1983, 1985, 1986, 2001, 2002),
        {'historical:ponte_preta', 'ponte_preta'}, {'Ponte Preta'}),
    'remo': ('Belém', 'PA', (1972, 1973, 1974, 1975, 1977, 1978, 1979, 1980, 1985, 1986, 1993, 1994),
        {'historical:remo', 'remo'}, {'Remo'}),
    'river_pi': ('Teresina', 'PI', (1977, 1978, 1979, 1981, 1982),
        {'historical:river_pi', 'river_pi'}, {'River', 'Ríver'}),
    'sampaio_correa_ma': ('São Luís', 'MA', (1974, 1976, 1977, 1978, 1979, 1981, 1985, 1986),
        {'historical:sampaio_correa', 'sampaio_correa', 'sampaio_correa_ma'}, {'Sampaio Correa', 'Sampaio Corrêa'}),
    'santa_cruz': ('Recife', 'PE', (1971, 1972, 1973, 1974, 1975, 1976, 1979, 1980, 1981, 1984, 1985, 1986, 1988, 1993, 2001),
        {'historical:santa_cruz', 'santa_cruz'}, {'Santa Cruz'}),
    'sao_bento_sorocaba': ('Sorocaba', 'SP', (1979,),
        {'historical:sao_bento_sorocaba'}, {'São Bento'}),
    'sao_jose_sp': ('São José dos Campos', 'SP', (1982, 1990),
        {'historical:sao_jose_dos_campos_sp', 'historical:sao_jose_sp'}, {'São José'}),
    'sergipe': ('Aracaju', 'SE', (1972, 1973, 1975, 1977, 1978, 1979, 1983, 1985, 1986),
        {'historical:sergipe', 'sergipe'}, {'Sergipe'}),
    'sobradinho_df': ('Brasília', 'DF', (1986,),
        {'historical:sobradinho_df'}, {'Sobradinho'}),
    'treze_pb': ('Campina Grande', 'PB', (1976, 1977, 1979, 1982, 1983, 1984, 1986),
        {'historical:treze', 'treze'}, {'Treze'}),
    'tuna_luso': ('Belém', 'PA', (1979, 1984, 1986),
        {'historical:tuna_luso'}, {'Tuna Luso'}),
    'uniao_sao_joao_araras': ('Araras', 'SP', (1993, 1994, 1997),
        {'historical:uniao_sao_joao'}, {'União São João'}),
    'vila_nova_go': ('Goiânia', 'GO', (1977, 1978, 1979, 1980, 1981, 1983, 1985),
        {'historical:vila_nova_go', 'vila_nova_go'}, {'Vila Nova', 'Vila Nova-GO'}),
    'volta_redonda': ('Volta Redonda', 'RJ', (1978,),
        {'volta_redonda'}, {'Volta Redonda'}),
    'xv_piracicaba': ('Piracicaba', 'SP', (1977, 1978, 1979),
        {'historical:xv_piracicaba', 'xv_piracicaba'}, {'XV de Novembro (Pir.)', 'XV de Novembro/P', 'XV/Novembro (P)'}),
}
EXPECTED = {(year, alias): cid for cid, (_, _, years, aliases, _) in GROUPS.items()
            for year in years for alias in aliases}
PREVIOUS_RECEIPT = "docs/evidence/serie-a-historical-identity-bridge-20.json"
SECOND_RECEIPT = "docs/evidence/serie-a-historical-identity-bridge-64.json"
THIRD_RECEIPT = "docs/evidence/serie-a-historical-identity-bridge-155.json"
FOURTH_RECEIPT = "docs/evidence/serie-a-historical-identity-bridge-269.json"
FIFTH_RECEIPT = "docs/evidence/serie-a-historical-identity-bridge-305.json"
SIXTH_RECEIPT = "docs/evidence/serie-a-historical-identity-bridge-351.json"
SEVENTH_RECEIPT = "docs/evidence/serie-a-historical-identity-bridge-370.json"
EIGHTH_RECEIPT = "docs/evidence/serie-a-historical-identity-bridge-382.json"
NINTH_RECEIPT = "docs/evidence/serie-a-historical-identity-bridge-400.json"
TENTH_RECEIPT = "docs/evidence/serie-a-historical-identity-bridge-422.json"
ELEVENTH_RECEIPT = "docs/evidence/serie-a-historical-identity-bridge-446.json"
TWELFTH_RECEIPT = "docs/evidence/serie-a-historical-identity-bridge-462.json"
RECEIPT = "docs/evidence/serie-a-historical-identity-bridge-476.json"

NEW_CARD_ANCHORS = {'rio_negro_am': 'https://www.manaus.am.gov.br/noticia/manaus/prefeito-tomba-predio-do-rio-negro-como-patrimonio-historico/', 'colorado_curitiba': 'https://www.curitiba.pr.gov.br/noticias/em-clima-de-copa-do-mundo-conheca-mais-sobre-a-origem-do-futebol-em-curitiba/83565', 'uberlandia': 'https://www.uberlandia.mg.gov.br/2022/11/01/futel-mantem-importantes-parcerias-com-o-uberlandia-esporte-clube/', 'fast_am': 'https://www.fafamazonas.com.br/site/wap/clubes/nacional-fast-clube/'}
NEW_CARD_ANCHORS.update({'brasilia_ec': 'https://www.sinj.df.gov.br/sinj/Diario/40a47a87-223c-3cfb-9226-87ad4a770d54/6e7b4e02.pdf#page=15', 'uberaba': 'https://www.uberaba.mg.gov.br/portal/acervo/administracao/arquivos/Lei_10203.pdf#page=1', 'fluminense_feira': 'https://fbf.org.br/noticias/detalhe/11502', 'goytacaz': 'https://campos.rj.gov.br/exibirNoticia.php?id_noticia=15090', 'comercial_ribeirao_preto': 'https://futebolpaulista.com.br/Repositorio/Noticia/29216/2949_1.pdf#page=1', 'comercial_campo_grande': 'https://agenciadenoticias.ms.gov.br/entre-a-bola-e-enxada-jovens-veem-no-estadual-de-ms-a-chance-de-crescer-no-futebol/'})
NEW_CARD_ANCHORS.update({'tiradentes_pi': 'https://www.inctfutebol.com.br/_files/ugd/87bf92_611712979a714f40b32c0a6e33dfc11a.pdf#page=225', 'flamengo_pi': 'https://www.centroatleticanodememoria.com.br/enciclopedia/Flamengo-PI', 'ceub': 'https://www.uniceub.br/arquivo/84ng_20250321104948%2Apdf?AID=5455#page=12', 'villa_nova_mg': 'https://www.novalima.mg.gov.br/inicio/noticias/villa_nova_se_tornara_bem_imaterial_de_nova_lima', 'dom_bosco': 'https://www.cuiaba.mt.gov.br/noticias/dom-bosco-completa-98-anos-e-emanuel-destaca-a-importancia-do-clube-para-o-futebol-de-mato-grosso', 'sao_paulo_rio_grande': 'https://www.fgf.com.br/noticia/sport-club-sao-paulo-completa-110-anos', 'pinheiros_curitiba': 'https://www.curitiba.pr.gov.br/noticias/em-clima-de-copa-do-mundo-conheca-mais-sobre-a-origem-do-futebol-em-curitiba/83565'})

NEW_CARD_ANCHORS.update({'gremio_maringa': 'https://federacaopr.com.br/filiados/profissionais/gremio-maringa/', 'novo_hamburgo': 'https://fgf.com.br/clubes/20104', 'caldense': 'https://caldense.com.br/institucional/estatuto-do-clube/', 'itumbiara': 'https://www.fgf.esp.br/pt/clubes/view.php?q=160', 'goiania': 'https://www.fgf.esp.br/media/downloads/374345.pdf#page=1', 'francana': 'https://futebolpaulista.com.br/Repositorio/Noticia/16582/16582_0.pdf#page=1', 'xv_jau': 'https://futebolpaulista.com.br/Repositorio/Noticia/16582/16582_0.pdf#page=1', 'internacional_santa_maria': 'https://www.fgf.com.br/noticia/esporte-clube-internacional-de-santa-maria-completa-90-anos', 'galicia': 'https://fbf.org.br/documentos/regulamento/202409070116reg_fem172024_060924.pdf#page=3', 'leonico': 'https://fbf.org.br/documentos/regulamento/202409070116reg_fem172024_060924.pdf#page=3', 'potiguar_mossoro': 'https://fnf.org.br/clubes/9daa17eb-7288-47cb-93da-ec0dc65024fe'})

NEW_CARD_ANCHORS.update({'olaria': 'https://www.fferj.com.br/noticias/olaria-completa-100-anos-de-fundacao', 'campo_grande_rj': 'https://fferj.com.br/clubes/campo-grande-ac', 'operario_varzea_grande': 'https://www.al.mt.gov.br/docs/doc_3550.pdf#page=124', 'noroeste_bauru': 'https://www2.bauru.sp.gov.br/materia.aspx?n=9368', 'auto_esporte_pi': 'https://acervo.museudofutebol.org.br/pessoas-e-instituicoes/auto-esporte-do-piaui/', 'guara_df': 'https://www.sinj.df.gov.br/sinj/BaixarArquivoDiario.aspx?id_file=6987a968-36e0-3be2-baf4-088dc84fe01d#page=8', 'taguatinga_df': 'https://www.sinj.df.gov.br/sinj/Diario/e542d83a-d0b4-33d9-b253-10aa00f2915a/DODF_0103_12111976.pdf#page=13', 'itabuna_ec': 'https://www.fbf.org.br/noticias/detalhe/10236', 'corumbaense_historico': 'https://www2.ufpel.edu.br/cic/2009/cd/pdf/CH/CH_00475.pdf#page=2'})

ROSTER_ONLY = {
    ('goias',1991): 'Esporte Clube GOIÁS (Goiânia-GO)',
    ('goias',1992): 'GOIÁS Esporte Clube (Goiânia-GO)',
    ('goias',1993): 'GOIÁS Esporte Clube (Goiânia-GO)',
    ('goias',1996): 'Goiás EC (Goiânia-GO)',
    ('america_mg',1993): 'AMÉRICA Futebol Clube (Belo Horizonte-MG)',
    ('criciuma',1993): 'CRICIÚMA Esporte Clube (Criciúma-SC)',
    ('parana', 1993): 'PARANÁ Clube (Curitiba-PR)',
    ('uniao_sao_joao_araras', 1993): 'UNIÃO SÃO JOÃO Esporte Clube (Araras-SP)',
    ('parana', 1994): 'PARANÁ Clube (Curitiba-PR)',
    ('uniao_sao_joao_araras', 1994): 'UNIÃO SÃO JOÃO Esporte Clube (Araras-SP)',
    ('parana', 1996): 'Paraná Clube (Curitiba-PR)',

    **{("nautico", y): "Clube NÁUTICO Capibaribe (Recife-PE)" for y in (1991,1992,1993,1994)},
    **{("paysandu", y): "PAYSANDU Sport Club (Belém-PA)" for y in (1992,1993,1994)},
    ("santa_cruz", 1993): "SANTA CRUZ Futebol Clube (Recife-PE)",
    **{("remo", y): "Clube do REMO (Belém-PA)" for y in (1993,1994)},
}
LATE_WITNESSES = {
    ('gama_df',2001): 'Gama           0-0  Vasco da Gama',
    ('gama_df',2002): 'Bahia          1-0  Gama',
    ('america_mg',2001): 'Botafogo-RJ    1-1  América',
    ('goias',1997): 'Juventude      0-0 Goias',
    ('goias',2001): 'Portuguesa     0-1  Goiás',
    ('goias',2002): 'Goiás          3-1  Portuguesa',
    ('criciuma',1997): 'America        1-1 Criciuma',
    ("uniao_sao_joao_araras", 1997): "Atletico/PR    2-0 Uniao Sao Joao [Jul 6]",
    ('figueirense', 2002): 'Vasco da Gama  2-0  Figueirense',
    ('parana', 1997): 'Parana         2-1 Sport          [Jul 6]',
    ('parana', 2001): 'Paraná         1-0  Cruzeiro',
    ('parana', 2002): 'Paraná         2-1  São Caetano',

    ("america_rn", 1997): "America        1-1 Criciuma",
    ("ponte_preta", 2001): "Flamengo       0-0  Ponte Preta",
    ("ponte_preta", 2002): "Juventude      1-0  Ponte Preta",
}

# Historical place labels are preserved, never rewritten to current jurisdictions.
# Each exception is pinned to a specific occurrence, literal tuple and club anchor.
LC20 = "https://www2.camara.leg.br/legin/fed/leicom/1970-1979/leicomplementar-20-1-julho-1974-372645-publicacaooriginal-1-pl.html"
LC31 = "https://www2.camara.leg.br/legin/fed/leicom/1970-1979/leicomplementar-31-11-outubro-1977-363968-publicacaooriginal-1-pl.html"
CAMPOS_HISTORY = "https://campos.rj.gov.br/app/admin/assets/noticias/docs/4ed8035d1e8757dc7a19187da3d14f70.pdf#page=15"
DF_REGIONS = "https://www.sinj.df.gov.br/sinj/Norma/550/Decreto_456_21_10_1965.html"
DF_NUCLEI = "https://sinj.df.gov.br/sinj/Norma/869/Decreto_571_19_01_1967.html"
AMERICA_STATUTE = "https://americario.com.br/wp-content/uploads/2024/02/Estatuto2018.pdf#page=3"
AMERICANO_MUNICIPAL = "https://www.campos.rj.gov.br/exibirNoticia.php?id_noticia=75053"
GAMA_FEDERATION = "https://ffdf.com.br/pt/clubes/view.php?q=324"
# (historic city, UF, location, label, original club/roster, club anchor, contextual sources)
ANAPOLINA_HISTORIC = "https://fgf.esp.br/pt/clubes/view.php?q=226"
ANAPOLINA_HISTORY = "https://www.fgf.esp.br/pt/clubes/view.php?q=323"
RIO_BRANCO_HISTORY = "https://www.futebolcapixaba.com/arquivo/historia-9/"
RIO_BRANCO_VENUES = "https://www.futebolcapixaba.com/arquivo/estrutura-4/"
CARIACICA_VENUES = "https://cariacica.es.gov.br/noticia/ler/90952/-/popup"
DESPORTIVA_VENUE = "https://futebolcapixaba.com/time/a-desportiva-ferroviaria/"
RIO_BRANCO_CLUB = "https://site.riobrancoes.com.br/historia/"
LOCATION_EXCEPTIONS = {
    ('olaria',1973): (None,'GB','Rio de Janeiro-GB','Olaria','Olaria AC','https://www.fferj.com.br/clubes/olaria-ac',(LC20,)),
    ('olaria',1974): (None,'GB','Rio de Janeiro','Olaria','OLARIA Atlético Clube','https://www.fferj.com.br/clubes/olaria-ac',(LC20,)),
    ('taguatinga_df',1982): ('Brasília','DF',None,'Taguatinga','TAGUATINGA Esporte Clube','https://www.ffdf.com.br/pt/clubes/view.php?q=430',(DF_REGIONS,DF_NUCLEI)),
    **{('goytacaz',y): (None,'RJ','Campos-RJ','Goytacaz','Goytacaz FC',
        'https://campos.rj.gov.br/exibirNoticia.php?id_noticia=15090',(CAMPOS_HISTORY,)) for y in (1977,1979)},
    ('goytacaz',1978): (None,'RJ','Campos-RJ','Goytacaz','Goytacaz FC',
        'https://campos.rj.gov.br/app/assets/diario-oficial/link/6488#page=2',(CAMPOS_HISTORY,)),
    ('comercial_campo_grande',1975): (None,'MT','Campo Grande-MT','Comercial-MS','EC Comercial',
        NEW_CARD_ANCHORS['comercial_campo_grande'],(LC31,)),
    ('comercial_campo_grande',1978): (None,'MT','Campo Grande-MT','Comercial-MT','EC Comercial',
        'https://www.setesc.ms.gov.br/governo-do-estado-reafirma-compromisso-com-clubes-e-lanca-o-estadual-de-futebol-2023/',(LC31,)),

    **{('anapolina_go_historico',y): (None,'GO','Anápolis-GO','Anapolina','AA Anapolina',
       ANAPOLINA_HISTORY,(ANAPOLINA_HISTORIC,)) for y in (1978,1979)},
    **{('anapolina_go_historico',y): ('Anápolis','GO',None,'Anapolina','Associação Atlética ANAPOLINA',
       ANAPOLINA_HISTORY,(ANAPOLINA_HISTORIC,)) for y in (1982,1984)},
    ('rio_branco_es',1976): (None,'ES','Cariacica-ES','Rio Branco-ES','Rio Branco AC',
        RIO_BRANCO_CLUB,(RIO_BRANCO_VENUES,DESPORTIVA_VENUE,CARIACICA_VENUES)),
    **{('rio_branco_es',y): (None,'ES','Cariacica-ES','Rio Branco','Rio Branco AC',
        RIO_BRANCO_HISTORY,(RIO_BRANCO_VENUES,DESPORTIVA_VENUE,CARIACICA_VENUES)) for y in (1978,1979)},
    **{('rio_branco_es',y): ('Cariacica','ES',None,'Rio Branco','RIO BRANCO Atlético Clube',
        RIO_BRANCO_HISTORY,(RIO_BRANCO_VENUES,CARIACICA_VENUES)) for y in (1983,1984)},
    ('rio_branco_es',1986): (None,'ES','Cariacica-ES','Rio Branco','Rio Branco AC',
        RIO_BRANCO_HISTORY,(RIO_BRANCO_VENUES,CARIACICA_VENUES)),
    **{('america_gb', y): (None,'GB','Rio de Janeiro-GB','América-GB','América FC',AMERICA_STATUTE,(LC20,))
       for y in (1971,1972,1973)},
    ('america_gb',1974): (None,'GB','Rio de Janeiro','América-GB','AMÉRICA Futebol Clube',AMERICA_STATUTE,(LC20,)),
    ('operario_campo_grande',1974): (None,'MT','Campo Grande','Operário/CG','OPERÁRIO Futebol Clube',
        'https://hemeroteca-pdf.bn.gov.br/098086/per098086_1974_06719.pdf#page=6',(LC31,)),
    ('operario_campo_grande',1976): (None,'MT','Campo Grande-MT','Operário/CG-MT','Operário FC',
        'https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/serie-d/2026/20041',(LC31,)),
    ('operario_campo_grande',1977): (None,'MT','Campo Grande-MT','Operário/CG','Operário FC',
        'https://www.saopaulofc.net/campeao-brasileiro-de-1977/',(LC31,)),
    ('operario_campo_grande',1978): (None,'MT','Campo Grande-MT','Operário/CG-MT','Operário FC',
        'https://www.fundesporte.ms.gov.br/wp-content/uploads/2023/05/Justificativa-Serie-D-Operario-2023.pdf#page=2',(LC31,)),
    **{('americano_campos',y): (None,'RJ','Campos-RJ','Americano','Americano FC',AMERICANO_MUNICIPAL,(CAMPOS_HISTORY,))
       for y in (1975,1976,1977,1978,1979)},
    **{('americano_campos',y): (None,'RJ','Campos-RJ','Americano','AMERICANO Futebol Clube',AMERICANO_MUNICIPAL,(CAMPOS_HISTORY,))
       for y in (1980,1983)},
    ('gama_df',1979): (None,'DF','Brasília-DF','Gama','SE Gama',GAMA_FEDERATION,(DF_REGIONS,DF_NUCLEI)),
    ('gama_df',1980): ('Brasília','DF',None,'Gama','Sociedade Esportiva do GAMA',GAMA_FEDERATION,(DF_REGIONS,DF_NUCLEI)),
    **{('gama_df',y): ('Brasília','DF',None,'Gama','SE Gama (Brasília-DF)',GAMA_FEDERATION,(DF_REGIONS,DF_NUCLEI))
       for y in (2001,2002)},
}

def _candidate(detail):
    return detail.get("club_id_candidate") or detail.get("proposed_identity_id")


def _digest(value):
    return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":")).encode()).hexdigest()


def build_bridge(reports, catalog, inventory, root):
    root = Path(root)
    clubs = {row["id"]: row for row in catalog}
    sources = {row["evidence_id"]: row for row in inventory}
    if len(clubs) != len(catalog) or len(sources) != len(inventory):
        raise ValueError("Catálogo ou inventário duplicado")
    for cid, (city, uf, _, _, _) in GROUPS.items():
        if (clubs[cid]["city"], clubs[cid]["state"]) != (city, uf):
            raise ValueError("Identidade de destino divergente")
    mapped, seen, members = {}, set(), set()
    row_count = proposal_count = 0

    def original(row, year):
        evidence = sources[row["evidence_id"]]
        if (evidence["edition_id"], evidence["year"], evidence["sha256"]) != (
                f"brasileirao:{year}", year, row["archived_sha256"]):
            raise ValueError("Inventário não corresponde à ocorrência")
        key = (evidence["file"], evidence["archive_member"], evidence["sha256"])
        if key not in members:
            with ZipFile(root / key[0]) as bundle:
                if sha256(bundle.read(key[1])).hexdigest() != key[2]:
                    raise ValueError("Original arquivado divergente")
            members.add(key)

    for report in reports:
        if report["approved_results"] != 0 or report["ranking_authorized"] is not False:
            raise ValueError("Lote histórico deixou de ser candidato")
        rows = report["rows"]
        detailed = report.get("proposals", [r for r in rows if r.get("club_id_candidate")])
        selected = [r for r in detailed if (r.get("year"),_candidate(r)) in EXPECTED]
        details = {(r["year"],_candidate(r)): r for r in selected}
        if len(details) != len(selected):
            raise ValueError("Detalhe duplicado")
        row_count += len(rows)
        proposal_count += sum(bool(r["club_id_candidate"]) for r in rows)
        for row in rows:
            year, candidate, current = row["year"], row["club_id_candidate"], row["club_id"]
            if row["approved"] is not False or bool(candidate) == bool(current):
                raise ValueError("Linha histórica inválida")
            target = EXPECTED.get((year, candidate))
            identity = target or current or candidate.removeprefix("historical:")
            key = (year, identity)
            if key in seen:
                raise ValueError("Identidade duplicada por edição")
            seen.add(key)
            if target is None:
                continue
            detail = details[(year, candidate)]
            city, uf, _, _, labels = GROUPS[target]
            if detail.get("edition_id", f"brasileirao:{year}") != f"brasileirao:{year}":
                raise ValueError("Edição divergente")
            label = (detail.get("source_label") or detail.get("source_table_name")
                     or detail.get("match_name"))
            if label not in labels:
                raise ValueError("Nome histórico divergente")
            location = detail.get("source_location")
            source_city = detail.get("source_city")
            source_uf = detail.get("source_uf")
            anchors = [detail[k] for k in ("identity_evidence_url", "identity_anchor_url",
                        "identity_source_url", "secondary_identity_source_url") if detail.get(k)]
            if target == "botafogo_sp" and year == 1999:
                if (source_city, source_uf, location) != (None, None, None) or (
                    detail.get("played_witness") != "Botafogo/SP   4-2 Portuguesa"
                    or detail.get("secondary_identity_source_url") != "https://botafogofutebolsa.com.br/ratinho/"):
                    raise ValueError("Testemunho específico de 1999 divergente")
            elif (target, year) in LOCATION_EXCEPTIONS:
                hc, hu, hl, name, literal, anchor, context = LOCATION_EXCEPTIONS[(target, year)]
                if (source_city, source_uf, location, label, detail.get("source_roster") or detail.get("source_name")) != (hc, hu, hl, name, literal) or anchor not in anchors:
                    raise ValueError("Exceção geográfica histórica divergente")
                anchors.extend(context)
            elif (target, year) in ROSTER_ONLY:
                if (source_city, location, source_uf) != (None, None, uf) or detail.get("source_roster") != ROSTER_ONLY[(target, year)]:
                    raise ValueError("Elenco histórico literal divergente")
            elif source_uf != uf or not (
                    location in (city, f"{city}-{uf}") or (isinstance(source_city, str) and source_city.casefold() == city.casefold())):
                raise ValueError("Local histórico divergente")
            if target == "botafogo_sp" and year == 2001 and detail.get("played_witness") != "Botafogo-SP    2-2  São Paulo":
                raise ValueError("Testemunho específico de 2001 divergente")
            if (target, year) == ("santa_cruz", 2001) and detail.get("played_witness") != "Santos         1-1  Santa Cruz":
                raise ValueError("Testemunho específico de Santa Cruz em 2001 divergente")
            if (target, year) == ("paysandu", 2002) and detail.get("played_witness") != "São Paulo      4-2  Paysandu":
                raise ValueError("Testemunho específico de Paysandu em 2002 divergente")
            if (target, year) in LATE_WITNESSES and detail.get("played_witness") != LATE_WITNESSES[(target, year)]:
                raise ValueError("Testemunho adicional de jogo divergente")
            if target == "itabuna_ec":
                if (detail.get("source_roster") or detail.get("source_name")) != "Itabuna AC":
                    raise ValueError("Divergência nominal histórica de Itabuna alterada")
                anchors.extend(("https://fbf.org.br/noticias/detalhe/11044",
                    "https://auniao.pb.gov.br/servicos/copy_of_jornal-a-uniao/2022/agosto/jornal-em-pdf-27-08-22-cdepc.pdf#page=22",
                    "https://arquivosfutebolbrasil.com.br/blog/category/fotos-historicas/page/30/"))
            if target == "corumbaense_historico":
                anchors.append("https://do.corumba.ms.gov.br/portal/edicoes/download/5554#page=23")
            original(detail, year)
            for p in detail.get("identity_precedents", []):
                py = int(p["edition_id"].split(":")[-1])
                original(p, py)
                anchors.append(p["identity_evidence_url"])
            if target in NEW_CARD_ANCHORS:
                anchors.append(NEW_CARD_ANCHORS[target])
            if not anchors or any(not a.startswith("https://") for a in anchors):
                raise ValueError("Âncora institucional ou precedente ausente")
            mapped[key] = {"year": year, "edition_id": f"brasileirao:{year}",
                "original_candidate": candidate, "catalog_id": target,
                "evidence_id": detail["evidence_id"], "archived_sha256": detail["archived_sha256"],
                "source_label": label, "source_location": location, "source_city": source_city,
                "source_uf": source_uf, "identity_anchors": sorted(set(anchors)),
                "source_row_sha256": _digest(detail), "approved_result": False}
    expected_keys = {(year, cid) for cid, (_, _, years, _, _) in GROUPS.items() for year in years}
    if set(mapped) != expected_keys or row_count != 1097 or proposal_count != 517:
        raise ValueError("Cobertura histórica divergente")
    return {"scope": "historical_identity_only", "occurrences": row_count,
            "original_proposals": proposal_count, "corroborated_links": len(mapped),
            "remaining_proposals": proposal_count - len(mapped),
            "archive_members_checked": len(members), "duplicate_keys": 0,
            "eligibility_decided": False, "approved_results": 0, "ranking_authorized": False,
            "links": [mapped[key] for key in sorted(mapped)]}


def build_report(root=ROOT):
    from .m07_documentary_summary import overlay_71, overlay_75, overlay_77, overlay_79, overlay_88, overlay_91, overlay_97, overlay_01
    root = Path(root)
    return build_bridge([f(root=root) for f in (overlay_71, overlay_75, overlay_77, overlay_79,
                        overlay_88, overlay_91, overlay_97, overlay_01)],
                        json.loads((root / "config/observatory.json").read_text())["clubs"],
                        json.loads((root / "config/evidence_inventory.json").read_text())["evidence"], root)


def verify_receipt(root=ROOT):
    report = build_report(root)
    if report != json.loads((Path(root)/RECEIPT).read_text()):
        raise ValueError("Recibo de vínculos históricos divergente")
    for receipt in (PREVIOUS_RECEIPT, SECOND_RECEIPT, THIRD_RECEIPT, FOURTH_RECEIPT, FIFTH_RECEIPT, SIXTH_RECEIPT, SEVENTH_RECEIPT, EIGHTH_RECEIPT, NINTH_RECEIPT, TENTH_RECEIPT, ELEVENTH_RECEIPT, TWELFTH_RECEIPT):
        previous = json.loads((Path(root)/receipt).read_text())
        old_keys = {(r["year"], r["catalog_id"]) for r in previous["links"]}
        if [r for r in report["links"] if (r["year"], r["catalog_id"]) in old_keys] != previous["links"]:
            raise ValueError("Ponte anterior alterada")
    return report


if __name__ == "__main__":
    print(json.dumps(build_report(), ensure_ascii=False, indent=2))
