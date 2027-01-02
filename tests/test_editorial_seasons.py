import hashlib
import json
from unittest import TestCase
from urllib.parse import urlparse

from igfb_agent.editorial_cups import build_editorial_cups, render
from igfb_agent.editorial_standings import ROOT, build_standings
from igfb_agent.public_export import build_public_data


class EditorialSeasonsTests(TestCase):
    base = ROOT / "web/src/data"

    def test_full_modern_tables_are_reproducible(self):
        data = build_standings()
        self.assertEqual(data, json.loads((self.base / "editorial-standings.json").read_text()))
        self.assertEqual([d["year"] for d in data], list(range(2003, 2027)))
        self.assertEqual(sum(len(d["rows"]) for d in data), 490)
        current = data[-1]["rows"]
        self.assertEqual(len({x[2] for x in current if x[2]}), 20)
        self.assertEqual([x[3] for x in current], [82,75,72,63,60,58,56,53,53,52,49,47,47,44,44,44,43,41,32,25])
        self.assertEqual(current[-2:], [[19,"Remo","remo",32,38,-25],[20,"Chapecoense","chapecoense",25,38,-37]])

    def test_other_competitions_include_official_2026_cup_final(self):
        data = build_editorial_cups()
        self.assertEqual((self.base / "editorial-cups.json").read_text(), render(data))
        index = {(t["competition"], t["year"]): t for t in data}
        self.assertEqual(len(index), 175)
        self.assertEqual(len([t for t in data if t["competition"] == "libertadores"]), 56)
        self.assertEqual(len([t for t in data if t["competition"] == "copa_do_brasil"]), 38)
        current = index["copa_do_brasil",2026]
        self.assertNotIn("scheduled", current)
        self.assertEqual([(r["clubId"], r["role"]) for r in current["rows"]],
                         [("palmeiras", "Campeão"), ("gremio", "Vice-campeão")])
        self.assertEqual(current["source"]["label"], "CBF")
        source = urlparse(current["source"]["url"])
        self.assertEqual(source.hostname, "www.cbf.com.br")
        self.assertTrue(source.path.endswith("/palmeiras-e-penta-da-copa-do-brasil"))

    def test_historical_cup_finals_reuse_exact_catalogue_crosswalk(self):
        from igfb_agent.copa_do_brasil_catalog_crosswalk import build_crosswalk, load_overlay
        editions = {f'{e["competition"]}:{e["year"]}': e for e in build_editorial_cups()}
        for entry in build_crosswalk():
            with self.subTest(id=entry["edition_id"]):
                role = "Campeão" if entry["outcome"] == "champion" else "Vice-campeão"
                rows = [r for r in editions[entry["edition_id"]]["rows"] if r["role"] == role]
                self.assertEqual([r["clubId"] for r in rows], [entry["club_id"]])
                self.assertIs(entry["identity_only"], True)
        historical = load_overlay()
        self.assertEqual(len(historical), 12)
        self.assertEqual(sum(r["catalog_club_id"] is None for r in historical), 6)
        self.assertTrue(all(r["ranking_authorized"] is False for r in historical))

    def test_state_finals_have_federation_sources_and_do_not_change_scoring(self):
        sources = {(t["competition"],t["year"]):t for t in build_editorial_cups()}
        self.assertEqual([sources["carioca",year]["rows"][1]["name"] for year in (2024,2025,2026)],
                         ["Nova Iguaçu","Fluminense","Fluminense"])
        for comp, champion, runner, source in [
            ("paulista", "palmeiras", "novorizontino", "FPF"), ("mineiro", "cruzeiro", "atletico_mg", "FMF"),
            ("gaucho","gremio","internacional","FGF")
        ]:
            entry = sources[comp,2026]
            self.assertEqual([row["clubId"] for row in entry["rows"]],[champion,runner])
            self.assertEqual(entry["source"]["label"], source)
        data = build_public_data(current_year=2026)
        states = {c["id"]:c for c in data["observatory.json"]["competitions"] if c["jurisdiction"]=="state"}
        expected = {
            "baiano": ("BA", "Bahia", "Vitória", "www.fbf.org.br"),
            "pernambucano": ("PE", "Sport", "Náutico", "www.fpf-pe.com.br"),
            "cearense": ("CE", "Fortaleza", "Ceará", "futebolcearense.com.br"),
            "paranaense": ("PR", "Operário Ferroviário", "Londrina", "federacaopr.com.br"),
            "catarinense": ("SC", "Barra FC", "Chapecoense", "fcf.com.br"),
            "goiano": ("GO", "Goiás", "Atlético Goianiense", "www.fgf.esp.br"),
            "alagoano": ("AL", "CRB", "ASA", "www.futeboldealagoas.net"),
            "amazonense": ("AM", "Nacional-AM", "Amazonas SAF", "fafamazonas.com.br"),
            "candangao": ("DF", "Gama", "Sobradinho", "www.ffdf.com.br"),
            "tocantinense": ("TO", "Tocantinópolis", "União-TO", "ocoletivo.com.br"),
            "roraimense": ("RR", "GAS", "Baré", "www.folhabv.com.br"),
            "rondoniense": ("RO", "Guaporé", "Rondoniense", "ffer.com.br"),
            "amapaense": ("AP", "Santos-AP", "São José-AP", "fafamapa.com.br"),
            "acreano": ("AC", "Santa Cruz-AC", "Rio Branco-AC", "ffac.com.br"),
            "sul_mato_grossense": ("MS", "Operário-MS", "Bataguassu", "ge.globo.com"),
            "maranhense": ("MA", "IAPE", "Maranhão", "www.futebolmaranhense.com.br"),
            "piauiense": ("PI", "Piauí", "Atlético-PI", "ffp-pi.com.br"),
            "paraibano": ("PB", "Botafogo-PB", "Sousa", "www.auniao.pb.gov.br"),
            "capixabao": ("ES", "Porto Vitória", "Serra-ES", "futebolcapixaba.com"),
            "sergipano": ("SE", "Sergipe", "Confiança", "fsf-se.com.br"),
            "potiguar": ("RN", "América-RN", "ABC", "www.fnf.org.br"),
            "mato_grossense": ("MT", "Mixto", "Luverdense", "www.fmfmt.com.br"),
        }
        self.assertEqual(set(states), {"carioca","paulista","mineiro","gaucho","paraense", *expected})
        self.assertEqual(states["paraense"]["state"], "PA")
        self.assertIsNone(states["paraense"]["scoring_category"])
        for competition, (uf, winner, runner, domain) in expected.items():
            entry = sources[competition, 2026]
            self.assertEqual(states[competition]["state"], uf)
            self.assertEqual([(r["name"], r["role"]) for r in entry["rows"]],
                             [(winner, "Campeão"), (runner, "Vice-campeão")])
            self.assertEqual(urlparse(entry["source"]["url"]).hostname, domain)
        self.assertTrue(all(states[x]["scoring_category"] is None for x in states if x != "carioca"))

    def test_fourteen_state_competitions_show_both_recent_editions(self):
        state_finals = {
            "carioca": (("flamengo", "fluminense"), "www.fferj.com.br"),
            "paulista": (("corinthians", "palmeiras"), "www.futebolpaulista.com.br"),
            "mineiro": (("atletico_mg", "america_mg"), "esumula.fmf.com.br"),
            "gaucho": (("internacional", "gremio"), "fgf.com.br"),
            "baiano": (("bahia", "vitoria"), "www.fbf.org.br"),
            "pernambucano": (("sport", "retro_pe"), "www.fpf-pe.com.br"),
            "cearense": (("ceara", "fortaleza"), "futebolcearense.com.br"),
            "paranaense": (("operario_pr", "maringa_fc"), "federacaopr.com.br"),
            "catarinense": (("avai", "chapecoense"), "fcf.com.br"),
            "paraense": (("remo", "paysandu"), "www.fpfpara.com.br"),
            "goiano": (("vila_nova_go", "anapolis_go"), "www.fgf.esp.br"),
            "alagoano": (("crb", "asa"), "futeboldealagoas.net"),
            "amazonense": (("amazonas_saf", "nacional_am"), "www.fafamazonas.com.br"),
            "candangao": (("gama_df", "capital_df"), "www.ffdf.com.br"),
            "tocantinense": (("araguaina_to", "tocantinopolis_to"), "ge.globo.com"),
            "roraimense": (("gas_rr", "monte_roraima_rr"), "www.futebolinterior.com.br"),
            "rondoniense": (("porto_velho_ro", "guapore_ro"), "ffer.com.br"),
            "amapaense": (("trem_ap", "oratorio_ap"), "tremdesportivoclub.com"),
            "acreano": (("independencia_ac", "galvez_ac"), "ffac.com.br"),
            "sul_mato_grossense": (("operario_campo_grande", "ivinhema_ms"), "www.cbf.com.br"),
            "maranhense": (("maranhao_ac", "imperatriz_ma"), "futebolmaranhense.com.br"),
            "piauiense": (("piaui_ec", "fluminense_pi"), "www.ffp-pi.com.br"),
            "paraibano": (("sousa_pb", "botafogo_pb"), "www.cbf.com.br"),
            "capixabao": (("rio_branco_es", "porto_vitoria_es"), "futebolcapixaba.com"),
            "sergipano": (("confianca", "itabaiana_se"), "fsf-se.com.br"),
            "potiguar": (("america_rn", "abc_rn"), "fnf.org.br"),
            "mato_grossense": (("primavera_mt", "cuiaba"), "www.fmfmt.com.br"),
        }
        editions = {(e["competition"], e["year"]): e for e in build_editorial_cups()}
        for cid, (expected, domain) in state_finals.items():
            with self.subTest(cid=cid):
                a = editions[cid, 2025]
                self.assertIn((cid, 2026), editions)
                self.assertEqual(tuple(r["clubId"] or r["name"] for r in a["rows"]), expected)
                self.assertEqual(tuple(r["role"] for r in a["rows"]), ("Campeão", "Vice-campeão"))
                self.assertEqual(urlparse(a["source"]["url"]).hostname, domain)

    def test_thirteen_state_competitions_show_2024_finals(self):
        expected = {
            "carioca": ("flamengo", "nova_iguacu"),
            "paulista": ("palmeiras", "santos"),
            "mineiro": ("atletico_mg", "cruzeiro"),
            "gaucho": ("gremio", "juventude"),
            "baiano": ("vitoria", "bahia"),
            "pernambucano": ("sport", "nautico"),
            "cearense": ("ceara", "fortaleza"),
            "paranaense": ("athletico_pr", "maringa_fc"),
            "catarinense": ("criciuma", "brusque"),
            "goiano": ("atletico_go", "vila_nova_go"),
            "alagoano": ("crb", "asa"),
            "amazonense": ("manaus", "amazonas_saf"),
            "candangao": ("ceilandia_df", "capital_df"),
            "tocantinense": ("uniao_to", "tocantinopolis_to"),
            "roraimense": ("gas_rr", "sao_raimundo_rr"),
            "rondoniense": ("porto_velho_ro", "barcelona_ro"),
            "amapaense": ("trem_ap", "oratorio_ap"),
            "acreano": ("independencia_ac", "humaita_ac"),
            "sul_mato_grossense": ("operario_campo_grande", "dourados_ms"),
            "maranhense": ("sampaio_correa_ma", "maranhao_ac"),
            "piauiense": ("altos", "parnahyba_pi"),
            "paraibano": ("sousa_pb", "botafogo_pb"),
            "capixabao": ("rio_branco_es", "rio_branco_fc_es"),
            "sergipano": ("confianca", "sergipe"),
            "potiguar": ("america_rn", "santa_cruz_natal"),
            "mato_grossense": ("cuiaba", "uniao_rondonopolis"),
        }
        editions = {(e["competition"], e["year"]): e for e in build_editorial_cups()}
        for cid, clubs in expected.items():
            with self.subTest(cid=cid):
                self.assertEqual(tuple(r["clubId"] or r["name"] for r in editions[cid, 2024]["rows"]), clubs)
                self.assertTrue(all((cid, year) in editions for year in (2024, 2025, 2026)))

    def test_editorial_assets_link_to_reviewed_bytes(self):
        assets = json.loads((self.base / "editorial-crests.json").read_text())
        self.assertTrue({"Remo", "Chapecoense"} <= assets.keys())
        for asset in assets.values():
            self.assertEqual(urlparse(asset["source_url"]).hostname,"commons.wikimedia.org")
            self.assertTrue(asset["path"].startswith("assets/identities/editorial-"))
            self.assertEqual(hashlib.sha256((ROOT/"web/public"/asset["path"]).read_bytes()).hexdigest(), asset["sha256"])

    def test_editorial_views_do_not_leak_to_ranking(self):
        data = build_public_data(current_year=2026)
        self.assertEqual(data["manifest.json"]["approved_results"],54)
        self.assertEqual(data["manifest.json"]["scope"]["last_year"],2025)
        self.assertFalse(data["ranking.json"]["publication_authorized"])
        self.assertEqual(data["ranking.json"]["ranking"],[])
