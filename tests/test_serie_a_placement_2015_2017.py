from unittest import TestCase

from igfb_agent.serie_a_placement_2015_2017 import (
    EVIDENCE, RSSSF_2016_ATLETICO_PLAYED, _check_facts, build_placement_review,
)


class Placement2015To2017Test(TestCase):
    def test_positions_and_provenance(self):
        report = build_placement_review()
        self.assertEqual(report["positions_documented"], 6)
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)
        self.assertEqual([(r["year"], r["third_club_id"], r["fourth_club_id"]) for r in report["editions"]],
                         [(2015, "gremio", "sao_paulo"), (2016, "flamengo", "atletico_mg"),
                          (2017, "santos", "gremio")])
        self.assertEqual([r["source_label"] for r in report["editions"]],
                         ["Federação Goiana de Futebol", "Federação Goiana de Futebol", "UOL"])

    def test_administrative_row_is_a_narrow_exception(self):
        row = build_placement_review()["editions"][1]["administrative_difference"]
        self.assertEqual([row[k]["played"] for k in row], [37, 38])
        self.assertEqual([row[k]["goals_against"] for k in row], [50, 53])
        self.assertEqual([row[k]["points"] for k in row], [62, 62])
        corroborated = EVIDENCE[2016][2][1][2]
        with self.assertRaisesRegex(ValueError, "Divergência"):
            _check_facts(2016, "atletico_mg", RSSSF_2016_ATLETICO_PLAYED, (*corroborated[:-1], 52))
        with self.assertRaisesRegex(ValueError, "corroboração"):
            _check_facts(2017, "atletico_mg", RSSSF_2016_ATLETICO_PLAYED, corroborated)
