import json
import unittest

from igfb_agent.lower_division_descent_pilot import build_pilot
from igfb_agent.public_export import build_public_data
from igfb_agent.serie_c_descent_2019_2021_acceptance import (
    ROOT, RECEIPT, archive_id, load_accepted_c_d_2019_2021, reconcile,
)

class SerieC2019To2021AcceptanceTests(unittest.TestCase):
    def test_exact_descents_not_destinations(self):
        got=load_accepted_c_d_2019_2021()
        self.assertEqual([(r.year,r.club) for r in got],[
            (2019,"abc_rn"),(2019,"globo_rn"),(2019,"luverdense"),(2019,"atletico_acreano"),
            (2020,"treze_pb"),(2020,"imperatriz_ma"),(2020,"sao_bento_sorocaba"),(2020,"boa_esporte"),
            (2021,"jacuipense"),(2021,"santa_cruz"),(2021,"parana"),(2021,"oeste_sp"),
        ])
        self.assertTrue(all(r.approved and r.outcome=="relegated" for r in got))

    def test_wrong_group_and_wrong_presence_are_rejected(self):
        cat={x["id"]:x["state"] for x in json.loads((ROOT/"config/observatory.json").read_text())["clubs"]}
        for y,i,change in [(2019,2,{"destination_games":14}),(2020,0,{"position":19}),(2021,0,{"group":"B"})]:
            with self.subTest(y=y,change=change):
                s=json.loads((ROOT/RECEIPT).read_text())["seasons"][y-2019]
                s["rows"][i].update(change)
                with self.assertRaisesRegex(ValueError,"Identidade ou presença"):
                    reconcile(s,(ROOT/"docs/evidence"/f"{archive_id(y)}.bin").read_bytes(),
                              [x for x in build_pilot(y) if x["origin"]=="C"],cat)

    def test_imperatriz_is_not_moto_club(self):
        p=next(r for r in build_pilot(2020) if r["club"]=="Imperatriz")
        self.assertIn("/1452/20372?",p["presence"])
        self.assertNotIn("20029",p["presence"])

    def test_seven_new_cards_with_no_rank(self):
        snap=build_public_data(current_year=2026)
        cards={c["id"]:c for c in snap["clubs.json"]["clubs"]}
        for cid,uf,city in [
            ("globo_rn","RN","Ceará-Mirim"),("luverdense","MT","Lucas do Rio Verde"),
            ("atletico_acreano","AC","Rio Branco"),("treze_pb","PB","Campina Grande"),
            ("imperatriz_ma","MA","Imperatriz"),("boa_esporte","MG","Ituiutaba"),
            ("jacuipense","BA","Riachão do Jacuípe"),
        ]:
            with self.subTest(cid=cid):
                c=cards[cid]
                self.assertEqual((c["state"],c["city"],c["crest"],c["score"],c["relegations"]),(uf,city,None,None,None))
        self.assertEqual(len(cards),172)
        self.assertEqual(snap["manifest.json"]["approved_results"],54)
        self.assertFalse(snap["ranking.json"]["publication_authorized"])
        self.assertEqual(snap["ranking.json"]["ranking"],[])
