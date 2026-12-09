import unittest

from igfb_agent.copa_do_brasil_historical_identity_overlay import (
    BRASILIENSE_DATED_FINAL, PAULISTA_ID, REUSE, build_overlay, build_review, resolve_identities,
)
from igfb_agent.serie_a_identity_review import PROPOSED_CATALOG_CLUBS


class CopaIdentityTests(unittest.TestCase):
    def test_resolves_six_without_adding_results_or_catalog(self):
        overlay = build_overlay()
        rows = overlay["resolved_identities"]
        self.assertEqual({r["resolved_identity_id"] for r in rows}, {*REUSE.values(), PAULISTA_ID})
        self.assertTrue(all(r["catalog_club_id"] is None for r in rows))
        self.assertEqual(overlay["results_added"], 0)
        self.assertFalse(overlay["ranking_authorized"])
        b = next(r for r in rows if r["resolved_identity_id"] == "brasiliense")
        self.assertEqual(b["dated_result_source"], BRASILIENSE_DATED_FINAL)

    def test_catalog_collision_fails(self):
        props = {r["id"]: r for r in PROPOSED_CATALOG_CLUBS}
        with self.assertRaisesRegex(ValueError, "Conflito"):
            resolve_identities(build_review(), {"flamengo", "goias"}, props)

    def test_paulista_source_cannot_substitute_a_homonym(self):
        review = build_review()
        next(r for r in review["editions"] if r["year"] == 2005)["final"]["champion"]["locality"] = "São Paulo"
        props = {r["id"]: r for r in PROPOSED_CATALOG_CLUBS}
        with self.assertRaisesRegex(ValueError, "Jundiaí"):
            resolve_identities(review, {"flamengo", "gremio", "corinthians", "fluminense"}, props)
