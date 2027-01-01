import copy
import unittest
from dataclasses import replace

from igfb_agent.libertadores_semifinal_groups import build_semifinal_group_review
from igfb_agent.libertadores_semifinal_groups_acceptance import (
    EXPECTED, load_accepted_libertadores_group_eliminations, recognized_group_elimination, reconcile
)


class LibertadoresSemifinalGroupsAcceptanceTest(unittest.TestCase):
    def test_exact_nine_brazilian_eliminations(self):
        rows = load_accepted_libertadores_group_eliminations()
        self.assertEqual({r.year: r.club for r in rows}, {y: x[0] for y, x in EXPECTED.items()})
        self.assertTrue(all(recognized_group_elimination(r) for r in rows))
        self.assertEqual(len(rows), 9)

    def test_no_wrong_club_or_evidence(self):
        row = load_accepted_libertadores_group_eliminations()[0]
        self.assertFalse(recognized_group_elimination(replace(row, club="flamengo")))
        self.assertFalse(recognized_group_elimination(replace(row, evidence_id="other")))

    def test_missing_archive_scope_and_changed_standings_fail(self):
        report = build_semifinal_group_review()
        ids = {x[0] for x in EXPECTED.values()}
        for key, value in (("groups_documented", 33), ("matches_documented", 202), ("ranking_authorized", True)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                reconcile({**report, key: value}, ids)
        changed = copy.deepcopy(report)
        changed["editions"][0]["groups"][0]["standings"][1]["gf"] += 1
        with self.assertRaises(ValueError):
            reconcile(changed, ids)

    def test_missing_catalogue_and_wrong_qualifier_fail(self):
        report = build_semifinal_group_review()
        ids = {x[0] for x in EXPECTED.values()}
        with self.assertRaises(ValueError):
            reconcile(report, ids - {"palmeiras"})
        changed = copy.deepcopy(report)
        changed["editions"][0]["groups"][0]["qualifier"] = {"country": "BR", "club_id": "palmeiras"}
        with self.assertRaises(ValueError):
            reconcile(changed, ids)
