import copy
import json
import unittest

from igfb_agent.libertadores_2016_2020_final_review import PATH, ROOT, build_review, validate_ledger
from igfb_agent.public_export import build_public_data


class Libertadores2016To2020Test(unittest.TestCase):
    def test_exact_finals_and_brazilian_candidates(self):
        review = build_review()
        self.assertEqual(review["approved_results"], 0)
        self.assertIs(review["ranking_authorized"], False)
        self.assertEqual([(c["year"], c["outcome_claim"], c["club_id"]) for c in review["candidates"]],
                         [(2017, "champion", "gremio"), (2019, "champion", "flamengo"),
                          (2020, "champion", "palmeiras"), (2020, "runner_up", "santos")])
        expected = [
            (2016, ["Atlético Nacional", "Independiente del Valle"], [[1, 1], [1, 0]], [[1, 1], [1, 0]], [2, 1]),
            (2017, ["gremio", "Lanús"], [[1, 0], [2, 1]], [[1, 0], [2, 1]], [3, 1]),
            (2018, ["River Plate", "Boca Juniors"], [[2, 2], [1, 1]], [[2, 2], [3, 1]], [5, 3]),
            (2019, ["flamengo", "River Plate"], [[2, 1]], [[2, 1]], None),
            (2020, ["palmeiras", "santos"], [[1, 0]], [[1, 0]], None),
        ]
        for row, (year, clubs, at_90, ats_end, aggregate) in zip(review["editions"], expected, strict=True):
            final = row["final"]
            self.assertEqual(row["year"], year)
            self.assertEqual([final[role].get("club_id", final[role].get("name"))
                              for role in ("champion", "runner_up")], clubs)
            self.assertEqual([m["score_90"] for m in final["matches"]], at_90)
            self.assertEqual([m["score_final"] for m in final["matches"]], ats_end)
            self.assertEqual(final["aggregate"], aggregate)
        last = review["editions"][-1]
        self.assertEqual((last["edition_id"], last["final"]["matches"][0]["played_on"]),
                         ("libertadores:2020", "2021-01-30"))

    def test_negative_sources_and_context(self):
        ledger = json.loads(PATH.read_text(encoding="utf-8"))
        ids = {row["id"] for row in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        bad = copy.deepcopy(ledger)
        bad["editions"][2]["final"]["matches"][1]["extra_time"] = False
        with self.assertRaisesRegex(ValueError, "prorrogação"):
            validate_ledger(bad, ids)
        bad = copy.deepcopy(ledger)
        bad["editions"][4]["final"]["matches"][0]["played_on"] = "2020-01-30"
        with self.assertRaisesRegex(ValueError, "Datas"):
            validate_ledger(bad, ids)
        bad = copy.deepcopy(ledger)
        bad["editions"][0]["final"]["champion"]["club_id"] = "atletico_nacional"
        with self.assertRaisesRegex(ValueError, "sem ID"):
            validate_ledger(bad, ids | {"atletico_nacional"})
        bad = copy.deepcopy(ledger)
        bad["editions"][2]["claims"] = [bad["editions"][1]["claims"][0]]
        with self.assertRaisesRegex(ValueError, "brasileiros"):
            validate_ledger(bad, ids)
        bad = copy.deepcopy(ledger)
        bad["editions"][2]["final"]["aggregate"] = [3, 3]
        with self.assertRaisesRegex(ValueError, "Agregado"):
            validate_ledger(bad, ids)

    def test_public_export_invariant(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        build_review()
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertIs(before["ranking.json"]["publication_authorized"], False)
        self.assertFalse(any(row["id"].startswith(("libertadores:", "copa_do_brasil:"))
                             for row in before["observatory.json"]["editions"]))
