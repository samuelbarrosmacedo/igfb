from copy import deepcopy
import json
import unittest
from pathlib import Path
from unittest.mock import patch

from igfb_agent.serie_a_historical_identity_bridge import build_bridge, verify_receipt, GROUPS
from igfb_agent.m07_documentary_summary import overlay_71, overlay_75, overlay_77, overlay_79, overlay_88, overlay_91, overlay_97, overlay_01
from igfb_agent.candidates import ROOT


class HistoricalIdentityBridgeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reports = [f() for f in (overlay_71, overlay_75, overlay_77, overlay_79,
                       overlay_88, overlay_91, overlay_97, overlay_01)]
        cls.clubs = json.loads((ROOT/"config/observatory.json").read_text())["clubs"]
        cls.inventory = json.loads((ROOT/"config/evidence_inventory.json").read_text())["evidence"]

    def make(self,reports=None,clubs=None,inventory=None):
        return build_bridge(self.reports if reports is None else reports,
                            self.clubs if clubs is None else clubs,
                            self.inventory if inventory is None else inventory,ROOT)

    def test_receipt_and_scope(self):
        actual=verify_receipt()
        self.assertEqual((actual["occurrences"],actual["original_proposals"],actual["corroborated_links"],
            actual["remaining_proposals"],actual["archive_members_checked"]),(1097,517,476,41,28))
        self.assertEqual(actual["approved_results"],0)
        self.assertFalse(actual["eligibility_decided"])
        self.assertFalse(actual["ranking_authorized"])
        self.assertEqual({x["catalog_id"] for x in actual["links"]},set(GROUPS))
        self.assertNotIn(1987,[x["year"] for x in actual["links"]])
        self.assertNotIn(2000,[x["year"] for x in actual["links"]])

    def test_homonym_rejected(self):
        reports=deepcopy(self.reports)
        row=next(r for r in reports[0]["rows"] if r.get("club_id_candidate")=="abc_rn")
        row["source_uf"]="SP"
        with self.assertRaisesRegex(ValueError,"Local histórico"):
            self.make(reports=reports)

    def test_duplicate_rejected(self):
        reports=deepcopy(self.reports)
        row=next(r for r in reports[0]["rows"] if r.get("club_id_candidate")=="abc_rn")
        reports[0]["rows"].append(deepcopy(row))
        with self.assertRaises(ValueError): self.make(reports=reports)

    def test_archive_mismatch(self):
        evidence=deepcopy(self.inventory)
        next(r for r in evidence if r["evidence_id"]=="rsssf-a-1972")["sha256"]="0"*64
        with self.assertRaisesRegex(ValueError,"Inventário"):
            self.make(inventory=evidence)

    def test_wrong_catalog_city(self):
        clubs=deepcopy(self.clubs)
        next(r for r in clubs if r["id"]=="botafogo_sp")["city"]="Rio de Janeiro"
        with self.assertRaisesRegex(ValueError,"Identidade de destino"):
            self.make(clubs=clubs)

    def test_missing_1999_witness(self):
        reports=deepcopy(self.reports)
        row=next(r for r in reports[6]["proposals"] if r.get("club_id_candidate")=="historical:botafogo_sp")
        row["played_witness"]="Botafogo 4-2 Portuguesa"
        with self.assertRaisesRegex(ValueError,"Testemunho específico de 1999"):
            self.make(reports=reports)

    def test_unapproved_preserved(self):
        before=deepcopy(self.reports)
        self.make()
        self.assertEqual(self.reports,before)
        reports=deepcopy(self.reports)
        reports[0]["approved_results"]=1
        with self.assertRaisesRegex(ValueError,"deixou de ser candidato"):
            self.make(reports=reports)

    def test_new_scope_requires_city_and_keeps_incomplete_rows_out(self):
        report = verify_receipt()
        keys = {(r["catalog_id"], r["year"]) for r in report["links"]}
        self.assertNotIn(("santa_cruz",1978),keys)
        self.assertNotIn(("paysandu",1995),keys)
        self.assertIn(("nautico",1991),keys)
        self.assertIn(("nautico",1989),keys)
        self.assertIn(("santa_cruz",1988),keys)
        self.assertIn(("paysandu",2002),keys)

    def test_new_homonym_rejected(self):
        reports=deepcopy(self.reports)
        row=next(r for r in reports[0]["rows"] if r.get("club_id_candidate")=="paysandu")
        row["source_location"]="Recife-PE"
        with self.assertRaisesRegex(ValueError,"Local histórico"):
            self.make(reports=reports)

    def test_late_schema_identity_witness(self):
        reports=deepcopy(self.reports)
        row=next(r for r in reports[4]["proposals"]
                 if r.get("proposed_identity_id")=="historical:nautico" and r["year"]==1989)
        row["source_city"]="Olinda"
        with self.assertRaisesRegex(ValueError,"Local histórico"):
            self.make(reports=reports)

    def test_late_played_witness_preserved(self):
        reports=deepcopy(self.reports)
        row=next(r for r in reports[7]["proposals"] if r.get("club_id_candidate")=="historical:paysandu")
        row["played_witness"]="São Paulo 4-2 Paysandu"
        with self.assertRaisesRegex(ValueError,"Testemunho específico de Paysandu"):
            self.make(reports=reports)

    def test_roster_only_not_imputed(self):
        actual=verify_receipt()
        row=next(r for r in actual["links"] if r["catalog_id"]=="nautico" and r["year"]==1991)
        self.assertIsNone(row["source_city"])
        self.assertIsNone(row["source_location"])
        self.assertEqual(row["source_uf"],"PE")
        reports=deepcopy(self.reports)
        row=next(r for r in reports[5]["proposals"] if r.get("club_id_candidate")=="historical:nautico" and r["year"]==1991)
        row["source_roster"]="Clube NÁUTICO Capibaribe (Olinda-PE)"
        with self.assertRaisesRegex(ValueError,"Elenco histórico literal"):
            self.make(reports=reports)

    def test_jurisdiction_conflicts_withheld(self):
        keys={(r["catalog_id"],r["year"]) for r in verify_receipt()["links"]}
        for key in (("remo",1976),("desportiva_es",1993),("america_rn",1998),("ponte_preta",1999)):
            self.assertNotIn(key,keys)
        self.assertIn(("remo",1993),keys)

    def test_ponte_preta_late_witness(self):
        reports=deepcopy(self.reports)
        row=next(r for r in reports[7]["proposals"] if r.get("club_id_candidate")=="historical:ponte_preta" and r["year"]==2001)
        row["played_witness"]="Flamengo 0-0 Ponte Preta"
        with self.assertRaisesRegex(ValueError,"Testemunho adicional"):
            self.make(reports=reports)

    def test_wrong_manaus_identity(self):
        reports=deepcopy(self.reports)
        row=next(r for r in reports[0]["rows"] if r.get("club_id_candidate")=="nacional_am")
        row["source_location"]="São Paulo-SP"
        with self.assertRaisesRegex(ValueError,"Local histórico"):
            self.make(reports=reports)

    def test_additional_groups_scoped(self):
        keys={(r["catalog_id"],r["year"]) for r in verify_receipt()["links"]}
        self.assertIn(("operario_campo_grande",1979),keys)
        self.assertIn(("operario_campo_grande",1978),keys)
        self.assertIn(("mixto",1976),keys)
        self.assertIn(("brasil_pelotas",1985),keys)
        self.assertIn(("parana",1997),keys)

    def test_parana_late_witness(self):
        reports=deepcopy(self.reports)
        row=next(r for r in reports[6]["proposals"] if r.get("club_id_candidate")=="historical:parana" and r["year"]==1997)
        row["played_witness"]="Parana 2-1 Sport"
        with self.assertRaisesRegex(ValueError,"Testemunho adicional"):
            self.make(reports=reports)

    def test_vila_nova_wrong_uf(self):
        reports=deepcopy(self.reports)
        row=next(r for r in reports[3]["proposals"] if r.get("proposed_identity_id",r.get("club_id_candidate"))=="historical:vila_nova_go" and r["year"]==1979)
        row["source_uf"]="MG"
        with self.assertRaisesRegex(ValueError,"Local histórico"):
            self.make(reports=reports)

    def test_different_candidate_id_requires_scoped_bridge(self):
        links={(r["catalog_id"],r["year"]):r for r in verify_receipt()["links"]}
        self.assertEqual(links[("treze_pb",1979)]["original_candidate"],"historical:treze")
        self.assertEqual(links[("central_pe",1986)]["original_candidate"],"historical:central_caruaru")
        self.assertIn(("gama_df",1979),links)
        self.assertNotIn(("parana",1995),links)
        self.assertIsNone(links[("uniao_sao_joao_araras",1994)]["source_city"])

    def test_uniao_sao_joao_roster_literal(self):
        reports=deepcopy(self.reports)
        row=next(r for r in reports[5]["proposals"] if r.get("club_id_candidate")=="historical:uniao_sao_joao" and r["year"]==1994)
        row["source_roster"]="UNIÃO SÃO JOÃO Esporte Clube (São Paulo-SP)"
        with self.assertRaisesRegex(ValueError,"Elenco histórico literal"):
            self.make(reports=reports)

    def test_uniao_sao_joao_late_witness(self):
        reports=deepcopy(self.reports)
        row=next(r for r in reports[6]["proposals"] if r.get("club_id_candidate")=="historical:uniao_sao_joao" and r["year"]==1997)
        row["played_witness"]="Atletico/PR 2-0 Uniao Sao Joao"
        with self.assertRaisesRegex(ValueError,"Testemunho adicional"):
            self.make(reports=reports)

    def test_six_city_records_and_primary_sources(self):
        catalog = json.loads((ROOT/"config/observatory.json").read_text())
        sources = {s["id"]:s for s in catalog["sources"]}
        receipt = json.loads((ROOT/"docs/evidence/club-city-six-source-observations-20270102.json").read_text())
        self.assertEqual({x["club_id"] for x in receipt}, {"america_mg","goias","avai","chapecoense","atletico_go","criciuma"})
        self.assertEqual(len(receipt),6)
        for x in receipt:
            club = next(c for c in catalog["clubs"] if c["id"]==x["club_id"])
            self.assertEqual((club["city"],club["state"]),(x["city"],x["state"]))
            self.assertIn(x["source"]["id"],club["identity_source_ids"])
            self.assertEqual(sources[x["source"]["id"]],x["source"])
            self.assertRegex(x["observed_sha256"],r"^[a-f0-9]{64}$")
            self.assertFalse(x["archived_bytes"])
        keys={(r["catalog_id"],r["year"]) for r in verify_receipt()["links"]}
        for key in (("goias",1974),("goias",1995),("goias",1998),("criciuma",1986),("criciuma",1994),("criciuma",1995),("criciuma",1996),("america_mg",1998)):
            self.assertNotIn(key,keys)
        for key in (("goias",1996),("criciuma",1997),("america_mg",2001),("avai",1974),("chapecoense",1978),("atletico_go",1979)):
            self.assertIn(key,keys)

    def test_goias_roster_mismatch(self):
        reports=deepcopy(self.reports)
        row=next(r for r in reports[5]["proposals"] if r.get("club_id_candidate")=="historical:goias" and r["year"]==1996)
        row["source_roster"]="Goiás EC (Anápolis-GO)"
        with self.assertRaisesRegex(ValueError,"Elenco histórico literal"):
            self.make(reports=reports)

    def test_location_exceptions_preserve_source_and_limit_scope(self):
        r={(x["catalog_id"],x["year"]):x for x in verify_receipt()["links"]}
        self.assertEqual(r[("america_gb",1971)]["source_uf"],"GB")
        self.assertEqual(r[("operario_campo_grande",1978)]["source_uf"],"MT")
        self.assertEqual(r[("americano_campos",1975)]["source_location"],"Campos-RJ")
        self.assertEqual(r[("gama_df",2002)]["source_city"],"Brasília")
        self.assertNotIn(("gama_df",1999),r)
        self.assertNotIn(("remo",1976),r)
        self.assertNotIn(("desportiva_es",1993),r)

    def test_geographic_exception_does_not_accept_normalized_uf(self):
        reports=deepcopy(self.reports)
        row=next(x for x in reports[0]["rows"] if x.get("club_id_candidate")=="america_gb" and x["year"]==1971)
        row["source_uf"]="RJ"
        with self.assertRaisesRegex(ValueError,"Exceção geográfica histórica"):
            self.make(reports=reports)

    def test_gama_witness_and_roster(self):
        reports=deepcopy(self.reports)
        row=next(x for x in reports[7]["proposals"] if x.get("club_id_candidate")=="historical:gama" and x["year"]==2002)
        row["source_roster"]="SE Gama (Goiânia-GO)"
        with self.assertRaisesRegex(ValueError,"Exceção geográfica histórica"):
            self.make(reports=reports)

    def test_venue_context_does_not_change_club_city(self):
        r=verify_receipt()
        links=[v for v in r["links"] if v["catalog_id"]=="rio_branco_es"]
        self.assertEqual({v["year"] for v in links},{1976,1978,1979,1983,1984,1986})
        self.assertTrue(all(v["source_location"]=="Cariacica-ES" or
                            v["source_city"]=="Cariacica" for v in links))
        reports=deepcopy(self.reports)
        row=next(x for x in reports[1]["rows"] if x.get("club_id_candidate")=="rio_branco_es")
        row["source_location"]="Vitória-ES"
        with self.assertRaisesRegex(ValueError,"Exceção geográfica"):
            self.make(reports=reports)

    def test_anapolina_occurrence_links_are_association_only(self):
        links=[v for v in verify_receipt()["links"] if v["catalog_id"]=="anapolina_go_historico"]
        self.assertEqual({v["year"] for v in links},{1978,1979,1982,1984})
        self.assertTrue(all("https://fgf.esp.br/pt/clubes/view.php?q=226" in v["identity_anchors"] for v in links))

    def test_four_new_historical_cards_and_distinct_identities(self):
        from igfb_agent.public_export import build_public_data
        from igfb_agent.serie_a_historical_identity_bridge import NEW_CARD_ANCHORS
        public=build_public_data(current_year=2027)
        cards={c["id"]:c for c in public["clubs.json"]["clubs"]}
        catalog=json.loads((ROOT/"config/observatory.json").read_text())
        sources={x["id"]:x["url"] for x in catalog["sources"]}
        identities={x["id"]:x for x in catalog["clubs"]}
        links=verify_receipt()["links"]
        groups={"rio_negro_am":{1973,1974,1975,1976,1979,1983},
                "colorado_curitiba":{1978,1979,1980,1981,1983},
                "uberlandia":{1978,1979,1984,1985},
                "fast_am":{1977,1978,1979}}
        for cid,years in groups.items():
            self.assertIsNone(cards[cid]["score"])
            self.assertIsNone(cards[cid]["crest"])
            self.assertIn(NEW_CARD_ANCHORS[cid],{sources[s] for s in identities[cid]["identity_source_ids"]})
            selected=[r for r in links if r["catalog_id"]==cid]
            self.assertEqual({r["year"] for r in selected},years)
            self.assertTrue(all(not r["approved_result"] and NEW_CARD_ANCHORS[cid] in r["identity_anchors"] for r in selected))
        self.assertNotEqual(cards["fast_am"]["id"],cards["nacional_am"]["id"])
        self.assertNotEqual(cards["colorado_curitiba"]["id"],cards["parana"]["id"])
        self.assertEqual(public["manifest.json"]["approved_results"],54)
        self.assertFalse(public["ranking.json"]["publication_authorized"])
        self.assertEqual(public["ranking.json"]["ranking"],[])

    def test_new_card_does_not_accept_other_manaus_identity(self):
        reports=deepcopy(self.reports)
        row=next(r for r in reports[0]["rows"] if r.get("club_id_candidate")=="rio_negro_am")
        row["source_table_name"]="Nacional"
        with self.assertRaisesRegex(ValueError,"Nome histórico"):
            self.make(reports=reports)

    def test_six_additional_cards_scope(self):
        from igfb_agent.public_export import build_public_data
        from igfb_agent.serie_a_historical_identity_bridge import NEW_CARD_ANCHORS
        public=build_public_data(current_year=2027)
        cards={r["id"]:r for r in public["clubs.json"]["clubs"]}
        groups={"brasilia_ec":{1978,1979,1981,1983,1985},"uberaba":{1978,1979,1981,1983},
                "fluminense_feira":{1976,1977,1979},"goytacaz":{1977,1978,1979},
                "comercial_ribeirao_preto":{1978,1979},"comercial_campo_grande":{1975,1978,1979,1983,1986}}
        links=verify_receipt()["links"]
        for cid,years in groups.items():
            selected=[r for r in links if r["catalog_id"]==cid]
            self.assertEqual({r["year"] for r in selected},years)
            self.assertTrue(all(not r["approved_result"] and NEW_CARD_ANCHORS[cid] in r["identity_anchors"] for r in selected))
            self.assertIsNone(cards[cid]["score"])
            self.assertIsNone(cards[cid]["crest"])
        self.assertNotEqual(cards["comercial_campo_grande"]["id"],cards["comercial_ribeirao_preto"]["id"])
        self.assertNotEqual(cards["goytacaz"]["id"],cards["americano_campos"]["id"])
        self.assertNotEqual(cards["brasilia_ec"]["id"],cards["gama_df"]["id"])
        self.assertEqual(public["manifest.json"]["approved_results"],54)
        self.assertFalse(public["ranking.json"]["publication_authorized"])

    def test_comercial_historical_jurisdictions_and_unresolved(self):
        r={(v["catalog_id"],v["year"]):v for v in verify_receipt()["links"]}
        self.assertEqual(r[("comercial_campo_grande",1975)]["source_uf"],"MT")
        self.assertEqual(r[("comercial_campo_grande",1978)]["source_uf"],"MT")
        self.assertNotIn(("comercial_campo_grande",1973),r)
        for key in (("brasilia_ec",1977),("brasilia_ec",1984),("uberaba",1976),("uberaba",1977)):
            self.assertNotIn(key,r)
        reports=deepcopy(self.reports)
        row=next(r for r in reports[1]["rows"] if r["year"]==1975 and r.get("club_id_candidate")=="comercial_campo_grande")
        row["source_uf"]="MS"
        with self.assertRaisesRegex(ValueError,"Exceção geográfica"):
            self.make(reports=reports)

    def test_seven_historical_cards_identity_only(self):
        from igfb_agent.public_export import build_public_data
        from igfb_agent.serie_a_historical_identity_bridge import NEW_CARD_ANCHORS
        public=build_public_data(current_year=2027)
        cards={r["id"]:r for r in public["clubs.json"]["clubs"]}
        groups={"tiradentes_pi":{1973,1974,1975,1979,1983},"flamengo_pi":{1976,1977,1978,1980,1985},
                "ceub":{1973,1974,1975},"villa_nova_mg":{1978,1979,1985},
                "dom_bosco":{1977,1978,1979},"sao_paulo_rio_grande":{1979,1980,1982},
                "pinheiros_curitiba":{1981,1985}}
        links=verify_receipt()["links"]
        for cid,years in groups.items():
            selected=[r for r in links if r["catalog_id"]==cid]
            self.assertEqual({r["year"] for r in selected},years)
            self.assertTrue(all(not r["approved_result"] and NEW_CARD_ANCHORS[cid] in r["identity_anchors"] for r in selected))
            self.assertIsNone(cards[cid]["score"])
            self.assertIsNone(cards[cid]["crest"])
        for a,b in (("tiradentes_pi","tiradentes_df"),("flamengo_pi","flamengo"),("sao_paulo_rio_grande","sao_paulo"),
                    ("pinheiros_curitiba","parana"),("pinheiros_curitiba","colorado_curitiba"),("ceub","brasilia_ec")):
            self.assertNotEqual(cards[a]["id"],cards[b]["id"])
        self.assertEqual(public["manifest.json"]["approved_results"],54)
        self.assertFalse(public["ranking.json"]["publication_authorized"])

    def test_eleven_new_historical_cards(self):
        from igfb_agent.public_export import build_public_data
        from igfb_agent.serie_a_historical_identity_bridge import NEW_CARD_ANCHORS
        groups = {'gremio_maringa': {1978, 1979, 1982}, 'novo_hamburgo': {1979}, 'caldense': {1979}, 'itumbiara': {1979}, 'goiania': {1979}, 'francana': {1979}, 'xv_jau': {1979, 1982}, 'internacional_santa_maria': {1982}, 'galicia': {1981, 1983}, 'leonico': {1985, 1979}, 'potiguar_mossoro': {1979}}
        links = verify_receipt()["links"]
        public = build_public_data(current_year=2027)
        cards = {r["id"]:r for r in public["clubs.json"]["clubs"]}
        for cid, years in groups.items():
            selected = [r for r in links if r["catalog_id"] == cid]
            self.assertEqual({r["year"] for r in selected}, years)
            self.assertTrue(all(not r["approved_result"] and NEW_CARD_ANCHORS[cid] in r["identity_anchors"] for r in selected))
            self.assertIsNone(cards[cid]["score"])
            self.assertIsNone(cards[cid]["crest"])
        for a,b in (("goiania","goias"),("gremio_maringa","gremio"),("internacional_santa_maria","internacional"),("xv_jau","xv_piracicaba"),("galicia","leonico")):
            self.assertNotEqual(cards[a]["id"],cards[b]["id"])
        self.assertEqual(public["manifest.json"]["approved_results"],54)
        self.assertFalse(public["ranking.json"]["publication_authorized"])

    def test_nine_historical_cards(self):
        from igfb_agent.public_export import build_public_data
        from igfb_agent.serie_a_historical_identity_bridge import NEW_CARD_ANCHORS
        groups = {'olaria': {1973, 1974}, 'campo_grande_rj': {1979, 1983}, 'operario_varzea_grande': {1984, 1986, 1979}, 'noroeste_bauru': {1978}, 'auto_esporte_pi': {1984}, 'guara_df': {1979}, 'taguatinga_df': {1982}, 'itabuna_ec': {1978, 1979}, 'corumbaense_historico': {1985}}
        links = verify_receipt()["links"]
        public = build_public_data(current_year=2027)
        cards = {r["id"]:r for r in public["clubs.json"]["clubs"]}
        for cid, years in groups.items():
            selected = [r for r in links if r["catalog_id"] == cid]
            self.assertEqual({r["year"] for r in selected}, years)
            self.assertTrue(all(not r["approved_result"] and NEW_CARD_ANCHORS[cid] in r["identity_anchors"] for r in selected))
            self.assertIsNone(cards[cid]["score"])
            self.assertIsNone(cards[cid]["crest"])
        for a,b in (("campo_grande_rj","comercial_campo_grande"),("operario_varzea_grande","operario_campo_grande"),("guara_df","taguatinga_df")):
            self.assertNotEqual(cards[a]["id"],cards[b]["id"])
        indexed = {(r["year"],r["catalog_id"]):r for r in links}
        self.assertEqual(indexed[(1973,"olaria")]["source_uf"],"GB")
        self.assertEqual(indexed[(1974,"olaria")]["source_uf"],"GB")
        self.assertEqual(indexed[(1982,"taguatinga_df")]["source_city"],"Brasília")
        self.assertEqual(public["manifest.json"]["approved_results"],54)
        self.assertFalse(public["ranking.json"]["publication_authorized"])
