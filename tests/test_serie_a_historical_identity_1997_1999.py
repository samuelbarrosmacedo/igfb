import unittest

from igfb_agent.serie_a_historical_identity_1997_1999 import build_overlay, build_review
from igfb_agent.serie_a_participation_1997_1998 import build_review as review_97_98
from igfb_agent.serie_a_participation_1999 import build_review as review_99


class HistoricalIdentity19971999Test(unittest.TestCase):
    def test_summaries_and_disambiguation(self):
        report = build_review()
        self.assertEqual((len(report["rows"]), report["proposed_count"], len(report["coverage"])), (72, 14, 9))
        self.assertEqual(sum(r["club_id"] is not None for r in report["rows"]), 58)
        self.assertTrue(all(not r["approved"] and r["club_id"] is None for r in report["proposals"]))
        by_key = {(r["year"], r["source_label"]): r for r in report["proposals"]}
        self.assertNotEqual(by_key[1998, "América/MG"]["club_id_candidate"],
                            by_key[1998, "América/RN"]["club_id_candidate"])
        self.assertNotIn((1999, "América/MG"), by_key)
        self.assertNotIn((1999, "Botafogo/RJ"), by_key)
        self.assertEqual(by_key[1999, "Botafogo/SP"]["played_witness"], "Botafogo/SP   4-2 Portuguesa")
        self.assertTrue(all(r["source_city"] is None and r["source_uf"] is None
                            for r in report["proposals"] if r["year"] > 1997))

    def test_cannot_promote_or_edit_witness(self):
        reports = [review_97_98(1997), review_97_98(1998), review_99()]
        catalog = {r["club_id"] for rep in reports for r in rep["participants"] if r["club_id"]}
        pern = next(r for r in reports[0]["participants"] if r["match_name"] == "Paraná")
        pern["approved"] = True
        with self.assertRaisesRegex(ValueError, "aprovado"):
            build_overlay(reports, catalog)
        pern["approved"] = False
        pern["played_witness"]["source_fixture"] = "Parana 3-1 Sport"
        with self.assertRaisesRegex(ValueError, "testemunhos"):
            build_overlay(reports, catalog)
