from dataclasses import replace
import unittest

from igfb_agent.m07_accepted_results_audit import audit_batch, build_audit
from igfb_agent.scoring import Result


class M07AcceptedResultsAuditTests(unittest.TestCase):
    def test_versioned_loaders_are_disjoint_and_publication_stays_closed(self):
        self.assertEqual(build_audit(), {
            "published_approved": 54,
            "internal_approved": 724,
            "unique_canonical_rows": 778,
            "unique_edition_ids": 280,
            "internal_by_competition": {"brasileirao": 104, "conmebol_mercosul": 14, "copa_do_brasil": 148, "libertadores": 69, "recopa": 25, "relegation_a_b": 126, "relegation_b_c": 131, "relegation_c_d": 69,
                                        "world_classic": 4, "world_fifa_annual": 4, "sul_americana": 14, "supercopa": 16},
            "recovered_historical_cup_rows": 12,
            "recovered_historical_cup_editions": 6,
            "copa_do_brasil_semifinal_rows_replayed": 74,
            "libertadores_group_semifinal_rows_replayed": 9,
            "libertadores_knockout_semifinal_rows_replayed": 19,
            "world_documentary_rows_replayed": 8,
            "sul_americana_documentary_rows_replayed": 14,
            "recopa_documentary_rows_replayed": 25,
            "supercopa_documentary_rows_replayed": 16,
            "conmebol_mercosul_documentary_rows_replayed": 14,
            "serie_a_modern_placement_rows_replayed": 46,
            "serie_a_1989_placement_rows_replayed": 2,
            "serie_a_1998_placement_rows_replayed": 2,
            "recent_a_b_descent_rows_replayed": 28,
            "a_b_2018_descent_rows_replayed": 4,
            "a_b_2014_2017_descent_rows_replayed": 16,
            "a_b_2010_2012_descent_rows_replayed": 12,
            "a_b_2008_2009_descent_rows_replayed": 8,
            "a_b_2003_2006_descent_rows_replayed": 14,
            "a_b_2007_descent_rows_replayed": 4,
            "a_b_1998_descent_rows_replayed": 4,
            "a_b_1997_descent_rows_replayed": 4,
            "a_b_2001_2002_descent_rows_replayed": 8,
            "a_b_1994_1995_descent_rows_replayed": 4,
            "a_b_1990_1991_descent_rows_replayed": 4,
            "a_b_1993_descent_rows_replayed": 8,
            "a_b_1989_descent_rows_replayed": 4,
            "a_b_1988_descent_rows_replayed": 4,
            "b_c_2025_descent_rows_replayed": 4,
            "b_c_2024_descent_rows_replayed": 4,
            "b_c_2022_2023_descent_rows_replayed": 8,
            "b_c_2019_2021_descent_rows_replayed": 12,
            "b_c_2018_descent_rows_replayed": 4,
            "c_d_2025_descent_rows_replayed": 4,
            "c_d_2024_descent_rows_replayed": 4,
            "c_d_2022_2023_descent_rows_replayed": 8,
            "c_d_2019_2021_descent_rows_replayed": 12,
            "c_d_2018_descent_rows_replayed": 4,
            "b_c_2015_descent_rows_replayed": 4,
            "c_d_2015_descent_rows_replayed": 4,
            "b_c_2016_2017_descent_rows_replayed": 8,
            "c_d_2016_2017_descent_rows_replayed": 8,
            "b_c_2013_2014_descent_rows_replayed": 8,
            "c_d_2014_descent_rows_replayed": 4,
            "c_d_2013_descent_rows_replayed": 5,
            "b_c_1989_named_descent_rows_replayed": 11,
            "b_c_1994_descent_rows_replayed": 2,
            "b_c_1995_descent_rows_replayed": 1,
            "b_c_1997_descent_rows_replayed": 5,
            "b_c_1998_descent_rows_replayed": 6,
            "b_c_2001_descent_rows_replayed": 6,
            "b_c_2002_descent_rows_replayed": 6,
            "b_c_2003_descent_rows_replayed": 2,
            "b_c_2004_descent_rows_replayed": 6,
            "b_c_2005_descent_rows_replayed": 6,
            "b_c_2006_descent_rows_replayed": 4,
            "b_c_2007_descent_rows_replayed": 4,
            "b_c_2008_descent_rows_replayed": 4,
            "b_c_2009_descent_rows_replayed": 4,
            "b_c_2010_descent_rows_replayed": 4,
            "b_c_2011_descent_rows_replayed": 4,
            "b_c_2012_descent_rows_replayed": 4,
            "c_d_2009_descent_rows_replayed": 4,
            "c_d_2010_descent_rows_replayed": 4,
            "c_d_2011_descent_rows_replayed": 4,
            "c_d_2012_descent_rows_replayed": 4,
            "new_public_approvals": 0,
            "ranking_authorized": False,
        })

    def test_rejects_duplicate_conflicting_and_unaccepted_entries(self):
        title = Result("a", 2000, "brasileirao", "champion", "ev-a", True, "brasileirao:2000")
        runner = Result("b", 2000, "brasileirao", "runner_up", "ev-b", True, "brasileirao:2000")
        with self.assertRaisesRegex(ValueError, "repetido"):
            audit_batch([title], [runner, replace(runner, evidence_id="outra")], {"a", "b"})
        with self.assertRaisesRegex(ValueError, "mesma colocação"):
            audit_batch([title], [runner, replace(runner, club="c")], {"a", "b", "c"})
        with self.assertRaisesRegex(ValueError, "colocações incompatíveis"):
            audit_batch([title], [replace(runner, club="a")], {"a", "b"})
        with self.assertRaisesRegex(ValueError, "fora do aceite"):
            audit_batch([title], [replace(runner, approved=False)], {"a", "b"})

    def test_keeps_the_internal_batch_out_of_the_public_scope(self):
        title = Result("a", 2021, "copa_do_brasil", "champion", "ev-a", True, "copa_do_brasil:2021")
        with self.assertRaisesRegex(ValueError, "Escopo público"):
            audit_batch([title], [], {"a"})
        vice = Result("b", 2021, "brasileirao", "runner_up", "ev-b", True, "brasileirao:2021")
        with self.assertRaisesRegex(ValueError, "sem campeão"):
            audit_batch([], [vice], {"b"})
        reserved = replace(vice, year=1987, edition_id="brasileirao:1987")
        with self.assertRaisesRegex(ValueError, "fora do aceite"):
            audit_batch([], [reserved], {"b"})

    def test_two_continental_editions_in_one_year_remain_distinct(self):
        left = Result("a", 1998, "conmebol_mercosul", "champion", "ev-a", True, "copa_conmebol:1998")
        right = Result("b", 1998, "conmebol_mercosul", "champion", "ev-b", True, "copa_mercosul:1998")
        self.assertEqual(audit_batch([], [left, right], {"a", "b"})["unique_edition_ids"], 2)
        with self.assertRaisesRegex(ValueError, "fora do aceite"):
            audit_batch([], [replace(right, edition_id="conmebol_mercosul:1998")], {"a", "b"})
        with self.assertRaisesRegex(ValueError, "fora do aceite"):
            audit_batch([], [replace(right, year=1997, edition_id="copa_mercosul:1997")], {"a", "b"})

    def test_modern_placements_cannot_be_partial_or_old(self):
        first = Result("a", 2021, "brasileirao", "champion", "ev", True, "brasileirao:2021")
        vice = replace(first, club="b", outcome="runner_up")
        third = replace(first, club="c", outcome="third")
        fourth = replace(first, club="d", outcome="fourth")
        catalogue = {"a", "b", "c", "d"}
        self.assertEqual(audit_batch([first], [vice, third, fourth], catalogue)["internal_approved"], 3)
        with self.assertRaisesRegex(ValueError, "par completo"):
            audit_batch([first], [vice, third], catalogue)
        with self.assertRaisesRegex(ValueError, "fora do aceite"):
            audit_batch([first], [replace(third, year=2002, edition_id="brasileirao:2002")], catalogue)

    def test_recent_a_b_batch_needs_four_clubs_and_no_top4_conflict(self):
        title = Result("champion", 2025, "brasileirao", "champion", "ev", True, "brasileirao:2025")
        downs = [Result(c, 2025, "relegation_a_b", "relegated", "ev", True, "relegation_a_b:2025")
                 for c in ("a", "b", "c", "d")]
        known = {"champion", "a", "b", "c", "d"}
        self.assertEqual(audit_batch([title], downs, known)["internal_approved"], 4)
        with self.assertRaisesRegex(ValueError, "quatro clubes"):
            audit_batch([title], downs[:3], known)
        with self.assertRaisesRegex(ValueError, "repetido"):
            audit_batch([title], downs[:3] + [downs[0]], known)
        with self.assertRaisesRegex(ValueError, "primeiros e cair"):
            audit_batch([title], downs[:3] + [replace(downs[3], club="champion")], known)

    def test_c_d_needs_four_and_cannot_overlap_a_b(self):
        top = Result("a", 2025, "brasileirao", "champion", "ev", True, "brasileirao:2025")
        ab = [Result(c, 2025, "relegation_a_b", "relegated", "ev", True, "relegation_a_b:2025") for c in "bcde"]
        cd = [Result(c, 2025, "relegation_c_d", "relegated", "ev", True, "relegation_c_d:2025") for c in "fghi"]
        catalogue = set("abcdefghi")
        self.assertEqual(audit_batch([top], ab+cd, catalogue)["internal_approved"], 8)
        with self.assertRaisesRegex(ValueError, "C→D exige quatro"):
            audit_batch([top], ab+cd[:3], catalogue)
        with self.assertRaisesRegex(ValueError, "dois descensos"):
            audit_batch([top], ab+cd[:3]+[replace(cd[3], club="b")], catalogue)

    def test_b_c_needs_four_and_cannot_overlap_c_d(self):
        bc = [Result(c, 2025, "relegation_b_c", "relegated", "ev", True, "relegation_b_c:2025") for c in "abcd"]
        cd = [replace(row, club=club, competition="relegation_c_d", edition_id="relegation_c_d:2025")
              for row, club in zip(bc, "efgh", strict=True)]
        self.assertEqual(audit_batch([], bc+cd, set("abcdefgh"))["internal_approved"], 8)
        with self.assertRaisesRegex(ValueError, "B→C exige quatro"):
            audit_batch([], bc[:3]+cd, set("abcdefgh"))
        with self.assertRaisesRegex(ValueError, "dois descensos"):
            audit_batch([], bc+cd[:3]+[replace(cd[3], club="a")], set("abcdefgh"))

    def test_a_b_2013_cannot_be_promoted_by_year_range(self):
        out = Result("club", 2013, "relegation_a_b", "relegated", "ev", True, "relegation_a_b:2013")
        with self.assertRaisesRegex(ValueError, "fora do aceite"):
            audit_batch([], [out], {"club"})

    def test_a_b_2007_does_not_follow_from_newer_editions(self):
        out = Result("club", 2007, "relegation_a_b", "relegated", "ev", True, "relegation_a_b:2007")
        with self.assertRaisesRegex(ValueError, "fora do aceite"):
            audit_batch([], [out], {"club"})

    def test_2003_requires_two_teams_not_four(self):
        title = Result("a", 2003, "brasileirao", "champion", "ev", True, "brasileirao:2003")
        drops = [Result(c, 2003, "relegation_a_b", "relegated", "ev", True, "relegation_a_b:2003")
                 for c in "bcde"]
        self.assertEqual(audit_batch([title], drops[:2], set("abcde"))["internal_approved"], 2)
        with self.assertRaisesRegex(ValueError, "dois clubes"):
            audit_batch([title], drops, set("abcde"))
