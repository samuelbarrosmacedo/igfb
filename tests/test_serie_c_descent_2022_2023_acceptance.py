import json
import unittest

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_c_descent_2022_2023_acceptance import (
    RECEIPT, ROOT, load_accepted_c_d_2022_2023, replay,
)

class SerieC2022And2023AcceptanceTests(unittest.TestCase):
    def test_eight_internal_decisions_are_event_specific(self):
        rows=load_accepted_c_d_2022_2023()
        self.assertEqual([(r.year,r.club) for r in rows],[
            (2022,"atletico_cearense"),(2022,"brasil_pelotas"),(2022,"ferroviario_ce"),(2022,"campinense_pb"),
            (2023,"manaus"),(2023,"america_rn"),(2023,"altos"),(2023,"pouso_alegre"),
        ])
        self.assertTrue(all(r.approved and r.edition_id==f"relegation_c_d:{r.year}" for r in rows))

    def test_cross_division_phase_and_identity_cannot_be_reinterpreted(self):
        for yi,key,value in [(0,"phase","final"),(0,"archive_sha256","a"*64),(1,"source_table","https://example.com")]:
            with self.subTest(year_index=yi,key=key):
                d=json.loads((ROOT/RECEIPT).read_text());d["seasons"][yi][key]=value
                with self.assertRaises(ValueError): replay(d)
        d=json.loads((ROOT/RECEIPT).read_text())
        d["seasons"][1]["america_rn_scope"]["legal_equivalence"]=True
        with self.assertRaises(ValueError): replay(d)

    def test_editorial_cards_add_no_points_or_crests(self):
        snapshot=build_public_data(current_year=2026)
        cards={r["id"]:r for r in snapshot["clubs.json"]["clubs"]}
        for cid,uf,city in [
            ("atletico_cearense","CE","Fortaleza"),("campinense_pb","PB","Campina Grande"),
            ("manaus","AM","Manaus"),("altos","PI","Altos"),("pouso_alegre","MG","Pouso Alegre"),
        ]:
            with self.subTest(club=cid):
                self.assertEqual((cards[cid]["state"],cards[cid]["city"]),(uf,city))
                self.assertTrue(all(cards[cid][k] is None for k in ("crest","score","relegations")))
        self.assertEqual(len(cards),156)
        self.assertEqual(snapshot["manifest.json"]["approved_results"],54)
        self.assertFalse(snapshot["ranking.json"]["publication_authorized"])
        self.assertEqual(snapshot["ranking.json"]["ranking"],[])
