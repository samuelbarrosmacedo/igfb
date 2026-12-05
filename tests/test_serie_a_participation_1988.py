import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_1988 import ARCHIVE, ROOT, _archive_lines, _fixtures, build_review


class Participation1988Test(unittest.TestCase):
    def test_regular_phase_club_and_shootout_evidence(self):
        review = build_review()
        self.assertEqual(review["archived_sha256"], "33a66e450bc518f2ea62675769a1fbfb9025cd07b98c90b5bd7ae1ca5dd1e34e")
        self.assertEqual((review["candidate_count"], review["mapped_count"]), (24, 20))
        self.assertEqual((review["numeric_fixtures"], review["shootout_count"]), (276, 96))
        self.assertEqual([len(rows) for rows in review["phase_fixtures"].values()], [144, 66, 66])
        shot = review["phase_fixtures"]["first_stage"][0]
        self.assertEqual((shot["home"], shot["away"], shot["score_90"], shot["shootout"]),
                         ("Bahia", "Bangu", [1, 1], [6, 5]))
        direct = next(g for g in review["phase_fixtures"]["first_stage"] if g["home"] == "Vasco da Gama")
        self.assertEqual((direct["score_90"], direct["shootout"]), ([1, 0], None))
        rows = {r["match_name"]: r for r in review["participants"]}
        self.assertEqual((rows["América"]["source_table_name"], rows["América"]["source_uf"], rows["América"]["club_id"]),
                         ("América-RJ", "RJ", None))
        self.assertTrue(all(row["source_table_games"] == 23 and not row["approved"] for row in rows.values()))

    def test_shootout_cannot_replace_regular_score(self):
        with ZipFile(ROOT / ARCHIVE) as bundle:
            lines = _archive_lines(bundle.read("br1988.bin"))
        date = lines[lines.index("Round 1") + 1]
        score = lines[lines.index("Round 1") + 2]
        for bad in (score.replace("1-1", "6-5"), score.replace("[pen 6-5]", "[pen 5-5]"),
                    score.replace("[pen 6-5]", "")):
            self.assertNotEqual(score, bad)
            with self.assertRaises(ValueError):
                _fixtures([date, bad.strip()])

    def test_public_export_invariance(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        build_review()
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertFalse(before["ranking.json"]["publication_authorized"])
