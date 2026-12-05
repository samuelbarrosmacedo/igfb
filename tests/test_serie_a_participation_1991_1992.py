"""Evidence guards for 1991–1992 Série A participation."""
import json
import unittest
from zipfile import ZipFile

from igfb_agent.serie_a_participation_1971_1972 import _archive_lines
from igfb_agent.serie_a_participation_1991_1992 import ARCHIVE, AWARD, ROOT, build_review, review_lines


class Participation19911992Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        catalog = json.loads((ROOT / "config/observatory.json").read_text(encoding="utf-8"))
        cls.catalog = {c["id"] for c in catalog["clubs"]}
        with ZipFile(ROOT / ARCHIVE) as archive:
            cls.lines = {y: _archive_lines(archive.read(f"br{y}.bin")) for y in (1991, 1992)}

    def test_phase_counts_and_candidates(self):
        for y, numeric, mapped in ((1991, 189, 18), (1992, 190, 17)):
            with self.subTest(year=y):
                r = build_review(y)
                self.assertEqual((r["candidate_count"], r["numeric_fixtures"], r["mapped_count"]), (20, numeric, mapped))
                self.assertEqual(r["rounds"], 19)
                self.assertEqual(r["approved_results"], 0)
                self.assertIs(r["ranking_authorized"], False)
                self.assertEqual(sum(x["numeric_fixtures"] for x in r["participants"]), numeric * 2)
                self.assertTrue(all(p["phase_table_games"] == 19 and p["numeric_fixtures"] > 0
                                    and p["approved"] is False for p in r["participants"]))

    def test_award_not_counted_as_numeric_and_spliced_match_survives(self):
        r = build_review(1991)
        exception, = r["administrative_fixtures"]
        self.assertEqual((exception["round"], exception["home"], exception["away"]), (17, "Fluminense", "Botafogo"))
        self.assertEqual(exception["source_lines"], list(AWARD))
        clubs = {p["match_name"]: p for p in r["participants"]}
        self.assertEqual([clubs[c]["numeric_fixtures"] for c in ("Fluminense", "Botafogo", "Santos", "Palmeiras")],
                         [18, 18, 19, 19])
        for replacement in ("Santos          1-2  Palmeiras              invasion by Botafogo´s fans]",
                            "Santos          1-1  Palmeiras"):
            lines = list(self.lines[1991])
            lines[lines.index(AWARD[2])] = replacement
            with self.assertRaisesRegex(ValueError, "administrativa"):
                review_lines(lines, 1991, self.catalog)

    def test_later_phase_is_not_participation_evidence(self):
        for year in self.lines:
            lines = list(self.lines[year])
            boundary = lines.index("Semifinals" if year == 1991 else "Second Phase")
            baseline = review_lines(lines, year, self.catalog)
            self.assertEqual(review_lines(lines[:boundary + 1] + ["Falso 9-9 Time fictício"], year, self.catalog), baseline)

    def test_wrong_scope_or_identity_is_rejected(self):
        lines = list(self.lines[1991])
        lines[lines.index("First Level - Série A")] = "Second Level - Série B"
        with self.assertRaises(ValueError):
            review_lines(lines, 1991, self.catalog)
        lines = list(self.lines[1992])
        i = next(i for i, raw in enumerate(lines) if raw.startswith("PAYSANDU Sport Club"))
        lines[i] = lines[i].replace("Belém-PA", "Belém-RJ")
        with self.assertRaisesRegex(ValueError, "Identidade"):
            review_lines(lines, 1992, self.catalog)

    def test_missing_numeric_match_cannot_be_rescued_by_table(self):
        lines = list(self.lines[1992])
        start = lines.index("Round 1")
        i = next(i for i in range(start, len(lines)) if lines[i].startswith("Corinthians"))
        lines.pop(i)
        with self.assertRaisesRegex(ValueError, "Cobertura"):
            review_lines(lines, 1992, self.catalog)

    def test_pending_ids_are_explicit(self):
        self.assertEqual({p["match_name"] for p in build_review(1991)["participants"] if p["club_id"] is None},
                         {"Goiás", "Náutico"})
        self.assertEqual({p["match_name"] for p in build_review(1992)["participants"] if p["club_id"] is None},
                         {"Goiás", "Náutico", "Paysandu"})
