import json
import unittest
from collections import Counter

from igfb_agent.public_export import build_public_data
from igfb_agent.sul_americana_final_acceptance import ROOT, load_accepted_sul_americana_finals, reconcile
from igfb_agent.sul_americana_exceptional_finals import build_exceptional_finals
from igfb_agent.sul_americana_finals_documentary import build_documentary_finals


class SulAmericanaFinalAcceptanceTest(unittest.TestCase):
    def test_real_archived_inputs_and_publication_invariants(self):
        opts = {"current_year": 2026, "commit_sha": "a"*40, "generated_at": "2026-12-12T13:00:00Z"}
        before = build_public_data(**opts)
        rows = load_accepted_sul_americana_finals()
        self.assertEqual(len({r.edition_id for r in rows}), 13)
        self.assertEqual(Counter(r.outcome for r in rows), {"champion": 5, "runner_up": 9})
        self.assertTrue(all(r.approved and r.competition == "sul_americana" for r in rows))
        self.assertEqual([(r.year, r.club, r.outcome) for r in rows if r.year in {2012, 2013, 2016}],
                         [(2012, "sao_paulo", "champion"), (2013, "ponte_preta", "runner_up"),
                          (2016, "chapecoense", "champion")])
        self.assertEqual(before, build_public_data(**opts))
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertIs(before["ranking.json"]["publication_authorized"], False)

    def test_rejects_wrong_city_and_scores_for_uncompleted_matches(self):
        catalog = json.loads((ROOT / "config/observatory.json").read_text(encoding="utf-8"))
        o = build_documentary_finals()
        e = build_exceptional_finals()
        c = next(row for row in catalog["clubs"] if row["id"] == "ponte_preta")
        c["city"] = "São Paulo"
        with self.assertRaisesRegex(ValueError, "Campinas"):
            reconcile(o, e, catalog)
        c["city"] = "Campinas"
        for year, invented in ((2012, (2, 0)), (2016, (0, 0))):
            with self.subTest(year=year):
                altered = build_exceptional_finals()
                next(r for r in altered["editions"] if r["year"] == year)["completed_return_leg_score"] = invented
                with self.assertRaisesRegex(ValueError, "placar final"):
                    reconcile(o, altered, catalog)
