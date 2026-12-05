from collections import defaultdict
import unittest
from zipfile import ZipFile

from igfb_agent.serie_a_participation_1971_1972 import _archive_lines
from igfb_agent.serie_a_participation_1999 import (
    ARCHIVE, ARCHIVE_MEMBER, CLUBS, ROOT, build_review, review_lines,
)


class Participation1999Test(unittest.TestCase):
    def setUp(self):
        with ZipFile(ROOT / ARCHIVE) as z:
            self.lines = _archive_lines(z.read(ARCHIVE_MEMBER))
        self.catalog = {c for c in CLUBS.values() if c is not None}

    def test_participation_with_positive_uncontested_witness(self):
        review = build_review()
        self.assertEqual((review["candidate_count"], review["mapped_count"]), (22, 18))
        self.assertEqual((review["numeric_fixtures"], review["recorded_numeric_with_awards"],
                          review["scheduled_pairs"]), (228, 230, 231))
        counts = defaultdict(set)
        for p in review["participants"]:
            counts[p["numeric_fixtures"]].add(p["match_name"])
            self.assertIn(p["match_name"], (p["played_witness"]["home"], p["played_witness"]["away"]))
            self.assertNotIn("awarded", p["played_witness"]["source_fixture"])
            self.assertEqual(p["source_table_games"], 21)
            self.assertIs(p["approved"], False)
        self.assertEqual(counts[19], {"São Paulo"})
        self.assertEqual(counts[20], {"Botafogo/RJ", "Internacional", "Paraná", "Vasco da Gama"})
        self.assertEqual(len(counts[21]), 17)
        self.assertIs(review["ranking_authorized"], False)

    def test_administrative_scores_and_abandonment_distinct(self):
        review = build_review()
        evidence = {a["away"]: (a["field_score_archived"], a["table_award_archived"])
                    for a in review["administrative_awards"]}
        self.assertEqual(evidence, {"Botafogo/RJ": ([6, 1], [0, 1]), "Internacional": ([2, 2], [0, 1])})
        abandoned, = review["abandoned_exceptions"]
        self.assertEqual(abandoned["status"], "abandoned_result_not_verified")
        self.assertIn("result apparently stood", abandoned["source_note_continuations"][1])

    def test_do_not_conflate_names_or_add_america(self):
        ids = {r["match_name"]: r["club_id"] for r in build_review()["participants"]}
        self.assertEqual(ids["Botafogo/RJ"], "botafogo")
        self.assertIsNone(ids["Botafogo/SP"])
        self.assertEqual(ids["Atlético/MG"], "atletico_mg")
        self.assertFalse(any("América" in name for name in ids))
        altered = [s.replace("Atlético/MG", "América/MG") for s in self.lines]
        with self.assertRaisesRegex(ValueError, "Clubes"):
            review_lines(altered, self.catalog)

    def test_cannot_substitute_result_or_remove_award(self):
        for prefix, replacement, error in (
            ("Vasco da Gama abd", "Vasco da Gama 1-1 Paraná", "Vasco"),
            ("São Paulo     6-1", "São Paulo 6-1 Botafogo/RJ", "administrativa"),
            ("Palmeiras     3-1 Juventude", "Palmeiras 3-1 Sport", "repetida"),
        ):
            with self.subTest(prefix=prefix):
                altered = [replacement if s.startswith(prefix) else s for s in self.lines]
                with self.assertRaisesRegex(ValueError, error):
                    review_lines(altered, self.catalog)

    def test_later_phase_is_not_read_as_participation(self):
        end = self.lines.index("Championship Playoff")
        self.assertEqual(review_lines(self.lines, self.catalog),
                         review_lines(self.lines[:end + 1] + ["São Paulo 100-0 Corinthians"], self.catalog))
