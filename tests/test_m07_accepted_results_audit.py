from dataclasses import replace
import unittest

from igfb_agent.m07_accepted_results_audit import audit_batch, build_audit
from igfb_agent.scoring import Result


class M07AcceptedResultsAuditTests(unittest.TestCase):
    def test_versioned_loaders_are_disjoint_and_publication_stays_closed(self):
        self.assertEqual(build_audit(), {
            "published_approved": 54,
            "internal_approved": 292,
            "unique_canonical_rows": 346,
            "unique_edition_ids": 186,
            "internal_by_competition": {"brasileirao": 100, "conmebol_mercosul": 14, "copa_do_brasil": 74, "libertadores": 41, "recopa": 25,
                                        "world_classic": 4, "world_fifa_annual": 4, "sul_americana": 14, "supercopa": 16},
            "recovered_historical_cup_rows": 12,
            "recovered_historical_cup_editions": 6,
            "world_documentary_rows_replayed": 8,
            "sul_americana_documentary_rows_replayed": 14,
            "recopa_documentary_rows_replayed": 25,
            "supercopa_documentary_rows_replayed": 16,
            "conmebol_mercosul_documentary_rows_replayed": 14,
            "serie_a_modern_placement_rows_replayed": 46,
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
