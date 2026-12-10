import unittest

from igfb_agent.sul_americana_exceptional_finals import build_exceptional_finals


class ExceptionalFinalsTest(unittest.TestCase):
    def test_interrupted_match_is_not_counted_as_completed(self):
        result = build_exceptional_finals()
        first = result["editions"][0]
        self.assertEqual((first["year"], first["champion"], first["other_finalist"]),
                         (2012, "sao_paulo", "Tigre"))
        self.assertEqual(first["observed_return_leg_score"], (2, 0))
        self.assertIsNone(first["completed_return_leg_score"])

    def test_administrative_title_does_not_create_scores(self):
        result = build_exceptional_finals()
        second = result["editions"][1]
        self.assertEqual((second["year"], second["champion"], second["other_finalist"]),
                         (2016, "chapecoense", "Atlético Nacional"))
        self.assertTrue(all(value is None for key, value in second.items() if key.endswith("score")))
        self.assertNotIn("runner_up", second)
        self.assertEqual(result["approved_results"], 0)
        self.assertFalse(result["ranking_authorized"])
